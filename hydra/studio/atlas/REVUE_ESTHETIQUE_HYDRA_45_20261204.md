# Revue esthétique HYDRA — Atlas et références existantes

**Date :** 4 décembre 2026  
**Branche :** `feature/hydra-01-master`  
**Portée du catalogue :** 30 assets principaux et 15 références séparées, soit 45 références examinées au total. Le catalogue reste un inventaire évolutif et ne constitue pas la nomenclature complète de la scène HYDRA.

## État de la séquence

- Lot principal : **30/30** scènes R5–R7 générées, artefacts Blender et trois vues déposés, tous les jobs GitHub Actions réussis.
- Revue visuelle du lot principal : terminée sur les rendus générés. Les notes ci-dessous sont une appréciation visuelle de campagne, pas une acceptation.
- Balayage complémentaire : 12/15 références disposent désormais d’un rendu examiné; dix jobs de source ont réussi, dont un couvrant deux instruments, et le rotor R8E a réussi sur une relance dédiée après neutralisation du débruiteur OpenImageDenoise absent du runner.
- Il reste **3/15** références complémentaires à rendre et examiner : PC-06 et les deux sources LUMINA.
- Seuil visuel cible du catalogue : 9/10. À ce stade, **0/30** asset principal atteint ce seuil. Aucune pièce n’est approuvée pour assemblage.

### Exécutions GitHub Actions

- Lot esthétique principal 01, 12/12 : https://github.com/glaby91/moteur3d-scene/actions/runs/47411018631
- Lot esthétique principal 02, 18/18 : https://github.com/glaby91/moteur3d-scene/actions/runs/47411018614
- Balayage complémentaire des sources existantes : https://github.com/glaby91/moteur3d-scene/actions/runs/47413984103
- Relance rendu rotor MEC-ROTOR-001 R8E : https://github.com/glaby91/moteur3d-scene/actions/runs/47414421621

## Résultats visuels — 30 assets principaux

Scores subjectifs sur 10, attribués à partir des vues de campagne. Tous restent en reprise parce qu’ils sont sous le seuil 9/10.

| Asset | Révision | Score | Observation |
|---|---:|---:|---|
| ARC-WALL-001 | R6 | 5/10 | Les joints et attaches structurent mieux le panneau, mais la façade reste très plane et répétitive. |
| ARC-FLOOR-001 | R6 | 5/10 | Le cadre et la trame donnent une lecture modulaire ; l’échantillon isolé reste trop dépouillé pour une finition 9/10. |
| ARC-DOOR-001 | R6 | 6/10 | Seuil, montant central et lecteur clarifient l’usage ; ferrures et profondeur des ouvrants restent discrètes. |
| ARC-STAIR-001 | R5 | 7/10 | La volée, les marches et les garde-corps sont lisibles ; l’enveloppe dépasse encore le nominal. |
| ARC-ARCH-001 | R5 | 6/10 | Le claveautage rend l’arche plus crédible, mais la pièce reste un élément isolé sans raccords architecturaux. |
| CLG-PUMP-001 | R6 | 8/10 | Pompe, moteur, accouplement et points de fixation se distinguent bien ; l’ensemble manque encore de détails de service. |
| CLG-VALVE-001 | R6 | 8/10 | Volant, brides et boulonnerie donnent une silhouette industrielle convaincante ; hauteur hors cote à corriger. |
| CLG-TANK-001 | R6 | 7/10 | La cuve inox et son voyant de niveau se lisent bien ; piquages, instrumentation et soudures restent limités. |
| CLG-HX-001 | R7 | 7/10 | Les plaques, le châssis et les quatre piquages rendent l’échangeur identifiable ; les raccordements et repères restent génériques. |
| CLG-TEE-001 | R5 | 6/10 | Le té est propre et lisible, avec des bandes de finition ; les extrémités manquent de vraies brides ou détails d’assemblage. |
| CLG-RED-001 | R5 | 5/10 | Le réducteur est propre mais presque entièrement lisse ; les portées et transitions ne sont pas assez mises en valeur. |
| CLG-SUPPORT-001 | R5 | 6/10 | Le berceau et le socle sont identifiables ; il manque le détail de serrage et l’intégration au réseau. |
| PWR-CAB-001 | R6 | 7/10 | Les deux baies, portes et grilles sont différenciées ; la façade pourrait mieux montrer charnières et interfaces. |
| PWR-TRAY-001 | R5 | 6/10 | Les rails et séparateurs améliorent la lecture du cheminement, mais l’objet reste trop fin et peu détaillé. |
| PWR-ISO-001 | R5 | 7/10 | La commande et l’étiquette sont lisibles ; le boîtier reste sommaire et dépasse l’enveloppe sur la profondeur. |
| CTL-CONSOLE-001 | R7 | 8/10 | Écran, commandes et matériaux créent une bonne hiérarchie visuelle ; les interfaces et le pied peuvent encore gagner en détail. |
| CTL-JBOX-001 | R6 | 7/10 | Plaque, vis et trois presse-étoupes clarifient la fonction ; les indicateurs ajoutés sont peu perceptibles en vue d’ensemble. |
| BIO-PLANTER-001 | R7 | 8/10 | Végétation, drains, galets et rebord composent une jardinière cohérente ; densité et variation botanique encore perfectibles. |
| BIO-FILTER-001 | R5 | 6/10 | Les étages filtrants se distinguent mieux ; le sens du flux et la maintenance ne sont pas encore évidents. |
| FUR-TABLE-001 | R6 | 8/10 | Silhouette sculpturale et écran intégré donnent une identité claire ; détails de commandes et assemblages encore rares. |
| FUR-CHAIR-001 | R5 | 7/10 | Assise, accoudoirs et piètement sont propres ; les coutures restent fines et l’enveloppe est trop étroite. |
| VENT-GRILLE-001 | R6 | 8/10 | Les ailettes, fixations et commande rendent la grille immédiatement lisible ; profondeur et mécanisme restent schématiques. |
| VENT-DUCT-001 | R5 | 5/10 | Nervures et joints allègent la gaine, mais le grand volume rectangulaire reste monotone. |
| SEC-SAS-001 | R5 | 7/10 | Le sas vitré et ses montants sont cohérents ; les interfaces de porte et les équipements de sécurité manquent. |
| DEC-MOSAIC-001 | R5 | 7/10 | La frise turquoise et bronze crée un motif lisible dans la mosaïque ; le panneau manque de contexte de pose. |
| AET-CORE-001 | R5 | 8/10 | Le cœur lumineux, les colliers et la cage forment un point focal fort ; concept fictif sans interfaces d’entrée ou de sortie. |
| AET-CONV-001 | R6 | 8/10 | Cœur central cyan, boucles et montants bronze donnent une identité de convertisseur ; ajout nécessaire de repères d’entrée/sortie et de commande. |
| BIO-PLANT-001 | R6 | 6/10 | La ramure est plus fournie, mais le tronc paraît encore peu ancré dans une base de plantation. |
| ARC-LIFT-001 | R5 | 7/10 | La cabine vitrée et la structure métallique se lisent bien ; rails, porte et commandes restent sommaires. |
| ARC-RAIL-001 | R5 | 6/10 | Le garde-corps vitré est propre ; les attaches sont peu visibles et la composition manque de support architectural. |

## Références existantes déjà rendues

Ces rendus utilisent les générateurs ou sources déjà suivis dans le dépôt. Cette séquence les vérifie et les intègre à la revue; elle n’implique pas que leurs géométries aient toutes été modifiées dans le lot complémentaire.

| Asset | Score | Observation |
|---|---:|---|
| CLG-001 | 6/10 | Connecteur de tuyauterie propre avec bague de bride ; les détails de fixation et la lecture du rôle restent sommaires. |
| PIPE-ELBOW-001 | 8/10 | Coude à rayon continu et surfaces propres ; les terminaisons et le cadrage de détail restent à enrichir. |
| ARC-COLUMN-001 | 8/10 | Base, fût cannelé et chapiteau bien hiérarchisés ; ornementation un peu chargée pour une pièce technique. |
| FUR-BENCH-001 | 5/10 | Silhouette fluide mais trop peu détaillée ; appuis et intégration au mobilier HYDRA manquent. |
| CTL-BUTTON-001 | 8/10 | Arrêt d’urgence immédiatement reconnaissable, avec socle, ressort, collerette et fixations. |
| CTL-GAUGE-001 | 7/10 | Afficheur et corps lisibles, informations graphiques soignées ; l’écran paraît trop petit et flottant. |
| MEC-ROTOR-001 | 8/10 | Silhouette annulaire forte, alternance inox/bronze et témoins cyan propres ; concept encore sans intégration complète. |
| PC-02 | 8/10 | Capsule R8 très travaillée, cage vitrée et HUD lisible; beaux accents cuivrés, mais les interfaces de refroidissement/commande restent absentes et le vitrage garde un léger bruit. |
| PC-03 | 8/10 | Variante ambre cohérente avec PC-02, HUD et cage optique lisibles; quelques scintillements/bruits dans le vitrage et connecteurs de service manquants. |
| PC-01 | 8/10 | Capsule rouge R8, HUD bien lisible, couronne et cage optique détaillées; interfaces de refroidissement/commande absentes et vitrage légèrement bruité. |
| PC-04 | 8/10 | Variante verte R8 avec cœur et HUD équilibrés, profil moyen bien proportionné; rendu vitré bruité et interfaces de service manquantes. |
| PC-05 | 8/10 | Variante bleu froide avec HUD, empilement de couronnes et cage optique cohérentes; silhouette moins haute, mais connecteurs de service et variation de formes à ajouter. |

Les 3 références restantes (PC-06 et les deux sources LUMINA) seront ajoutées ici dès la fin des rendus.

## Contrôle dimensionnel du lot principal

Les 30 fichiers Blender ont été rouverts et leurs triangles recomp­tés; les comptages correspondent aux rapports. Quatre enveloppes dépassent la cote nominale au-delà du correctif automatique limité à 1 % :

| Asset | Enveloppe mesurée (mm) | Cote nominale (mm) | Écart à reprendre |
|---|---:|---:|---|
| ARC-STAIR-001 | 1500 × 3855 × 3392,2 | 1500 × 3600 × 2400 | Y +255 mm; Z +992,2 mm |
| CLG-VALVE-001 | 650 × 500 × 805 | 650 × 500 × 850 | Z −45 mm |
| FUR-CHAIR-001 | 650 × 617,2 × 1100 | 650 × 650 × 1100 | Y −32,8 mm |
| PWR-ISO-001 | 300 × 232,5 × 400 | 300 × 180 × 400 | Y +52,5 mm |

Les autres 26 assets sont dans la tolérance d’enveloppe de 0,5 mm. Les géométries et interfaces ne sont pas certifiées par cette revue.

## Limites

- Les AET, PHOTON-CAP et LUMINA représentent des concepts fictifs de conversion/lumière; aucune performance physique ou conversion énergétique n’est démontrée.
- Les scores concernent les rendus visuels. Ils ne valident ni interfaces, ni fonctionnement, ni assemblage, ni fabrication.
- Les rendus des 30 assets principaux sont disponibles dans les artefacts des deux workflows principaux. Le balayage complémentaire reste en cours.
