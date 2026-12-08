from django.conf import settings


class ApiDocumentationMixin:
    api_documentation_page: str

    def get_context_data(self, **kwargs):
        return super().get_context_data(
            api_documentation_page=self.api_documentation_page,
            tchap_url=settings.CSPLAB_TCHAP_URL,
            ticket_form_url=settings.CSPLAB_TICKET_FORM_URL,
            **kwargs,
        )
