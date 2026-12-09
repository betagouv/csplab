PAGE_TEMPLATES = {
    "actualite": {
        "label": "Actualité",
        "description": "Une nouvelle à annoncer : accroche, faits marquants, lien.",
        "title": "Nouvelle actualité",
        "body": [
            (
                "banner",
                {
                    "title": "Titre de votre actualité",
                    "text": "Une phrase d'accroche qui donne envie de lire la suite.",
                    "button_label": "",
                    "button_url": "",
                },
            ),
            ("section_title", {"title": "Ce qu'il faut retenir"}),
            ("text", "<p>Racontez l'actualité en quelques paragraphes.</p>"),
            (
                "highlight",
                {"text": "La phrase ou la date à ne pas manquer."},
            ),
            (
                "buttons",
                {
                    "buttons": [
                        {
                            "label": "En savoir plus",
                            "url": "https://choisirleservicepublic.gouv.fr/",
                            "secondary": False,
                        }
                    ]
                },
            ),
        ],
    },
    "evenement": {
        "label": "Événement",
        "description": "Un salon, une rencontre, une journée portes ouvertes.",
        "title": "Nouvel événement",
        "body": [
            (
                "banner",
                {
                    "title": "Nom de l'événement",
                    "text": "Date et lieu en une phrase.",
                    "button_label": "S'inscrire",
                    "button_url": "https://choisirleservicepublic.gouv.fr/",
                },
            ),
            (
                "key_figures",
                {
                    "figures": [
                        {"value": "12 mars", "label": "date"},
                        {"value": "9 h - 17 h", "label": "horaires"},
                    ]
                },
            ),
            ("section_title", {"title": "Au programme"}),
            ("text", "<ul><li>Première rencontre</li><li>Deuxième rencontre</li></ul>"),
            (
                "alert",
                {
                    "kind": "info",
                    "title": "Inscription conseillée",
                    "text": "Précisez ici comment s'inscrire.",
                },
            ),
        ],
    },
    "fiche-metier": {
        "label": "Fiche métier",
        "description": "Présenter un métier : missions, chiffres, questions.",
        "title": "Nouvelle fiche métier",
        "body": [
            (
                "banner",
                {
                    "title": "Nom du métier",
                    "text": "Le métier en une phrase.",
                    "button_label": "",
                    "button_url": "",
                },
            ),
            ("section_title", {"title": "Les missions"}),
            ("text", "<p>Décrivez les missions principales.</p>"),
            (
                "key_figures",
                {
                    "figures": [
                        {"value": "1 000", "label": "agents exercent ce métier"},
                        {"value": "A", "label": "catégorie"},
                    ]
                },
            ),
            ("section_title", {"title": "Questions fréquentes"}),
            (
                "accordion",
                {
                    "entries": [
                        {
                            "title": "Comment y accéder ?",
                            "content": "<p>Précisez le concours ou le recrutement.</p>",
                        }
                    ]
                },
            ),
        ],
    },
    "page-information": {
        "label": "Page d'information",
        "description": "Une page de contenu simple : titres, texte, un encadré.",
        "title": "Nouvelle page d'information",
        "body": [
            ("section_title", {"title": "Titre de la première partie"}),
            ("text", "<p>Votre texte.</p>"),
            (
                "alert",
                {
                    "kind": "info",
                    "title": "À savoir",
                    "text": "Une information importante.",
                },
            ),
            ("section_title", {"title": "Titre de la deuxième partie"}),
            ("text", "<p>Votre texte.</p>"),
        ],
    },
}
