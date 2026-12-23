import logging
from io import BytesIO
from itertools import batched

import xlsxwriter
from django.conf import settings
from django.http import FileResponse, Http404
from django.urls import reverse
from django.utils.decorators import method_decorator
from django.utils.functional import cached_property
from django.utils.html import format_html
from django.views.decorators.vary import vary_on_headers
from django.views.generic import DetailView, ListView, TemplateView
from referentiel.value_objects.department import Department

from application.ingestion.errors.application_errors_ingestion import (
    OffreIntrouvable,
    SourceIntrouvable,
)
from application.ingestion.services.get_offer_by_source import get_offer_by_source
from application.ingestion.services.get_source import get_source
from application.ingestion.services.list_offers_by_source import list_offers_by_source
from application.ingestion.services.list_public_organismes_tree import (
    list_public_organismes_tree,
)
from application.ingestion.services.list_sources import list_sources
from config.logger_names import LoggerName
from presentation.commons.markdown import render_markdown
from presentation.fret.forms import OrganismeFilterForm
from presentation.fret.offre_rows import offre_rows

logger = logging.getLogger(LoggerName.INGESTION.value)

PAGINATE_BY = 50
EXPORT_HEADER = [
    "Nom",
    "SIRET",
    "Versant",
    "Référentiel",
    "Département",
    "Niveau",
    "Organismes parents",
]


def _breadcrumb(current: str, *links: tuple[str, str]) -> dict:
    return {
        "links": [
            {"title": title, "url": url}
            for title, url in (("Fret", reverse("fret:home")), *links)
        ],
        "current": current,
    }


class FretEnabledMixin:
    def dispatch(self, request, *args, **kwargs):
        if not settings.FRET_ENABLED:
            raise Http404
        return super().dispatch(request, *args, **kwargs)


class HomeView(FretEnabledMixin, TemplateView):
    template_name = "fret/home.html"
    extra_context = {"breadcrumb_data": {"current": "Fret"}}


class SourceListView(FretEnabledMixin, ListView):
    template_name = "fret/sources.html"
    context_object_name = "sources"
    paginate_by = PAGINATE_BY

    def get_queryset(self):
        return list_sources()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["table"] = {
            "header": ["Source", "Type"],
            "content": [
                [
                    format_html(
                        '<a href="{}">{}</a>',
                        reverse("fret:offres", args=[source.source_id]),
                        source.slug,
                    ),
                    format_html("{}", source.type),
                ]
                for source in context["sources"]
            ],
        }
        context["breadcrumb_data"] = _breadcrumb("Offres")
        return context


class OffreListView(FretEnabledMixin, ListView):
    template_name = "fret/offres.html"
    context_object_name = "offres"
    paginate_by = PAGINATE_BY

    @cached_property
    def search(self):
        return self.request.GET.get("q", "").strip()

    def get_queryset(self):
        try:
            self.source = get_source(self.kwargs["source_id"])
        except SourceIntrouvable as e:
            logger.warning("%s", e)
            raise Http404 from e
        return list_offers_by_source(self.source.source_id, self.search)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            source=self.source,
            search=self.search,
            breadcrumb_data=_breadcrumb(
                self.source.slug, ("Offres", reverse("fret:sources"))
            ),
            table={
                "header": ["Référence", "Titre", "Organisme", "Publication"],
                "content": [
                    [
                        format_html(
                            '<a href="{}">{}</a>',
                            reverse(
                                "fret:offre", args=[self.source.source_id, offre.pk]
                            ),
                            offre.reference,
                        ),
                        format_html("{}", offre.title),
                        format_html("{}", offre.organization),
                        format_html("{}", offre.publication_date.strftime("%d/%m/%Y")),
                    ]
                    for offre in context["offres"]
                ],
            },
        )
        return context


class OffreDetailView(FretEnabledMixin, DetailView):
    template_name = "fret/offre_detail.html"
    context_object_name = "offre"

    def get_object(self, queryset=None):
        try:
            return get_offer_by_source(
                self.kwargs["source_id"], self.kwargs["offre_id"]
            )
        except SourceIntrouvable as e:
            logger.warning("%s", e)
            raise Http404 from e
        except OffreIntrouvable as e:
            logger.warning(
                "Offre %s introuvable dans la source %s",
                self.kwargs["offre_id"],
                self.kwargs["source_id"],
            )
            raise Http404 from e

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        offre = context["offre"]
        context.update(
            source=offre.source,
            mission=render_markdown(offre.mission, top_heading_level=3),
            profile=render_markdown(offre.profile, top_heading_level=3),
            breadcrumb_data=_breadcrumb(
                offre.reference,
                ("Offres", reverse("fret:sources")),
                (
                    offre.source.slug,
                    reverse("fret:offres", args=[offre.source.source_id]),
                ),
            ),
            table={
                "caption": "Données de l'offre",
                "content": offre_rows(offre),
            },
        )
        return context


def _department_label(organisme) -> str:
    code = (organisme.localisation or {}).get("department")
    return f"{Department.NAMES.get(code, code)} ({code})" if code else ""


def _organisme_rows(organismes) -> list[dict]:
    rows: dict[str, dict] = {}
    for organisme in organismes:
        for level, (name, organisme_id) in enumerate(batched(organisme.tree_path, 2)):
            rows.setdefault(organisme_id, {"level": level, "name": name})
        rows[str(organisme.pk)].update(
            organisme=organisme, department=_department_label(organisme)
        )
    return list(rows.values())


@method_decorator(
    vary_on_headers("HX-Request", "HX-History-Restore-Request"), name="get"
)
class OrganismeListView(FretEnabledMixin, ListView):
    template_name = "fret/organismes.html"
    paginate_by = PAGINATE_BY

    def get_template_names(self):
        htmx = self.request.htmx
        if htmx and not htmx.history_restore_request:
            return [f"{self.template_name}#results"]
        return [self.template_name]

    def get_queryset(self):
        self.form = OrganismeFilterForm(self.request.GET)
        self.form.is_valid()
        return list_public_organismes_tree(**self.form.cleaned_data)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            form=self.form,
            rows=_organisme_rows(context["page_obj"]),
            ticket_form_url=settings.CSPLAB_TICKET_FORM_URL,
            breadcrumb_data=_breadcrumb("Organismes"),
        )
        return context


class OrganismeExportView(OrganismeListView):
    def get(self, request, *args, **kwargs):
        content = BytesIO()
        with xlsxwriter.Workbook(
            content, {"constant_memory": True, "strings_to_formulas": False}
        ) as workbook:
            sheet = workbook.add_worksheet("Organismes")
            sheet.write_row(0, 0, EXPORT_HEADER)
            for index, organisme in enumerate(self.get_queryset().iterator(), 1):
                ancestors = organisme.tree_path[:-2:2]
                sheet.write_row(
                    index,
                    0,
                    [
                        organisme.nom,
                        organisme.siret,
                        organisme.versant,
                        organisme.referentiel,
                        _department_label(organisme),
                        len(ancestors) + 1,
                        " > ".join(ancestors),
                    ],
                )
        content.seek(0)
        return FileResponse(content, as_attachment=True, filename="organismes.xlsx")
