---
titre: "Offres : une `url_candidature` invalide est rejetée avec un message clair"
type: corrige
date: 2026-12-01
pr: 2748
liens:
  - https://github.com/betagouv/csplab/issues/2725
---

`POST /api/v1/offres/creer_modifier` : une offre dont `url_candidature` n'est pas une
URL `http` ou `https` valide (par exemple `ftp://…` ou un port hors limites) était déjà
rejetée dans `errors`, mais avec un message technique en anglais. Elle est désormais
rejetée avec `{"url_candidature": ["Saisissez une URL http ou https valide."]}`.

Le champ `error` d'une offre rejetée est toujours un objet, comme le documente le
schéma : il n'est plus jamais une chaîne de caractères.
