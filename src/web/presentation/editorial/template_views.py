from uuid import uuid4

from django.core.exceptions import PermissionDenied
from django.http import Http404
from django.shortcuts import redirect
from django.urls import reverse
from django.views.generic import TemplateView, View
from wagtail.models import Site

from presentation.editorial.models import FreePage
from presentation.editorial.page_templates import PAGE_TEMPLATES


def _parent_page(request):
    parent = Site.find_for_request(request).root_page
    if not parent.permissions_for_user(request.user).can_add_subpage():
        raise PermissionDenied
    return parent


class PageTemplatesView(TemplateView):
    template_name = "wagtailadmin/editorial/page_templates.html"

    def get_context_data(self, **kwargs):
        _parent_page(self.request)
        context = super().get_context_data(**kwargs)
        context["page_templates"] = [
            {"slug": slug, **template} for slug, template in PAGE_TEMPLATES.items()
        ]
        return context


class CreateFromTemplateView(View):
    def post(self, request, template):
        if template not in PAGE_TEMPLATES:
            raise Http404
        spec = PAGE_TEMPLATES[template]
        page = _parent_page(request).add_child(
            instance=FreePage(
                title=spec["title"],
                slug=f"{template}-{uuid4().hex[:6]}",
                body=spec["body"],
                live=False,
            )
        )
        return redirect(reverse("wagtailadmin_pages:edit", args=[page.id]))
