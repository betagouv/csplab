from application.exceptions import ApplicationError


class NewsNotFound(ApplicationError):
    def __init__(self, slug: str):
        super().__init__(f"Actualité introuvable : {slug}.")
