# My-disco
## Avant chaque publication

1. `git fetch` puis `git merge --ff-only origin/main` : une autre conversation modifie aussi ce dépôt (Mode DJ, My Clubbing).
2. `python3 tests/bugs.py` (ou par partie : `lecture`, `reseau`, `integre`, `ecrans`, `retourne`, `avis`, `annee`), puis `python3 tests/horsligne.py` et `python3 tests/mixage.py`. Aucun échec toléré.
3. Changer `VER` dans `index.html`, sinon l'iPhone garde l'ancienne version.
4. Tout nouveau bug signalé reçoit d'abord un test dans `tests/bugs.py`, puis sa correction.

## Leçons des bugs passés

- Ne jamais lancer la musique sur un autre appareil que l'iPhone sans choix explicite (elle était partie sur la télé).
- iOS endort Spotify après une pause : l'iPhone disparaît des appareils. Le réveil doit reprendre la lecture seul.
- iOS peut recharger My Disco pendant un passage par Spotify : l'ordre de lecture est gardé (`md-pend`).
- Les liens Spotify s'ouvrent par `spotify:type:identifiant`, jamais par l'adresse d'accueil.
- Spotify peut accepter un ordre sans jouer : toujours vérifier.
- Toute requête a une durée limite et un message clair en cas d'échec.
- Le son du lecteur intégré ne démarre que depuis un appui. Ne pas renseigner `mediaSession.metadata` (coupures signalées au verrouillage).
- Vérifier chaque écran en portrait, petit iPhone et paysage, dans tous les habillages : boutons rognés, menu ou rubrique disparus.
- Ne pas repousser une rubrique existante en bas de page en ajoutant une nouveauté.

## Direction artistique

- Les pochettes d'abord : entières, jamais recadrées, sans carte autour ni texte dessus.
- Une seule signature visuelle : la boule à facettes du DJ, teintée par le disque en cours (`--now`).
- Menu en bas en portrait, à gauche en paysage. Commandes secondaires en icônes nommées (`.ica`), un seul bouton plein par écran.
- Toute nouveauté se vérifie dans les quatre habillages.

## Données et ouverture hors connexion

- `sw.js` garde la page, les polices et les pochettes, jamais l'API Spotify ni la connexion. Une adresse simple s'ouvre depuis l'iPhone puis se met à jour derrière ; une adresse avec `?` passe par le réseau. `tests/horsligne.py` vérifie qu'une nouvelle version s'installe toujours.
- Avis (`up`, `no`, `noA`), apprentissage (`fb`, `sk`, `hist`, `hr`) et statistiques (`st`) vivent dans `S`, survivent à la déconnexion (`md-vital`) et entrent dans la sauvegarde. Toute nouvelle donnée durable s'ajoute à `VIT`.
- À la restauration, seules les formes connues sont reprises : ne jamais injecter le contenu d'un fichier sans contrôle.

## Table de mixage (`clubbing.html`)

- Spotify interdit de mixer ou superposer ses titres et ne donne pas le son : ne jamais l'y brancher. My Disco met Spotify en pause avant d'ouvrir la table.
- La musique vient d'Audius (API publique, sans clé), des fichiers de l'utilisateur et des morceaux fabriqués. Les titres en ligne restent en mémoire, jamais stockés.
- Enregistrement bloqué si un morceau en ligne n'est pas sous licence Creative Commons autorisant les dérivés (`recOk`).
- Décodage à 32 kHz et durée limitée à 9 minutes, pour tenir dans la mémoire de l'iPhone.
