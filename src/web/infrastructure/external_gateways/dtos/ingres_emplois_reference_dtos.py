from pydantic import BaseModel, ConfigDict


class IngresEmploiReferenceLabels(BaseModel):
    libelleLong: str


class IngresEmploiReferenceFunctionalArea(BaseModel):
    codeDomaineFonctionnel: str


class IngresEmploiReferenceDefinition(BaseModel):
    libelles: IngresEmploiReferenceLabels
    domaineFonctionnel: IngresEmploiReferenceFunctionalArea


class IngresEmploiReference(BaseModel):
    model_config = ConfigDict(extra="ignore")

    identifiant: str
    definition: IngresEmploiReferenceDefinition

    @property
    def label(self) -> str:
        return self.definition.libelles.libelleLong

    @property
    def functional_area_code(self) -> str:
        return self.definition.domaineFonctionnel.codeDomaineFonctionnel
