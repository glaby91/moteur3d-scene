# Scripts WOS liés à la scène

Ce dossier définit le contrat de livraison des scripts avec l’archive de scène. Il ne contient pas encore d’implémentation WOS exécutable : le runtime et les contrats audio/environnement doivent d’abord être ajoutés au moteur, sans compiler dans cette phase.

## Livraison prévue

Les fichiers de comportement seront placés dans l’archive à :

`benchmark-civic/scripts/`

Le générateur d’archive inclut déjà tous les fichiers présents dans le répertoire de staging (`stage.rglob("*")`). Le workflow de préparation appelle `tools/stage_scene_scripts.py` avant la précompilation native. Pour une nouvelle release, il échoue si le manifeste manque, si un fichier référencé est absent, si son SHA-256 est incorrect ou si la révision diffère. Les fichiers vérifiés sont copiés sous `benchmark-civic/scripts/`, puis l’archive ZIP les embarque avec le reste de la scène.

Fichiers prévus :

- `manifest.json` — révision de scène, version WOS, scripts d’entrée et ressources requises.
- `verriere.wos` — commandes de verrière, avec les butées et retours d’état du PhysicsCore.
- `scene_environment.wos` — heure, cycle jour/nuit et éclairage extérieur.
- `geode_audio_zones.wos` — ambiance de la place, atténuation dans le bâtiment et son filtré dans chacune des deux géodes.
- `audio/pripyat_radio.wav` et la configuration des émetteurs — ressources locales nécessaires à la lecture audio hors ligne.

Les noms sont le contrat de préparation. Les fichiers WOS ne seront ajoutés qu’avec les appels réellement pris en charge par le runtime, pour éviter de livrer des scripts qui ne peuvent pas s’exécuter.

## Threads d’exécution

Le runtime WOS tourne dans son propre thread. Le moteur physique tourne dans un thread séparé. WOS transmet des commandes au PhysicsCore par la file de commandes; le PhysicsCore publie ses changements d’état et butées dans la file d’événements consommée par WOS. Le rendu ne pilote ni la physique ni les scripts.

Le gestionnaire affiché dans le panneau détachable « Moteur physique » expose l’état et l’activation des scripts, mais l’exécution des règles d’heure, d’éclairage et d’ambiance reste dans WOS.

## Vérification de distribution

Avant toute publication de scène, le ZIP devra contenir le manifeste, chaque fichier `.wos` référencé et chaque ressource audio référencée. Le contrôle vérifiera aussi que la révision du manifeste correspond à celle de `SCENE_VERSION.json`. Aucun changement de la release V17.653 n’est effectué par cette préparation.
