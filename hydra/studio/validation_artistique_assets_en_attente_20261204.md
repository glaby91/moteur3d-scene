# HYDRA-00-ALPHA — revue des assets en attente

**Date :** 4 décembre 2026  
**Périmètre :** les 30 prototypes de l’atlas marqués `FABRICATION_REQUESTED_NOT_REVIEWED`, les dernières révisions disponibles des assets existants, et le module de tuyauterie UHD.  
**Décision :** revue artistique réalisée ; aucun visa final à 9/10. Aucun assemblage général ni décimation.

## Sources et méthode

Les sources sont suivies sur [`glaby91/moteur3d-scene`, branche `feature/hydra-01-master`](https://github.com/glaby91/moteur3d-scene/tree/feature/hydra-01-master). Les lots Atlas 01 et 02 ont été fabriqués par Blender en arrière-plan dans les workflows GitHub Actions [lot 01](https://github.com/glaby91/moteur3d-scene/actions/runs/47228752051) et [lot 02](https://github.com/glaby91/moteur3d-scene/actions/runs/47228954924). Chaque archive fournit le `.blend`, trois vues rendues et un rapport.

J’ai ouvert et inspecté sous Blender 4.3.2 les **41 fichiers Blender** suivants : les 30 prototypes d’atlas, les révisions existantes Rotor R8, Colonne R10, Banc R9, Bouton R8, Jauge R8, PC-01 R8, LUMINA-C01 R4, LUMINA-P01 R5 et matériaux R6, le `pipe-kit-UHD.blend` et le Rotor R8E. Pour les 30 prototypes, j’ai comparé les vues hero/front/top, les dimensions nominales, les bornes et le nombre de triangles réellement évalué par Blender. Le contrôle n’a pas inclus une analyse complète manifold/dégénérescence des 30 maillages ni une simulation de raccordement.

## Résultats transversaux

- Les **30/30 sources Blender** des prototypes d’atlas s’ouvrent. Les bornes évaluées ne contiennent pas de valeurs non finies.
- **21/30** prototypes respectent leurs dimensions déclarées ; **9/30** présentent un écart dimensionnel, dont l’escalier, haut de 3 397,8 mm au lieu de 2 400 mm.
- Les comptes de triangles des rapports concordent avec les maillages évalués pour **28/30** prototypes. CTL-CONSOLE-001 annonce 15 353 contre 31 060 évalués ; PWR-CAB-001 annonce 29 745 contre 29 160 évalués. À réconcilier dans l’atlas.
- Les rapports nomment les prototypes de lots `R1`, tandis que leur champ `revision` indique `R3` ou `R4` pour les 30 fichiers. Le statut interne reste `UNREVIEWED_VISUAL_PROTOTYPE`. La nomenclature des révisions doit être harmonisée.
- Les matériaux communs CSE R6 sont procéduraux (bruit/voronoi et bump selon le matériau) : aucun nœud de texture image n’a été trouvé dans les 30 prototypes. Le rendu reste propre mais très uniforme et souvent clinique ; la bibliothèque n’a pas été vérifiée sur une même pièce sous plusieurs éclairages.
- Les rapports n’établissent aucun raccordement fonctionnel validé. Plusieurs pièces possèdent des ports indicatifs, mais leur statut d’interface est `TBD` ; il n’y a ni essai de continuité, ni collision, ni test hydraulique/électrique. Les dessins d’enveloppe de l’atlas ne sont pas des plans industriels détaillés.
- Le journal de 32 786 opérations concerne uniquement Rotor R8E. Il ne couvre pas les 30 prototypes.

## Revue des 30 prototypes d’atlas

Dimensions mesurées dans Blender en XYZ. Les écarts signalés ci-dessous comparent ces mesures aux dimensions nominales écrites dans les rapports.

| Asset | Dimensions mesurées (mm) | Triangles évalués | Avis artistique et point bloquant |
|---|---:|---:|---|
| AET-CONV-001 | 2 200 × 1 500 × 2 600 | 16 524 | Ressemble à une armoire générique ; redessiner autour d’un principe énergétique fictif clairement lisible. |
| AET-CORE-001 | 3 200 × 3 200 × 6 000 | 53 308 | Noyau en cage transparent, silhouette intéressante mais hiérarchie et fonction trop abstraites. |
| ARC-ARCH-001 | 3 595,7 × 450 × 4 197,9 | 25 272 | Arche en pierre assez générique ; écart de 4,3 mm en largeur et 2,1 mm en hauteur, signature CSE absente. |
| ARC-DOOR-001 | 1 600 × 240 × 2 600 | 16 612 | Porte vitrée lisible, mais quincaillerie, seuil, verrouillage et intégration au bâti restent faibles. |
| ARC-FLOOR-001 | 1 200 × 1 200 × 80 | 4 860 | Échantillon de dalle avec liseré ; joints, raccords et lecture à l’échelle de la place manquent. |
| ARC-LIFT-001 | 2 400 × 2 400 × 3 100 | 10 692 | Cage vitrée statique ; portes, rails, entraînement et liaison aux étages ne sont pas montrés. |
| ARC-RAIL-001 | 2 000 × 120 × 1 100 | 5 832 | Garde-corps propre mais générique ; angles, embouts et ancrages au sol absents. |
| ARC-STAIR-001 | 1 500 × 3 600 × 3 397,8 | 35 696 | Reprise dimensionnelle obligatoire : hauteur mesurée supérieure de 997,8 mm à la cible ; paliers non démontrés. |
| ARC-WALL-001 | 1 200 × 240 × 4 500 | 48 600 | Habillage très répétitif ; joints de panneaux, attaches et raccords de façade doivent porter le dessin. |
| BIO-FILTER-001 | 500 × 500 × 900 | 2 548 | Capsule claire de présentation, mais aucun chemin d’entrée/sortie ni mécanisme filtrant identifiable. |
| BIO-PLANT-001 | 1 459,8 × 1 507,4 × 2 764,2 | 81 212 | Arbre trop clairsemé ; 1 825 objets mesh. Dimensions sous la cible de 140,2 × 92,6 × 35,8 mm. Préférer des instances de feuillage contrôlées. |
| BIO-PLANTER-001 | 1 400 × 600 × 650 | 9 720 | Bac fonctionnel mais très standard ; intégration de la motte, drainage et langage CSE manquent. |
| CLG-HX-001 | 1 200 × 850 × 1 800 | 43 152 | Lit comme une armoire à quatre bossages, pas comme un échangeur ; empilement de plaques/serpentin et raccords à rendre lisibles. |
| CLG-PUMP-001 | 1 800 × 950 × 1 250 | 43 088 | Le groupe motopompe est le plus lisible des assets process ; conserver cette base, valider l’axe, les brides et les raccords. |
| CLG-RED-001 | 500 × 314 × 314 | 1 536 | Réducteur conique trop nu ; lèvres, brides, épaisseurs et continuité de section à reprendre. |
| CLG-SUPPORT-001 | 600 × 450 × 550 | 3 992 | Support générique ; fixation, réglage et interface de maintenance non lisibles. |
| CLG-TANK-001 | 1 800 × 1 800 × 2 400 | 11 556 | Réservoir identifiable mais dépouillé ; pieds, vidange, évent, instrumentation et accès manquent. |
| CLG-TEE-001 | 900 × 600 × 314 | 3 120 | Té reconnaissable mais sans détails d’assemblage ; alésages et raccords ne sont pas éprouvés. |
| CLG-VALVE-001 | 650 × 500 × 805 | 9 944 | Volant lisible, corps et tige restent sommaires ; hauteur inférieure de 45 mm à la cible. |
| CTL-CONSOLE-001 | 1 800 × 850 × 1 280,4 | 31 060 | L’interface flottante peut servir la supervision holographique, mais hauteur supérieure de 130,4 mm à la cible et total de triangles incohérent. |
| CTL-JBOX-001 | 300 × 150 × 250 | 3 468 | Boîtier très vide ; profondeur inférieure de 10 mm à la cible, presse-étoupes, vis et repérage manquent. |
| DEC-MOSAIC-001 | 2 400 × 82 × 1 600 | 1 011 852 | Motif mural lisible mais 1 041 meshes et plus d’un million de triangles pour un panneau plat ; épaisseur inférieure de 8 mm à la cible. Reconstruire le relief de façon maîtrisée. |
| FUR-CHAIR-001 | 650 × 621,9 × 1 100 | 11 164 | Chaise de bureau générique ; profondeur inférieure de 28,1 mm à la cible, finitions et ergonomie restent à préciser. |
| FUR-TABLE-001 | 1 600 × 800 × 760 | 53 736 | Silhouette sculpturale intéressante ; conserver la base, harmoniser le minéral avec le banc et montrer les assemblages. |
| PWR-CAB-001 | 1 000 × 600 × 2 100 | 29 160 | Armoire claire, manque de quincaillerie et d’interface câbles ; compte déclaré supérieur de 585 triangles. |
| PWR-ISO-001 | 300 × 232,5 × 400 | 3 468 | Interrupteur lisible mais profond de 52,5 mm au-delà de la cible ; états/contact électrique non démontrés. |
| PWR-TRAY-001 | 2 000 × 400 × 120 | 21 384 | Chemin de câble compréhensible ; coudes, jonctions, couvercles et suspentes à créer avant emploi en réseau. |
| SEC-SAS-001 | 2 400 × 2 200 × 2 900 | 7 776 | Volume vitré propre mais portes, joints, interverrouillage et circulation ne sont pas établis. |
| VENT-DUCT-001 | 1 600 × 500 × 400 | 11 664 | Tronçon rectangulaire nu ; brides, renforts, suspentes et continuité de gaine absents. |
| VENT-GRILLE-001 | 800 × 120 × 400 | 15 552 | Lames régulières et lisibles ; débit, cadre de montage et raccordement au conduit à valider. |

**Visa des prototypes :** aucun n’est accepté pour intégration finale. La pompe, le noyau, la table, l’arche et le groupe motopompe offrent des directions à préserver ; les assets process, électriques et architecturaux restent des concepts visuels.

## Dernières révisions d’assets existants

| Asset | Révision source la plus récente | Résultat de la revue |
|---|---|---|
| MEC-ROTOR-001 | R8 sur GitHub ; R8E dans l’espace de travail | R8 GitHub reste à 1 781 088 triangles et conserve des bandes RGB. R8E mesure 3,28 × 3,28 × 1,074 m ; 138 120 triangles d’asset évalués, scan exhaustif sans triangle dégénéré et 32 786/32 786 opérations documentées. R8E est mieux maîtrisé visuellement, mais reste un concept sans charge, tolérances ni cinématique certifiées. R8E n’est pas encore présent dans les artefacts GitHub de la branche. |
| ARC-COLUMN-001 | R10 | Couronne plus détaillée ; le style reste colonne classique générique. Le rapport annonce 746 556 triangles contre 281 564 évalués par Blender. |
| FUR-BENCH-001 | R9 | Silhouette ovale et supports continus plus convaincants ; dimensions 2,4 × 0,76 × 0,475 m cohérentes. Charge et stabilité non testées. |
| CTL-BUTTON-001 | R8 | Le jeu bouton/plaque est maintenant positif : 1,0 mm sur 49 échantillons ; course indiquée de 3,5 mm. Aspect lisible, retour ressort et durabilité non simulés. |
| CTL-GAUGE-001 | R8 | Affichage cyan toujours flottant au-dessus du boîtier ; intégration du transmetteur à reprendre. |
| PC-01 | R8 | Couronne usinée mieux dessinée ; les rayons rouges dominent encore. Les 100 contrôles du rapport portent sur bornes, triangles et valeurs finies, pas sur l’optique ou le stockage réel. |
| CSE-LUMINA-C01 / P01 | R4 / R5 | Cristaux et colonne photonique restent suspendus au-dessus de socles faibles ; dimensions provisoires, collisions et animation non validées. |
| CSE Materials | R6 | Huit matériaux procéduraux distincts avec plages de rugosité et bump ; bon socle de bibliothèque, sans maps bitmap intégrées ni validation multi-éclairages sur les pièces. |
| PIPE-ELBOW-001 | R6 non retrouvé en source Blender | Les vues donnent une direction visuelle ; aucune source dédiée n’a été trouvée dans la branche ou les artefacts examinés. L’archive `HYDRA-UHD-pipe-kit` contient un tube droit de 2 m, pas le coude annoncé. |
| pipe-kit-UHD | Archive Actions du 3 décembre | Blender l’ouvre : 142 meshes, 419 248 triangles évalués, encombrement 0,5 × 0,5 × 2 m. La forme reste un tube droit à bride avec deux bandes ; le nom « kit » n’est pas soutenu par le contenu. |

## Suivi

Les 30 prototypes doivent passer en révision R2 avec dimensions corrigées, silhouette CSE plus distincte et interfaces explicitement modélisées. Priorités dimensionnelles immédiates : escalier, plante, vanne, console, boîte de jonction, mosaïque, chaise, isolateur et arche. Le comptage du console et de l’armoire électrique doit être rendu reproductible dans le rapport. La nomenclature R1/R3/R4 doit être harmonisée avant la prochaine fabrication.

Cette revue ne valide ni une fabrication matérielle ni le fonctionnement hydraulique, électrique ou optique. WARP et LT2 n’ont pas été modifiés ; aucune scène générale n’a été assemblée.
