from ddd.domain_errors import DomainError


class OffreError(DomainError):
    pass


class OffreTransitionRefused(OffreError):
    def __init__(self, old_status: str, status: str):
        super().__init__(
            f"Une offre au statut « {old_status} » ne peut pas passer au statut "
            f"« {status} »"
        )


class OffreUnpublicationReasonMismatch(OffreError):
    def __init__(self) -> None:
        super().__init__(
            "Un motif est obligatoire pour dépublier une offre, et refusé pour tout "
            "autre changement de statut"
        )


class OffreEndDateRefused(OffreError):
    def __init__(self) -> None:
        super().__init__(
            "La date de fin de publication ne peut être modifiée qu'à la mise en ligne "
            "de l'offre"
        )


class OffreOutsidePublicationWindow(OffreError):
    def __init__(self) -> None:
        super().__init__(
            "L'offre ne peut être en ligne qu'entre sa date de publication et sa date "
            "de fin de publication"
        )
