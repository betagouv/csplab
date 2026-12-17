from typing import List, Protocol
from uuid import UUID

from referentiel.entities.offer import Offer


class IOffersRepository(Protocol):
    def get_by_id(self, offer_id: UUID) -> Offer: ...

    def get_by_ids(self, offer_ids: List[UUID]) -> List[Offer]: ...

    def get_by_reference_and_source_id(
        self, reference: str, source_id: UUID
    ) -> Offer: ...

    def get_by_reference(self, reference: str) -> Offer: ...

    def get_all(self) -> List[Offer]: ...
