"""Compétences factices et correspondance entre un profil et une offre."""

from collections.abc import Iterable

from presentation.pages.stub_offers import OFFERS

_SKILLS_BY_DOMAIN = {
    "Médical et paramédical": [
        ("soins-urgence", "Soins d'urgence"),
        ("gerontologie", "Gérontologie"),
        ("pharmacologie", "Pharmacologie"),
        ("hygiene-hospitaliere", "Hygiène hospitalière"),
        ("dossier-patient", "Tenue du dossier patient"),
    ],
    "Social, enfance et famille": [
        ("petite-enfance", "Petite enfance"),
        ("protection-enfance", "Protection de l'enfance"),
        ("accompagnement-familles", "Accompagnement des familles"),
        ("animation-ateliers", "Animation d'ateliers"),
        ("mediation", "Médiation"),
    ],
    "Administration et gestion": [
        ("marches-publics", "Marchés publics"),
        ("comptabilite-publique", "Comptabilité publique"),
        ("droit-urbanisme", "Droit de l'urbanisme"),
        ("redaction-administrative", "Rédaction administrative"),
        ("gestion-rh", "Gestion des ressources humaines"),
    ],
    "Numérique et systèmes d'information": [
        ("developpement-web", "Développement web"),
        ("bases-de-donnees", "Bases de données"),
        ("cybersecurite", "Cybersécurité"),
        ("accessibilite-numerique", "Accessibilité numérique"),
        ("conduite-projet", "Conduite de projet"),
    ],
    "Éducation et formation": [
        ("pedagogie", "Pédagogie"),
        ("orientation-scolaire", "Orientation scolaire"),
        ("vie-scolaire", "Vie scolaire"),
        ("ingenierie-formation", "Ingénierie de formation"),
        ("aide-devoirs", "Aide aux devoirs"),
    ],
}

_TRANSVERSAL_SKILLS = [
    ("accueil-public", "Accueil du public"),
    ("travail-equipe", "Travail en équipe"),
    ("bureautique", "Bureautique"),
    ("anglais", "Anglais"),
    ("permis-b", "Permis B"),
]

SKILLS: dict[str, str] = dict(
    [skill for skills in _SKILLS_BY_DOMAIN.values() for skill in skills]
    + _TRANSVERSAL_SKILLS
)


def _skills_of(offer: dict) -> tuple[str, ...]:
    domain_skills = [slug for slug, _ in _SKILLS_BY_DOMAIN[offer["domain"]]]
    count = 2 + offer["id"] % 4
    start = offer["id"] % len(domain_skills)
    rotated = domain_skills[start:] + domain_skills[:start]
    transversal = _TRANSVERSAL_SKILLS[offer["id"] % len(_TRANSVERSAL_SKILLS)][0]
    return (*rotated[:count], transversal)


OFFER_SKILLS: dict[int, tuple[str, ...]] = {
    offer["id"]: _skills_of(offer) for offer in OFFERS
}


def match_percent(profile: Iterable[str], offer_skills: Iterable[str]) -> int:
    required = set(offer_skills)
    if not required:
        return 0
    return round(100 * len(required & set(profile)) / len(required))
