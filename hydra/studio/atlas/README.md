# ATLAS CSE HYDRA-00-ALPHA
Référentiel évolutif des assets indépendants UHD. Le catalogue initial contient 15 références existantes et 30 nouvelles références proposées. Ce n'est pas une nomenclature exhaustive de la scène.
## Dossier individuel
- Identifiant, système, révision, fonction, justification, alternatives.
- Dimensions nominales XYZ (mm), dimensions évaluées Blender (m et mm), origine locale Z-up, conversion WARP séparée.
- Matériaux CSE, définition PBR, provenance et licence des ressources.
- Pièces indépendantes, nomenclature, interfaces orientées, dégagements de maintenance.
- Plans cotés, sections, éclatés, séquences d'assemblage à compléter et contrôler.
- Fichier Blender natif, rendus réels, rapport mesuré, historique des défauts et corrections.
## Campagne de reprise HYDRA (4 décembre 2026)
Le lot 01 contient douze prototypes R5 et le lot 02 dix-huit prototypes R4. Chaque tâche produit trois rendus Blender 1920×1080, un fichier `.blend`, une enveloppe mesurée et une nomenclature évaluée. Le contrôle final rouvre chaque fichier `.blend` et recompte sa géométrie; un écart de comptage arrête la tâche. Les corrections dimensionnelles automatiques restent limitées à 1 % par axe. Au-delà, le modèle conserve sa géométrie et le rapport marque l'enveloppe comme nécessitant une revue de conception. Cette campagne ne constitue pas une acceptation artistique.

La revue des rendus de ces 30 assets et des deux assets autonomes est consignée dans [REVUE_VISUELLE_R4_R5_20261204.md](REVUE_VISUELLE_R4_R5_20261204.md).

Les dessins SVG restent des rectangles d'enveloppe, pas des plans industriels. Les raccords illustratifs ne garantissent pas la continuité d'un réseau. Le réservoir, la pompe, la vanne et l'échangeur ne disposent pas de validation hydraulique; les armoires ne disposent pas de schémas électriques validés. Les textures sont procédurales et partagent la bibliothèque CSE R6. Les matériaux fictifs restent fictifs.
## Validation
Statuts distincts: PLANNED, CODED, RENDERED_UNREVIEWED, REVIEWED, USER_ACCEPTED. Un succès GitHub ne signifie pas une acceptation. Objectif dimensionnel 0,5 mm pour interfaces nominales définies; toute différence est à signaler. Aucun assemblage général ou décimation avant validation. Aucun changement de WARP. STEP uniquement à partir de véritables solides CAO.
## Prochains lots
Raccords et supports, circulation verticale, réseaux auxiliaires, instrumentation, sécurité, végétation, mosaïques, mobilier et représentations abstraites du système énergétique fictif.

## Nouvelle séquence esthétique — 30 assets (4 décembre 2026)
La campagne `HYDRA-AESTHETIC-2026-12-04-30` reprend les 30 enregistrements des lots batch01 et batch02. Elle ajoute une passe dédiée par asset, puis produit trois vues 1920×1080 et un fichier Blender contrôlé par réouverture. Les révisions demandées sont dans `catalog.json::requestedRevision`; l'avancement et les défauts visuels restent à consigner après examen réel des rendus. La séquence n'inclut pas les 15 références déjà suivies séparément et ne vaut aucune acceptation pour assemblage.

## Balayage esthétique complémentaire — 15 références (4 décembre 2026)
La campagne `HYDRA-AESTHETIC-2026-12-04-15` produit et contrôle aussi les 15 références de `catalog.json::existing`. Elle utilise les générateurs spécialisés actuellement suivis pour le kit de tuyauterie, les assets d'atelier, les modules PHOTON-CAP et LUMINA. Le rotor utilise exclusivement son fichier R8E suivi et ne redescend pas vers la génération R8 de l'atelier. Ces rendus restent à examiner avant toute nouvelle décision artistique. Avec les deux lots de 30, le balayage couvre les 45 références cataloguées, sans prétendre couvrir toute la nomenclature de la scène.
