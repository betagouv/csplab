# Referentiel

Shared Kernel — cross-service objects for the CSPLab monorepo.

**No Django, no ORM — only `ddd` and `pydantic`.**

## Contents

- `value_objects/` — `Verse`, `GeographicalArea`, `Category`, `Region`, `Department`, `Country`, `OfferNature`, `ContractKind`, `LimitDate`, `Localisation`, …
- `entities/` — `Offer`, `Corps`, `Concours`, `Metier`, `Document`, `Organisme`, `News`, `Manifest`, …
- `tests/examples/` — exemples JSON du contrat des actualités, pour les tests des services
- `events/` — événements de domaine partagés
- `exceptions/` — domain errors partagées
- `repositories/` — interfaces de repository (protocols)
- `services/` — interfaces de services (protocols)
- `gateways/` — interfaces de gateways (protocols)

## Dependency rules

| Allowed | Forbidden |
|---------|-----------|
| `ddd`, `pydantic`, `pydantic-extra-types`, stdlib | Django, DRF, ORM, `web`, `ingestion` |

## Contrat des actualités

L'outil éditorial écrit les contenus, le site les lit. Le format est dans `entities/news.py`, des exemples dans `tests/examples/`.

| Fichier | Contenu |
|---------|---------|
| `manifest.json` | la liste des contenus en ligne, avec l'empreinte de chaque fichier |
| `news/<id>.json` | une actualité |
| `images/<nom>` | une image, nommée par l'empreinte SHA-256 de son contenu |

### Vie d'un contenu

- Un contenu est en ligne quand le manifeste le liste, sauf s'il a été retiré en urgence côté site.
- À la publication, l'outil écrit les images, puis le fichier, puis le manifeste.
- Au retrait, l'outil met à jour le manifeste, puis efface le fichier. Une nouvelle publication le recrée avec le même identifiant.
- Un contenu retiré en urgence côté site le reste, même publié à nouveau, jusqu'à un geste volontaire côté site.
- L'outil n'efface une image que lorsque plus aucun contenu en ligne ne l'utilise, et après un délai qui laisse au site le temps de relire le manifeste.
- Quand `expires_at` est passé, le site n'affiche plus le contenu, même si le manifeste le liste encore.
- Un manifeste sans entrée veut dire qu'aucun contenu n'est en ligne.

### Écriture

L'outil construit les blocs avec les classes du contrat et écrit toutes les clés. Un champ facultatif vide s'écrit `null`, un corps vide `[]`. Un texte alternatif oublié ne s'écrit pas `null` : l'outil refuse la publication.

### Empreinte

- `content_digest` se calcule sur les octets du fichier, tels qu'ils sont écrits et reçus.
- Le site compare l'empreinte avant de lire le contenu.
- Le site conserve les octets reçus : un bloc ignoré aujourd'hui s'affichera quand le site saura le lire.

### Erreurs de lecture

Dans tous les cas, le site signale l'erreur et réessaie à la lecture suivante.

- Manifeste absent, illisible ou de version inconnue : le site garde toute sa copie.
- Fichier absent, refusé, de version inconnue ou d'empreinte différente : le site garde sa copie de ce contenu et lit les autres.

### Faire évoluer le format

- Un champ, un bloc ou un type de contenu inconnu est ignoré. On peut donc en ajouter sans changer la version. Un champ ajouté a une valeur par défaut, pour que les fichiers déjà écrits restent lisibles.
- Tout type de contenu a un UUID et la même forme d'entrée dans le manifeste.
- Accepter une nouvelle valeur dans un champ existant, comme un format d'image, demande de livrer d'abord le site.
- Retirer un champ, le renommer ou changer son sens demande une nouvelle version. On livre d'abord le site, qui lit les deux versions, puis l'outil.

### Texte alternatif

La clé `alt` est toujours présente. `null` veut dire « image décorative, déclarée par la personne qui rédige » : le site écrit alors `alt=""`. Une clé absente, un texte vide ou fait d'espaces sont refusés. Une image qui est le seul contenu d'un lien ne peut pas être décorative.

### HTML des paragraphes

Balises : `p`, `br`, `strong`, `b`, `em`, `i`, `sup`, `ul`, `ol`, `li`, `a`. Seul attribut : `href` sur `a`, en `http`, `https` ou `mailto`. Le site applique cette liste à l'affichage.
