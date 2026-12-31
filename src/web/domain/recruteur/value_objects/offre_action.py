from enum import Enum


class OffreAction(Enum):
    CONSULTER = "consulter"
    MODIFIER = "modifier"
    DUPLIQUER = "dupliquer"
    PUBLIER = "publier"
    METTRE_EN_PAUSE = "mettre_en_pause"
    PROLONGER = "prolonger"
    REMETTRE_EN_LIGNE = "remettre_en_ligne"
