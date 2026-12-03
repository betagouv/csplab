"""Structures employeuses factices, rangées par versant puis par type de structure.

Le jeu est généré de façon déterministe et contient les employeurs des offres
factices de `stub_offers`.
"""

FPE = "Fonction publique de l'État"
FPT = "Fonction publique Territoriale"
FPH = "Fonction publique Hospitalière"

VERSANTS = [FPE, FPT, FPH]

_DEPARTMENTS = [
    ("01", "de l'Ain", "Bourg-en-Bresse"),
    ("02", "de l'Aisne", "Laon"),
    ("03", "de l'Allier", "Moulins"),
    ("04", "des Alpes-de-Haute-Provence", "Digne-les-Bains"),
    ("05", "des Hautes-Alpes", "Gap"),
    ("06", "des Alpes-Maritimes", "Nice"),
    ("07", "de l'Ardèche", "Privas"),
    ("08", "des Ardennes", "Charleville-Mézières"),
    ("09", "de l'Ariège", "Foix"),
    ("10", "de l'Aube", "Troyes"),
    ("11", "de l'Aude", "Carcassonne"),
    ("12", "de l'Aveyron", "Rodez"),
    ("13", "des Bouches-du-Rhône", "Marseille"),
    ("14", "du Calvados", "Caen"),
    ("15", "du Cantal", "Aurillac"),
    ("16", "de la Charente", "Angoulême"),
    ("17", "de la Charente-Maritime", "La Rochelle"),
    ("18", "du Cher", "Bourges"),
    ("19", "de la Corrèze", "Tulle"),
    ("2A", "de la Corse-du-Sud", "Ajaccio"),
    ("2B", "de la Haute-Corse", "Bastia"),
    ("21", "de la Côte-d'Or", "Dijon"),
    ("22", "des Côtes-d'Armor", "Saint-Brieuc"),
    ("23", "de la Creuse", "Guéret"),
    ("24", "de la Dordogne", "Périgueux"),
    ("25", "du Doubs", "Besançon"),
    ("26", "de la Drôme", "Valence"),
    ("27", "de l'Eure", "Évreux"),
    ("28", "d'Eure-et-Loir", "Chartres"),
    ("29", "du Finistère", "Quimper"),
    ("30", "du Gard", "Nîmes"),
    ("31", "de la Haute-Garonne", "Toulouse"),
    ("32", "du Gers", "Auch"),
    ("33", "de la Gironde", "Bordeaux"),
    ("34", "de l'Hérault", "Montpellier"),
    ("35", "d'Ille-et-Vilaine", "Rennes"),
    ("36", "de l'Indre", "Châteauroux"),
    ("37", "d'Indre-et-Loire", "Tours"),
    ("38", "de l'Isère", "Grenoble"),
    ("39", "du Jura", "Lons-le-Saunier"),
    ("40", "des Landes", "Mont-de-Marsan"),
    ("41", "de Loir-et-Cher", "Blois"),
    ("42", "de la Loire", "Saint-Étienne"),
    ("43", "de la Haute-Loire", "Le Puy-en-Velay"),
    ("44", "de la Loire-Atlantique", "Nantes"),
    ("45", "du Loiret", "Orléans"),
    ("46", "du Lot", "Cahors"),
    ("47", "de Lot-et-Garonne", "Agen"),
    ("48", "de la Lozère", "Mende"),
    ("49", "de Maine-et-Loire", "Angers"),
    ("50", "de la Manche", "Saint-Lô"),
    ("51", "de la Marne", "Châlons-en-Champagne"),
    ("52", "de la Haute-Marne", "Chaumont"),
    ("53", "de la Mayenne", "Laval"),
    ("54", "de Meurthe-et-Moselle", "Nancy"),
    ("55", "de la Meuse", "Bar-le-Duc"),
    ("56", "du Morbihan", "Vannes"),
    ("57", "de la Moselle", "Metz"),
    ("58", "de la Nièvre", "Nevers"),
    ("59", "du Nord", "Lille"),
    ("60", "de l'Oise", "Beauvais"),
    ("61", "de l'Orne", "Alençon"),
    ("62", "du Pas-de-Calais", "Arras"),
    ("63", "du Puy-de-Dôme", "Clermont-Ferrand"),
    ("64", "des Pyrénées-Atlantiques", "Pau"),
    ("65", "des Hautes-Pyrénées", "Tarbes"),
    ("66", "des Pyrénées-Orientales", "Perpignan"),
    ("67", "du Bas-Rhin", "Strasbourg"),
    ("68", "du Haut-Rhin", "Colmar"),
    ("69", "du Rhône", "Lyon"),
    ("70", "de la Haute-Saône", "Vesoul"),
    ("71", "de Saône-et-Loire", "Mâcon"),
    ("72", "de la Sarthe", "Le Mans"),
    ("73", "de la Savoie", "Chambéry"),
    ("74", "de la Haute-Savoie", "Annecy"),
    ("75", "de Paris", "Paris"),
    ("76", "de la Seine-Maritime", "Rouen"),
    ("77", "de Seine-et-Marne", "Melun"),
    ("78", "des Yvelines", "Versailles"),
    ("79", "des Deux-Sèvres", "Niort"),
    ("80", "de la Somme", "Amiens"),
    ("81", "du Tarn", "Albi"),
    ("82", "de Tarn-et-Garonne", "Montauban"),
    ("83", "du Var", "Toulon"),
    ("84", "de Vaucluse", "Avignon"),
    ("85", "de la Vendée", "La Roche-sur-Yon"),
    ("86", "de la Vienne", "Poitiers"),
    ("87", "de la Haute-Vienne", "Limoges"),
    ("88", "des Vosges", "Épinal"),
    ("89", "de l'Yonne", "Auxerre"),
    ("90", "du Territoire de Belfort", "Belfort"),
    ("91", "de l'Essonne", "Évry-Courcouronnes"),
    ("92", "des Hauts-de-Seine", "Nanterre"),
    ("93", "de la Seine-Saint-Denis", "Bobigny"),
    ("94", "du Val-de-Marne", "Créteil"),
    ("95", "du Val-d'Oise", "Cergy"),
    ("971", "de la Guadeloupe", "Basse-Terre"),
    ("972", "de la Martinique", "Fort-de-France"),
    ("973", "de la Guyane", "Cayenne"),
    ("974", "de La Réunion", "Saint-Denis"),
    ("976", "de Mayotte", "Mamoudzou"),
]

_PER_DEPARTMENT = [
    (FPE, "Préfectures", "Préfecture {dept}"),
    (
        FPE,
        "Directions départementales",
        "Direction départementale des territoires {dept}",
    ),
    (
        FPE,
        "Directions départementales",
        "Direction départementale de l'emploi, du travail et des solidarités {dept}",
    ),
    (
        FPE,
        "Directions départementales",
        "Direction départementale de la protection des populations {dept}",
    ),
    (
        FPE,
        "Services déconcentrés de l'éducation",
        "Direction des services départementaux de l'éducation nationale {dept}",
    ),
    (
        FPE,
        "Finances publiques",
        "Direction départementale des finances publiques {dept}",
    ),
    (FPE, "Gendarmerie nationale", "Groupement de gendarmerie départementale {dept}"),
    (FPT, "Départements", "Conseil départemental {dept}"),
    (FPT, "Communes", "Ville {city}"),
    (FPT, "Communes", "Centre communal d'action sociale {city}"),
    (
        FPT,
        "Établissements publics locaux",
        "Service départemental d'incendie et de secours {dept}",
    ),
    (
        FPT,
        "Établissements publics locaux",
        "Centre de gestion de la fonction publique territoriale {dept}",
    ),
    (FPT, "Établissements publics locaux", "Office public de l'habitat {dept}"),
    (FPT, "Établissements publics locaux", "Syndicat départemental d'énergie {dept}"),
    (FPH, "Centres hospitaliers", "Centre hospitalier {city}"),
    (
        FPH,
        "Établissements de santé mentale",
        "Établissement public de santé mentale {dept}",
    ),
    (FPH, "Établissements pour personnes âgées", "EHPAD public {city}"),
    (FPH, "Instituts de formation", "Institut de formation en soins infirmiers {city}"),
    (
        FPH,
        "Établissements de l'enfance",
        "Centre départemental de l'enfance et de la famille {dept}",
    ),
]

_MINISTRIES = [
    "Ministère de l'Intérieur",
    "Ministère des Armées",
    "Ministère de la Justice",
    "Ministère de l'Éducation nationale",
    "Ministère de l'Économie et des Finances",
    "Ministère de la Culture",
    "Ministère du Travail",
    "Ministère de la Santé",
    "Ministère de l'Agriculture",
    "Ministère de la Transition écologique",
    "Ministère de l'Enseignement supérieur et de la Recherche",
    "Ministère de l'Europe et des Affaires étrangères",
    "Ministère des Sports",
    "Ministère de la Transformation et de la Fonction publiques",
    "Direction interministérielle du numérique",
    "Direction interministérielle de la transformation publique",
    "Direction générale de l'administration et de la fonction publique",
    "Secrétariat général du Gouvernement",
]

_ACADEMIES = [
    "Aix-Marseille",
    "Amiens",
    "Besançon",
    "Bordeaux",
    "Clermont-Ferrand",
    "Corse",
    "Créteil",
    "Dijon",
    "Grenoble",
    "Guadeloupe",
    "Guyane",
    "La Réunion",
    "Lille",
    "Limoges",
    "Lyon",
    "Martinique",
    "Mayotte",
    "Montpellier",
    "Nancy-Metz",
    "Nantes",
    "Nice",
    "Normandie",
    "Orléans-Tours",
    "Paris",
    "Poitiers",
    "Reims",
    "Rennes",
    "Strasbourg",
    "Toulouse",
    "Versailles",
]

_REGIONS = [
    "Auvergne-Rhône-Alpes",
    "Bourgogne-Franche-Comté",
    "Bretagne",
    "Centre-Val de Loire",
    "Corse",
    "Grand Est",
    "Guadeloupe",
    "Guyane",
    "Hauts-de-France",
    "Île-de-France",
    "La Réunion",
    "Martinique",
    "Mayotte",
    "Normandie",
    "Nouvelle-Aquitaine",
    "Occitanie",
    "Pays de la Loire",
    "Provence-Alpes-Côte d'Azur",
]

_INTERCOMMUNALITIES = [
    "Métropole de Lyon",
    "Métropole d'Aix-Marseille-Provence",
    "Métropole du Grand Paris",
    "Métropole européenne de Lille",
    "Bordeaux Métropole",
    "Toulouse Métropole",
    "Nantes Métropole",
    "Rennes Métropole",
    "Eurométropole de Strasbourg",
    "Métropole Nice Côte d'Azur",
    "Montpellier Méditerranée Métropole",
    "Grenoble-Alpes Métropole",
    "Métropole Rouen Normandie",
    "Brest métropole",
    "Dijon Métropole",
    "Orléans Métropole",
    "Tours Métropole Val de Loire",
    "Clermont Auvergne Métropole",
    "Metz Métropole",
    "Métropole du Grand Nancy",
    "Saint-Étienne Métropole",
    "Toulon Provence Méditerranée",
    "Établissements publics de coopération intercommunale",
]

_UNIVERSITY_HOSPITALS = [
    "Amiens",
    "Angers",
    "Besançon",
    "Bordeaux",
    "Brest",
    "Caen",
    "Clermont-Ferrand",
    "Dijon",
    "Grenoble",
    "Lille",
    "Limoges",
    "Lyon",
    "Marseille",
    "Martinique",
    "Montpellier",
    "Nancy",
    "Nantes",
    "Nice",
    "Nîmes",
    "Orléans",
    "Poitiers",
    "Reims",
    "Rennes",
    "Rouen",
    "Saint-Étienne",
    "Strasbourg",
    "Toulouse",
    "Tours",
    "Guadeloupe",
    "La Réunion",
]


def _of_city(city: str) -> str:
    if city.startswith("Le "):
        return f"du {city[3:]}"
    return f"de {city}"


def _generate() -> list[tuple[str, str, str]]:
    rows: list[tuple[str, str, str]] = []
    rows += [(FPE, "Administrations centrales", name) for name in _MINISTRIES]
    rows += [
        (FPE, "Services déconcentrés de l'éducation", f"Rectorat de l'académie de {a}")
        for a in _ACADEMIES
    ]
    rows += [(FPT, "Régions", f"Région {region}") for region in _REGIONS]
    rows += [(FPT, "Intercommunalités", name) for name in _INTERCOMMUNALITIES]
    rows += [
        (
            FPH,
            "Centres hospitaliers universitaires",
            f"Centre hospitalier universitaire de {c}",
        )
        for c in _UNIVERSITY_HOSPITALS
    ]
    rows.append(
        (
            FPH,
            "Centres hospitaliers",
            "Centre Hospitalier Intercommunal du Pays des Hautes Falaises de Fécamp",
        )
    )
    for _code, dept, city in _DEPARTMENTS:
        rows += [
            (versant, kind, pattern.format(dept=dept, city=_of_city(city)))
            for versant, kind, pattern in _PER_DEPARTMENT
        ]
    return sorted(set(rows), key=lambda row: (VERSANTS.index(row[0]), row[1], row[2]))


STRUCTURES = [
    {"id": index, "versant": versant, "type": kind, "name": name}
    for index, (versant, kind, name) in enumerate(_generate(), start=1)
]
