from application.exceptions import ApplicationError


class NewsNotFound(ApplicationError):
    def __init__(self, slug: str):
        super().__init__(f"Actualité introuvable : {slug}.")


class NewsImageNotFound(ApplicationError):
    def __init__(self, name: str):
        super().__init__(f"Image introuvable : {name}.")
