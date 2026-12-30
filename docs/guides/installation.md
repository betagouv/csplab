# Installation

## Prérequis

- [mise](https://mise.jdx.dev/getting-started.html), qui installe ensuite les autres outils du dépôt.
- Docker et Docker Compose, par exemple avec Colima, Docker Desktop ou OrbStack.
- Une [clé d'API Scaleway](https://www.scaleway.com/en/docs/iam/how-to/create-api-keys/) et le projet CSPLab, fournis par l'équipe, pour les [secrets](env_variables.md).
- Pour le service OCR, [poppler](https://poppler.freedesktop.org/) et [tesseract](https://tesseract-ocr.github.io/tessdoc/Installation.html) avec le français : `tesseract-lang` sur macOS, `tesseract-ocr-fra` sur Linux.

## Première installation

```bash
git clone https://github.com/betagouv/csplab.git
cd csplab
mise install
mise x -- scw init
mise run onboard
```

`mise run onboard` crée les fichiers `env.d/`, démarre les [services locaux](local_services.md), installe les dépendances et les hooks git, applique les migrations et crée deux comptes d'administration : celui du web, dont les identifiants sont dans `env.d/web`, et celui de l'[outil éditorial](../../src/cms/README.md), dans `env.d/cms`.

Relancée, la commande conserve les fichiers `env.d/` et les bases, mais peut réécrire les notebooks `.ipynb` : les sauvegarder avant.

`mise run dev` lance ensuite l'ATS. Le [guide de mise](mise.md) donne les autres commandes et les solutions aux blocages courants.
