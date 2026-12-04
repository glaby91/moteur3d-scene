# Stratégie de génération visuelle HYDRA — campagne R6/R5

## Principe

Chaque asset doit annoncer sa fonction par sa silhouette et ses pièces visibles. Les détails doivent être réellement attachés à l'objet : un écran appartient à son pupitre, un presse-étoupe traverse une face, une plante sort du substrat, et les éléments actifs d'un équipement restent visibles dans la vue héro.

## Ordre de conception

1. Lire la fonction, l'enveloppe et les interfaces provisoires du catalogue.
2. Construire d'abord la silhouette et le mécanisme qui expliquent l'objet.
3. Ajouter uniquement les détails qui renforcent cette lecture : fixations, joints, raccords, repères, commandes ou feuillage.
4. Choisir les matériaux par rôle fonctionnel et vérifier qu'ils gardent un contraste lisible sous l'éclairage d'atelier.
5. Respecter l'enveloppe nominale par la géométrie conçue. Ne pas étirer automatiquement un asset de plus de 1 % pour masquer une erreur de conception.

## Revue avant génération complète

Le mode `HYDRA_PREVIEW=1` produit des vues de revue à 800 × 450 et 32 échantillons, sans dépendance au débruiteur. On inspecte les vues héro, face et dessus; un détail qui disparaît ou une fonction qui reste ambiguë retourne en conception.

Après validation de l'aperçu, le workflow de campagne produit les fichiers Blender, les trois vues 1920 × 1080, la fiche d'enveloppe et le rapport de contrôle. Le contrôle réouvre le `.blend` sauvegardé, vérifie le comptage des triangles et compare l'enveloppe mesurée au catalogue.

## Décision de revue

La génération et le contrôle de géométrie ne valent pas acceptation esthétique ou fonctionnelle. Chaque nouvelle version reste `RENDERED_UNREVIEWED` jusqu'à l'examen manuel de ses rendus. La revue consigne une note, les défauts visibles et le statut d'acceptation pour l'assemblage; les interfaces et la fabrication restent hors périmètre.

## Assets repris dans cette passe

- `BIO-PLANTER-001` : substrat visible et végétation intégrée dans le bac.
- `CTL-JBOX-001` : couvercle, vis, plaque de repérage et presse-étoupes lisibles.
- `CTL-CONSOLE-001` : écran physique intégré au pupitre, commandes sur le plan de travail.
- `CLG-HX-001` : empilement de plaques et raccords ouverts mis en évidence.
- `BIO-PLANT-001` : couronne de ficus plus dense, maillage des feuilles regroupé.
- `AET-CONV-001` : convertisseur fictif organisé autour d'un cœur visible, d'anneaux de champ et de lignes de procédé.
