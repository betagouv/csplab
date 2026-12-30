# CSPLab

CSPLab accompagne le travail des employeurs de la fonction publique. La [page de la startup d'État](https://beta.gouv.fr/startups/csplab.html) présente le projet, qui est en cours de développement.

## Services

- [`src/web`](src/web) : l'ATS, l'espace candidat, la recherche d'offres, l'espace éditorial et l'API d'ingestion de contenus
- [`src/cms`](src/cms) : l'outil de rédaction des actualités du site grand public, avec Wagtail, séparé du site
- [`src/ingestion`](src/ingestion) : la récupération des offres et des référentiels
- [`src/ocr`](src/ocr) : l'extraction du texte des PDF
- [`src/notebook`](src/notebook) : l'analyse et le prototypage, avec Jupyter
- [`libs`](libs) : les bibliothèques Python que les services partagent

## Documentation

- [Installation](docs/guides/installation.md)
- [Commandes courantes](docs/guides/mise.md)
- [Guides](docs/guides)
- [Contribution](CONTRIBUTING.md)
