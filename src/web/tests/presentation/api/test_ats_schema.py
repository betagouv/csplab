import pytest
from django.urls import URLPattern, URLResolver, get_resolver, path
from drf_spectacular.generators import SchemaGenerator
from drf_spectacular.settings import patched_settings
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import serializers
from rest_framework.generics import ListAPIView
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from rest_framework.views import APIView

from config.exception_handler import ats_exception_handler
from presentation.api.authentication import AtsErrorsMixin, SessionApiMixin
from presentation.api.openapi_schema import AtsAutoSchema
from presentation.api.serializers import GenericErrorSerializer
from presentation.recruteur.views.agents import AgentsView
from presentation.recruteur.views.recrutement_agents import (
    RecrutementAgentsView,
    RecrutementsResponsableView,
)


class WidgetSerializer(serializers.Serializer):
    name = serializers.CharField()


class WidgetView(AtsErrorsMixin, SessionApiMixin, APIView):
    @extend_schema(
        request=WidgetSerializer,
        responses={201: None, 403: GenericErrorSerializer},
    )
    def post(self, request, widget_id):
        return Response(status=201)

    @extend_schema(responses={200: None})
    def get(self, request, widget_id):
        return Response()


class HealthView(AtsErrorsMixin, SessionApiMixin, APIView):
    @extend_schema(responses={200: None})
    def get(self, request):
        return Response()


class SearchView(AtsErrorsMixin, SessionApiMixin, APIView):
    @extend_schema(
        parameters=[OpenApiParameter("nom", str)],
        responses={200: None},
    )
    def get(self, request):
        return Response()


class WidgetListView(AtsErrorsMixin, SessionApiMixin, ListAPIView):
    serializer_class = WidgetSerializer
    pagination_class = PageNumberPagination

    def get_queryset(self):
        return []


class FilteredWidgetListView(WidgetListView):
    @extend_schema(parameters=[OpenApiParameter("nom", str)])
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)


@pytest.fixture
def ats_schema():
    with patched_settings({"PREPROCESSING_HOOKS": []}):
        return SchemaGenerator(
            patterns=[
                path("ats/widgets/<uuid:widget_id>/", WidgetView.as_view()),
                path("ats/health/", HealthView.as_view()),
                path("ats/search/", SearchView.as_view()),
                path("ats/widgets/", WidgetListView.as_view()),
                path("ats/filtered-widgets/", FilteredWidgetListView.as_view()),
            ]
        ).get_schema(request=None, public=True)


def _responses(schema, route, method):
    return schema["paths"][route][method]["responses"]


def _is_api_error(response):
    return response["content"]["application/json"]["schema"] == {
        "$ref": "#/components/schemas/ApiError"
    }


def test_operation_with_body_and_path_parameters_declares_every_error(ats_schema):
    responses = _responses(ats_schema, "/ats/widgets/{widget_id}/", "post")

    assert {"400", "401", "403", "404", "500"} <= responses.keys()
    assert all(_is_api_error(responses[code]) for code in ("400", "401", "404", "500"))


def test_explicit_declaration_wins_over_the_shared_error(ats_schema):
    responses = _responses(ats_schema, "/ats/widgets/{widget_id}/", "post")

    assert not _is_api_error(responses["403"])


def test_operation_without_body_nor_path_parameters_has_neither_400_nor_404(
    ats_schema,
):
    responses = _responses(ats_schema, "/ats/health/", "get")

    assert "400" not in responses
    assert "404" not in responses
    assert all(_is_api_error(responses[code]) for code in ("401", "403", "500"))


@pytest.mark.parametrize(
    ("route", "method"),
    [
        ("/ats/widgets/{widget_id}/", "post"),
        ("/ats/health/", "get"),
        ("/ats/search/", "get"),
        ("/ats/widgets/", "get"),
    ],
)
def test_every_operation_declares_the_429(ats_schema, route, method):
    assert _is_api_error(_responses(ats_schema, route, method)["429"])


def test_the_429_declares_the_retry_after_header(ats_schema):
    response = _responses(ats_schema, "/ats/health/", "get")["429"]

    assert response["headers"]["Retry-After"] == {
        "$ref": "#/components/headers/Retry-After"
    }
    assert "Retry-After" in ats_schema["components"]["headers"]


def test_operation_with_a_query_filter_declares_the_400(ats_schema):
    responses = _responses(ats_schema, "/ats/search/", "get")

    assert _is_api_error(responses["400"])


def test_paginated_operation_with_a_query_filter_declares_the_400(ats_schema):
    responses = _responses(ats_schema, "/ats/filtered-widgets/", "get")

    assert _is_api_error(responses["400"])


def test_operation_with_path_parameters_only_has_404_but_no_400(ats_schema):
    responses = _responses(ats_schema, "/ats/widgets/{widget_id}/", "get")

    assert _is_api_error(responses["404"])
    assert "400" not in responses


def test_paginated_operation_without_filter_has_404_but_no_400(ats_schema):
    responses = _responses(ats_schema, "/ats/widgets/", "get")

    assert _is_api_error(responses["404"])
    assert "400" not in responses


def test_api_error_declares_the_error_codes(ats_schema):
    schemas = ats_schema["components"]["schemas"]
    code = schemas["ApiError"]["properties"]["code"]
    declared = schemas[code["$ref"].rsplit("/", 1)[1]] if "$ref" in code else code

    assert set(declared["enum"]) == {
        "invalid",
        "not_authenticated",
        "authentication_failed",
        "permission_denied",
        "csrf_failed",
        "not_found",
        "method_not_allowed",
        "not_acceptable",
        "unsupported_media_type",
        "parse_error",
        "throttled",
        "server_error",
        "error",
        "siret_already_exists",
        "agent_already_attached",
        "agent_revoked",
        "own_role_not_modifiable",
        "etape_name_already_used",
        "invalid_etapes_configuration",
        "etape_has_candidatures",
        "unknown_etape",
        "motif_refus_required",
        "tag_already_assigned",
        "tag_already_exists",
        "agent_already_tagged",
        "candidature_not_refused",
    }
    assert "fields" in schemas["ApiError"]["properties"]
    assert "fields" not in schemas["ApiError"].get("required", [])


def _views(mixin, patterns=None, prefix=""):
    for pattern in patterns if patterns is not None else get_resolver().url_patterns:
        route = prefix + str(pattern.pattern)
        if isinstance(pattern, URLResolver):
            yield from _views(mixin, pattern.url_patterns, route)
        elif isinstance(pattern, URLPattern):
            view = getattr(pattern.callback, "cls", None)
            if view and issubclass(view, mixin):
                yield "/" + route, view


def _ats_views(patterns=None):
    return _views(AtsErrorsMixin, patterns)


# Équipe de recrutement, pas encore migrée (#3191)
VIEWS_WITHOUT_ATS_ERRORS = {
    AgentsView,
    RecrutementAgentsView,
    RecrutementsResponsableView,
}


def test_only_the_listed_session_views_lack_the_ats_mixin():
    session_views = {view for _, view in _views(SessionApiMixin)}

    found = {view for view in session_views if not issubclass(view, AtsErrorsMixin)}

    assert found == VIEWS_WITHOUT_ATS_ERRORS


def test_url_walk_finds_the_views_with_the_ats_mixin():
    found = [view for _, view in _ats_views([path("x/", HealthView.as_view())])]

    assert found == [HealthView]


def test_every_view_with_the_ats_mixin_keeps_its_schema_handler_and_no_override():
    offenders = [
        f"{route} ({view.__name__})"
        for route, view in _ats_views()
        if not isinstance(view().schema, AtsAutoSchema)
        or view().get_exception_handler() is not ats_exception_handler
        or any(
            "handle_exception" in vars(cls)
            for cls in view.__mro__[: view.__mro__.index(APIView)]
        )
    ]

    assert not offenders, "\n".join(offenders)
