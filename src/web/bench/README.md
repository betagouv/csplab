# Banc de mesure (Playwright)

Mesure des pages sans rien installer de plus que ce que le projet a déjà
(`playwright`, `axe-playwright-python`, Chromium en cache). Ce dossier n'est pas
collecté par pytest (`testpaths` ne contient que `tests` et `web/tests`, et aucun
fichier ne s'appelle `test_*.py`).

Toutes les commandes se lancent depuis `src/web`.

## Mesurer n'importe quelle adresse

    .venv/bin/python bench/mesure.py URL [URL …] [--passages 9] [--cpu 4] [--reseau 4g-lente|aucun] [--json sortie.json]

Pour chaque adresse : LCP, FCP, CLS, TBT (approximation par les tâches longues), nombre de
requêtes, octets transférés, à froid (contexte neuf) puis à chaud (second chargement).
Un passage de chauffe est écarté, les adresses sont alternées d'un passage à l'autre, le
tableau donne médiane [min–max].

## Le parcours « offres » (trois versions)

    .venv/bin/python bench/parcours_offres.py --base http://127.0.0.1:8001 --sortie resultats/

Mesure en une fois : les sept étapes du parcours (processeur ×4 sans latence réseau, puis
4G lente), l'équivalence sans JavaScript, axe, le parcours au clavier seul, le poids des
fichiers ajoutés (gzip -9 des fichiers servis), puis écrit `resultats.json` et `rapport.md`
(verdict contre la règle de décision). `--seulement etapes sans_js axe clavier poids`
n'exécute qu'une partie.

Autres montages : `--version nom=/chemin[:live]` (répétable). La première version est la
référence ; `live` signale un filtrage sans bouton « Rechercher ». Le montage doit exposer
les mêmes champs (`#offers-q`, `#offers-lieu`, `#offers-teletravail`, bouton de recherche
dans `form[role=search]`), une pagination en `nav a`, des cartes `h3 a` dont l'adresse se
termine par l'identifiant de l'offre, un compteur « N offre(s) d'emploi » dans un `h2`, un
titre « Missions » dans le détail, un bouton « Ajouter aux favoris » / « Retirer des
favoris ». Pour un autre parcours, copier `parcours.py` : seules les étapes changent, le
reste (`banc.py`) est générique.

## Conditions de la mesure

- Serveur proche de la production : `mise run web:emulate-prod` (port 8001, `DEBUG=False`).
  Jamais le serveur de développement : barre de debug, rechargement automatique, fichiers
  statiques non compressés.
- Processeur ×4 par CDP (`Emulation.setCPUThrottlingRate`) ; « 4G lente » = latence 150 ms,
  1,6 Mbit/s descendant, 0,75 Mbit/s montant (`Network.emulateNetworkConditions`).
- Un contexte de navigateur neuf par passage à froid, 9 passages comptés plus 1 de chauffe.
- Le délai d'un filtre court de l'action à deux `requestAnimationFrame` après la liste et le
  compteur à jour ; il est mesuré côté Python (quelques ms de dialogue CDP inclus).
- Les listes déroulantes natives ne réagissent pas aux flèches dans Chromium sans écran :
  le parcours au clavier choisit la région en tapant ses premières lettres, comme un
  utilisateur le ferait.

## Limites

- Un seul processus `runserver`, sans proxy : pas de compression des réponses dynamiques
  (le JSON de l'îlot est servi non compressé, son poids gzip est calculé à part).
- Le processeur ×4 simule un appareil lent, il ne remplace pas une mesure sur appareil réel.
- Chromium seulement.
