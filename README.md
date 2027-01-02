# My-disco
## Avant chaque publication

1. `git fetch` puis `git merge --ff-only origin/main` : une autre conversation modifie aussi ce dépôt (bouton DJ).
2. `python3 tests/bugs.py` (ou par partie : `lecture`, `reseau`, `integre`, `ecrans`, `retourne`, `avis`, `annee`), puis `python3 tests/horsligne.py`. Aucun échec toléré.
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

## Mixage

- Le bouton « Hordep » (nom de scène, modifiable dans les réglages) ouvre djay, seule voie autorisée pour mixer Spotify. My Disco met Spotify en pause avant.
- L'ancienne table My Clubbing (deux platines, Audius, fichiers) a été retirée à la demande de Pierre ; elle reste dans l'historique, commit `f826632`. Ne pas la remettre sans demande.

## Fréquence de l'algorithme

- Écoutes récentes : relevées toutes les 5 minutes appli ouverte et à chaque retour (`count_`, journal `S.rl`). Goûts (`profil_`) : 2 h, ou 10 min dès 8 nouvelles écoutes. Mix et moments : chaque jour, et dès 15 nouvelles écoutes, au plus toutes les 3 h (`due`).
- File d'attente : l'API ne permet pas d'y retirer un titre. `resuite` relance la suite sans lui seulement si elle est connue exactement ; sinon `sift` le passe à son arrivée, appli au premier plan.
- `tests/mock.py` ouvre `T_()` pour lire l'état interne : jamais dans l'appli publiée.
