"""Offres factices pour la maquette de la page de résultats.

Jeu déterministe de 500 offres : aucun tirage aléatoire, chaque offre est une
fonction de son rang. Les trois versions de la page lisent ce même module.
"""

from datetime import date, timedelta

_HAND_WRITTEN = [
    {
        "title": "POSTES INFIRMIER(E)S A TEMPS PLEIN POLES GERIATRIE - MEDICAL AIGU "
        "ET CONSULTATIONS - FEMME MERE ENFANT",
        "domain": "Médical et paramédical",
        "region": "Normandie",
        "place": "Seine Maritime (76)",
        "versant": "Fonction publique Hospitalière",
        "employer": "Centre Hospitalier Intercommunal du Pays des Hautes Falaises "
        "de Fécamp",
        "since": date(2026, 1, 20),
        "telework": False,
    },
    {
        "title": "Infirmier(e) EAJE - COMMUNAUTE DE COMMUNES TERROIR DE CAUX",
        "domain": "Social, enfance et famille",
        "region": "Normandie",
        "place": "Seine Maritime (76)",
        "versant": "Fonction publique Territoriale",
        "employer": "Établissements publics de coopération intercommunale",
        "since": date(2026, 10, 19),
        "telework": False,
    },
    {
        "title": "Infirmier(e) en soins généraux - Service des urgences",
        "domain": "Médical et paramédical",
        "region": "Nouvelle-Aquitaine",
        "place": "Gironde (33)",
        "versant": "Fonction publique Hospitalière",
        "employer": "Centre Hospitalier Universitaire de Bordeaux",
        "since": date(2026, 11, 2),
        "telework": False,
    },
    {
        "title": "Instructeur administratif (H/F)",
        "domain": "Administration et gestion",
        "region": "Nouvelle-Aquitaine",
        "place": "Gironde (33)",
        "versant": "Fonction publique de l'État",
        "employer": "Préfecture de la Gironde",
        "since": date(2026, 11, 5),
        "telework": True,
    },
    {
        "title": "Chef de projet SI (H/F)",
        "domain": "Numérique et systèmes d'information",
        "region": "Île-de-France",
        "place": "Paris (75)",
        "versant": "Fonction publique de l'État",
        "employer": "Direction interministérielle du numérique",
        "since": date(2026, 11, 10),
        "telework": True,
    },
    {
        "title": "Infirmier(e) scolaire",
        "domain": "Éducation et formation",
        "region": "Occitanie",
        "place": "Haute-Garonne (31)",
        "versant": "Fonction publique de l'État",
        "employer": "Rectorat de l'académie de Toulouse",
        "since": date(2026, 11, 12),
        "telework": False,
    },
]

_MEDICAL = "Médical et paramédical"
_SOCIAL = "Social, enfance et famille"
_ADMIN = "Administration et gestion"
_DIGITAL = "Numérique et systèmes d'information"
_EDUCATION = "Éducation et formation"
_FPH = "Fonction publique Hospitalière"
_FPT = "Fonction publique Territoriale"
_FPE = "Fonction publique de l'État"

_JOBS = [
    (_MEDICAL, _FPH, "Infirmier(e) en soins généraux"),
    (_MEDICAL, _FPH, "Aide-soignant(e) de nuit"),
    (_MEDICAL, _FPH, "Infirmier(e) de bloc opératoire"),
    (_MEDICAL, _FPH, "Manipulateur(trice) en électroradiologie médicale"),
    (_MEDICAL, _FPH, "Sage-femme"),
    (_SOCIAL, _FPT, "Éducateur(trice) de jeunes enfants"),
    (_SOCIAL, _FPT, "Assistant(e) social(e)"),
    (_SOCIAL, _FPT, "Auxiliaire de puériculture"),
    (_SOCIAL, _FPT, "Conseiller(ère) en économie sociale et familiale"),
    (_ADMIN, _FPE, "Gestionnaire administratif et financier"),
    (_ADMIN, _FPT, "Instructeur(trice) des autorisations d'urbanisme"),
    (_ADMIN, _FPT, "Secrétaire de mairie"),
    (_ADMIN, _FPE, "Chargé(e) de ressources humaines"),
    (_ADMIN, _FPE, "Acheteur(se) public(que)"),
    (_ADMIN, _FPE, "Contrôleur(se) de gestion"),
    (_DIGITAL, _FPE, "Développeur(se) full stack"),
    (_DIGITAL, _FPT, "Chargé(e) de mission transition numérique"),
    (_DIGITAL, _FPE, "Administrateur(trice) systèmes et réseaux"),
    (_DIGITAL, _FPE, "Chef de projet SI"),
    (_DIGITAL, _FPE, "Analyste en cybersécurité"),
    (_EDUCATION, _FPE, "Assistant(e) d'éducation"),
    (_EDUCATION, _FPE, "Conseiller(ère) principal(e) d'éducation"),
    (_EDUCATION, _FPE, "Professeur(e) des écoles"),
    (_EDUCATION, _FPT, "Formateur(trice) en insertion"),
]

_EMPLOYERS = {
    _FPH: [
        (
            "Centre hospitalier universitaire de Bordeaux",
            "Nouvelle-Aquitaine",
            "Gironde (33)",
        ),
        ("Hospices civils de Lyon", "Auvergne-Rhône-Alpes", "Rhône (69)"),
        (
            "Centre hospitalier universitaire de Rennes",
            "Bretagne",
            "Ille-et-Vilaine (35)",
        ),
        ("Centre hospitalier universitaire de Lille", "Hauts-de-France", "Nord (59)"),
        (
            "Assistance publique - Hôpitaux de Marseille",
            "Provence-Alpes-Côte d'Azur",
            "Bouches-du-Rhône (13)",
        ),
        (
            "Centre hospitalier universitaire de Nantes",
            "Pays de la Loire",
            "Loire-Atlantique (44)",
        ),
    ],
    _FPT: [
        ("Métropole de Lyon", "Auvergne-Rhône-Alpes", "Rhône (69)"),
        ("Ville de Rennes", "Bretagne", "Ille-et-Vilaine (35)"),
        ("Conseil départemental du Nord", "Hauts-de-France", "Nord (59)"),
        ("Région Pays de la Loire", "Pays de la Loire", "Loire-Atlantique (44)"),
        ("Ville de Bordeaux", "Nouvelle-Aquitaine", "Gironde (33)"),
        ("Communauté de communes Terroir de Caux", "Normandie", "Seine Maritime (76)"),
    ],
    _FPE: [
        ("Préfecture de la Haute-Garonne", "Occitanie", "Haute-Garonne (31)"),
        ("Ministère de l'Intérieur", "Île-de-France", "Paris (75)"),
        ("Rectorat de l'académie de Strasbourg", "Grand Est", "Bas-Rhin (67)"),
        (
            "Direction départementale des finances publiques du Rhône",
            "Auvergne-Rhône-Alpes",
            "Rhône (69)",
        ),
        ("Préfecture de la Gironde", "Nouvelle-Aquitaine", "Gironde (33)"),
        (
            "Direction régionale de l'environnement de Normandie",
            "Normandie",
            "Calvados (14)",
        ),
    ],
}

_VERSANT_BADGES = {
    _FPH: "fr-badge--green-emeraude",
    _FPT: "fr-badge--purple-glycine",
    _FPE: "fr-badge--blue-ecume",
}
_TELEWORK_DOMAINS = {_ADMIN, _DIGITAL}
_NEWEST = date(2026, 11, 17)
_DAYS_SPREAD = 120
TOTAL = 500


def _generated(index: int) -> dict:
    domain, versant, title = _JOBS[index % len(_JOBS)]
    employers = _EMPLOYERS[versant]
    employer, region, place = employers[
        (index * 5 + index // len(_JOBS)) % len(employers)
    ]
    return {
        "title": f"{title} (H/F)",
        "domain": domain,
        "region": region,
        "place": place,
        "versant": versant,
        "employer": employer,
        "since": _NEWEST - timedelta(days=(index * 7) % _DAYS_SPREAD),
        "telework": domain in _TELEWORK_DOMAINS and (index // len(_JOBS)) % 2 == 0,
    }


OFFERS = [
    {**offer, "id": index, "badge": _VERSANT_BADGES[offer["versant"]]}
    for index, offer in enumerate(
        _HAND_WRITTEN + [_generated(i) for i in range(TOTAL - len(_HAND_WRITTEN))]
    )
]
