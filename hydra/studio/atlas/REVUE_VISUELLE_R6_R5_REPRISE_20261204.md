# Revue visuelle HYDRA — reprises ciblées R6/R5

**Date :** 4 décembre 2026  
**Périmètre :** examen manuel des rendus Blender `hero`, `front` et `top` en 1920 × 1080, complété par la réouverture des fichiers `.blend`, le recomptage des triangles évalués et la mesure des enveloppes.  
**Exécutions :** [campagne initiale 6 assets](https://github.com/glaby91/moteur3d-scene/actions/runs/47363383862), [reprise console](https://github.com/glaby91/moteur3d-scene/actions/runs/47364831757), [reprise finale jardinière](https://github.com/glaby91/moteur3d-scene/actions/runs/47368113446).

L’échelle reste cohérente avec les revues précédentes : **9/10 représente le seuil visuel visé pour un visa final**. Les rendus montrent une amélioration nette des fonctions auparavant absentes ou peu lisibles. Aucun asset n’atteint encore ce seuil. Les six éléments restent donc en `REVIEWED_REWORK_REQUIRED`; aucun n’est accepté pour assemblage. Les notes portent uniquement sur l’apparence rendue, sans validation utilisateur, fonctionnelle, d’interface ni de fabrication.

## Revue asset par asset

| Asset | Révision | Note | Avis visuel |
|---|---:|---:|---|
| AET-CONV-001 — Convertisseur fictif | R5 | 8/10 | Le noyau lumineux, les anneaux de champ et les conduits rendent le principe de conversion identifiable. Concept visuel convaincant, mais les transferts et interfaces restent fictifs et non validés. |
| BIO-PLANT-001 — Ficus architectural | R5 | 8/10 | La couronne dense et les branches donnent maintenant une silhouette de ficus lisible. Le feuillage reste géométrique et certaines formes se répètent. |
| BIO-PLANTER-001 — Jardinière monumentale | R6 | 7/10 | Bac, substrat et végétation sont présents; les plants sont répartis en deux rangées décalées, de tailles et d’orientations variées. Le rendu est propre sans le bandeau sombre de la version précédente, mais le feuillage reste stylisé et la plantation assez régulière. |
| CLG-HX-001 — Échangeur à plaques | R6 | 8/10 | Le paquet de plaques, le cadre avec tirants et les quatre raccords identifient clairement l’échangeur. Le gros faisceau supérieur reste dominant et la variation des plaques peut gagner en finesse. |
| CTL-CONSOLE-001 — Console de supervision | R6 | 8/10 | L’écran est intégré à la console; les boutons et la commande de pointage sont fixés au pupitre. La fonction est claire. La silhouette et les supports restent simples pour une console de supervision. |
| CTL-JBOX-001 — Boîte de jonction | R5 | 8/10 | Le couvercle, les vis, le repérage et les trois presse-étoupes se voient à l’échelle de l’objet. Les passages des raccords restent symboliques, sans démonstration d’interface compatible. |

## Contrôle des fichiers et enveloppes

| Asset | Dimensions cataloguées (mm) | Dimensions mesurées (mm) | Triangles évalués |
|---|---:|---:|---:|
| AET-CONV-001 | 2200 × 1500 × 2600 | 2200 × 1500 × 2600 | 65 660 |
| BIO-PLANT-001 | 1600 × 1600 × 2800 | 1600 × 1600 × 2800 | 128 636 |
| BIO-PLANTER-001 | 1400 × 600 × 650 | 1400 × 600 × 650 | 22 000 |
| CLG-HX-001 | 1200 × 850 × 1800 | 1200 × 850,5 × 1800 | 47 772 |
| CTL-CONSOLE-001 | 1800 × 850 × 1150 | 1800 × 850 × 1150 | 34 926 |
| CTL-JBOX-001 | 300 × 160 × 250 | 300 × 160 × 250 | 10 789 |

Les six fichiers `.blend` ont été rouverts et leurs triangles évalués recomptés. Les dimensions restent dans la tolérance de 0,5 mm; pour l’échangeur, l’écart de 0,5 mm sur l’axe Y est à la limite supérieure admise. Les enveloppes ne valident pas les ports, les raccordements, les collisions, le fonctionnement ni la fabrication.

**Décision de revue :** `REVIEWED_REWORK_REQUIRED` pour les six assets. Conserver ces fichiers comme prototypes révisés; ne pas les déclarer acceptés pour assemblage avant nouvelle amélioration visuelle et validation des interfaces.
