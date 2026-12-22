# Scène de référence CSE WARP V17

Ce dépôt contient les données de la scène civique de référence de V17 : géométrie, instances, matériaux, textures et caméras. Il ne contient aucun exécutable ni code du moteur.

> **Révision officielle publiée :** V17.653 — scène principale avec deux géodes. [Archive native](https://github.com/glaby91/moteur3d-scene/releases/download/scene-reflect-V17.653/V17-scene.zip) · [Package objet et scripts WOS](https://github.com/glaby91/moteur3d-scene/releases/download/scene-reflect-V17.653/V17.653-object-scene-v1.zip) · [Release](https://github.com/glaby91/moteur3d-scene/releases/tag/scene-reflect-V17.653). Le paquet compagnon reprend la scène native sans la modifier et ajoute `benchmark-civic/object-scene-v1.json` ainsi que le bundle WOS versionné. La conversion a passé le contrôle de parité : 7 215 identifiants source vers 5 108 instances et 249 assets, avec une erreur maximale de 5,69e-14 m sur l’échantillon vérifié. Rapport : [parité objet](https://github.com/glaby91/moteur3d-scene/releases/download/scene-reflect-V17.653/object-scene-parity.json) · [manifeste](https://github.com/glaby91/moteur3d-scene/releases/download/scene-reflect-V17.653/OBJECT_SCENE_PACKAGE.json).

## Révision publiée

V17.647 établit le Geai moqueur détaillé issu du master UHD, sa suspension sur la trame acier et la façade vitrée. V17.648 conserve cette conception et densifie fortement les petites lumières intégrées aux plumes pour un rendu nocturne étincelant. V17.649 ajoute trois récepteurs miroir plans au bord ouest du bassin ; les surfaces ondulées restent une évolution distincte du moteur.

Les manifestes de travail gardent l’archive de base et les étapes de génération ; ils ne décrivent pas toujours le dernier asset publié. Pour le moteur et les utilisateurs, le `SCENE_VERSION.json` contenu dans l’asset de release fait foi. La dernière version publiée est V17.653.

## Télécharger et intégrer

La release contient `V17-scene.zip` et son manifeste `SCENE_VERSION.json`. Les liens permanents vers les derniers fichiers sont :

- [Archive de la scène publiée](https://github.com/glaby91/moteur3d-scene/releases/latest/download/V17-scene.zip)
- [Manifeste de la scène publiée](https://github.com/glaby91/moteur3d-scene/releases/latest/download/SCENE_VERSION.json)

Le dépôt moteur [CSE WARP](https://github.com/glaby91/moteur3d) valide la scène de référence séparément. Le moteur télécharge la scène publiée au démarrage si nécessaire ; son package Windows ne contient pas l’archive de scène. Le build officiel [V17.003 #587](https://github.com/glaby91/moteur3d/actions/runs/45080722276) a livré la scène V17.613.

## Scène historique de Pripiat — place centrale

Un package autonome de données est également disponible pour la **scène centrale de Pripiat** : la place, le Palais de la Culture Energetik et l’hôtel Polissya. L’archive contient le binaire de scène natif, les sources éditables et la documentation ; elle ne contient pas le moteur ni son exécutable.

[Télécharger le package de la scène centrale de Pripiat — Energetik, place et Polissya](https://github.com/glaby91/moteur3d-scene/releases/download/pripyat-scene-central-20261124.1/Pripyat-place-centrale-Energetik-Polissya.zip) · [Notes de la version](https://github.com/glaby91/moteur3d-scene/releases/tag/pripyat-scene-central-20261124.1)

## Faire évoluer la scène

Les fichiers de correction versionnés dans `tools/` produisent la scène publiée depuis l’archive de base. Le workflow principal `publish-reflect-scene.yml` publie les révisions optiques depuis `main`. Pour une modification de scène, incrémenter la révision, adapter la politique et épingler le compilateur. Le workflow historique est manuel et ne désigne plus une ancienne scène comme latest.

### V17.632 — nettoyage ciblé (27 novembre 2026)
Suppression des deux cloisons de mosaïque de verre, des cinq douches et de la dalle résiduelle de l'ancienne trémie du hall. Voir [rapport et périmètre](docs/V17.632-nettoyage.md). La publication reste conditionnée au workflow natif ; V17.631 conservée comme version de retour.

### V17.633 — neuf corrections du hall ouest
Dalle continue, cage ascenseur jusqu'au plafond, deux appliques verticales et deux vitraux sportifs autoportants. [Périmètre et contrôles](docs/V17.633-neuf-corrections.md). Publication conditionnée aux tests natifs.

### V17.634 — correction éclairage des appliques
14 sources existantes ajustées, sans changement géométrique. [Rapport](docs/V17.634-lumieres.md). À utiliser avec moteur V17.026 pour l'émission générique.


### V17.647 — maître détaillé, suspentes et façade vitrée

Le relief maître de 2 195 760 triangles est réduit à 65 870 triangles avec préservation des UV et des détails de gravure, sous le budget natif de 80 000 faces par maillage. La plaque et ses quatre boulons disparaissent ; deux câbles fins retiennent l’emblème à la traverse métallique. Cinquante-trois petites lentilles émissives suivent les plumes des ailes et de la queue. Les panneaux, bandes décoratives et le personnage de la travée centrale sont retirés, puis neuf vitrages sont ajoutés dans la trame existante. Le workflow natif reconstruit le BVH et l’index optique avant publication. [Rapport V17.647](docs/V17.647-master-mockingjay.md).

### V17.646 — emblème bronze visible

Le relief bronze est déplacé devant le mur-rideau pour qu’il soit visible. Le support sur plaque est retiré par la V17.647.

### V17.648 — constellation lumineuse étincelante

La géométrie du geai reste issue du master V17.647 ; seules ses incrustations lumineuses sont reprises. 160 lentilles blanc chaud, recalées par raycast sur les sillons des ailes et de la queue, dessinent le mouvement des plumes : 145 lentilles principales et 15 éclats d’accent plus grands et plus lumineux. Ces maillages émissifs n’ajoutent aucune source ponctuelle au moteur. La plaque reste supprimée, les deux suspentes acier et les vitrages de façade sont conservés. [Dossier V17.648](docs/V17.648-mockingjay-sparkle.md).

### V17.649 — miroirs hexagonaux suspendus

Trois miroirs à face plane, d’ouverture réfléchissante 4 m (sommet à sommet), sont suspendus devant le vitrage latéral ouest du hall, tournés vers le bassin. Leurs cadres aluminium et six câbles acier sont des objets distincts ; seule la face argentée est explicitement inscrite comme récepteur `planarReflection=enabled` pour Z Escargot. La fresque du mur de fond reste dégagée. La release native comprend les trois faces dans le cache runtime ; 29 vues de contrôle passent avec parité d’index. Cette intégration vérifie des récepteurs plans supplémentaires ; elle ne prétend pas résoudre les reflets d’une surface d’eau ondulée. [Dossier V17.649](docs/V17.649-miroirs-hexagonaux.md).


### V17.650 — Z-ORB

Ajout d'une Géode miroir de 12 m sur le parvis, à accès direct par trois marches, sans escalier intérieur. 310 panneaux après découpe, 620 récepteurs miroir indépendants, 639 instances et 15 458 triangles ajoutés, 12 sources lumineuses et 8 caméras. Le moteur reste inchangé. Le compilateur natif et ses deux tests ont réussi (run [49008469439](https://github.com/glaby91/moteur3d-scene/actions/runs/49008469439)). Les limites actuelles d'Escargot (quatre récepteurs, absence de récursivité) restent volontaires ; reflets incomplets et consommation mémoire à investiguer. Le diagnostic 009 est une branche du dépôt moteur, non fusionnée ici. V17.649 reste disponible pour retour arrière. Le générateur `tools/z_orb_650.py` est reproductible depuis V17.649 ; l'archive validée V17.650 ne doit pas être reconstruite sous le même tag.
