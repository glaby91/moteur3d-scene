# Scripts WOS liés à la scène

La branche de préparation de la scène V17.653 contient un manifeste et un script WOS v0.2 exécutable. Le script ne contient que les routes prises en charge par le runtime WARP :

- la touche O émet l’action `verriere.toggle`;
- `Scene.tick()` émet les actions d’environnement et d’audio à 20 Hz.

## Livraison

`manifest.json` fixe la révision `V17.653` et le SHA-256 de `scene_runtime.wos`. Le workflow de préparation copie ces fichiers dans `benchmark-civic/scripts/`; la validation d’archive contrôle ensuite la révision et chaque empreinte. Les erreurs de révision ou de ressource arrêtent la préparation.

Le moteur conserve une voie de secours si le bundle est absent ou invalide. Les scripts ne sont pas exécutés sur le thread de rendu.

## Threads

WOS tourne dans un thread dédié. PhysicsCore tourne dans un thread distinct; les actions de verrière lui sont transmises par la file de commandes de WARP. Le moteur physique calcule les deux coulissants et leurs butées. Le thread de rendu applique les déplacements sérialisés avec le rendu.

## Heure, lumières et son

Les contrôles d’heure solaire, de cycle jour/nuit et d’éclairage extérieur apparaissent dans le panneau détachable « Moteur physique ». Le tick WOS pilote la mise à jour de l’heure; l’éclairage automatique reste relié à cette heure.

L’action audio du tick suit la caméra et applique une transition douce. Le moteur atténue et filtre le son à l’intérieur des deux géodes, dérivées des objets de facettes de la scène. L’ambiance de la place garde son atténuation spatiale par distance. Le lecteur hors ligne et son fichier audio restent fournis par le package WARP; le ZIP de scène n’embarque pas une seconde copie du WAV.

La release stable V17.653 n’est pas modifiée par cette branche de préparation.
