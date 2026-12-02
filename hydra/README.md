# HYDRA-01 Master — préparation LT2
Master détaillé, aucune décimation globale, aucune limite arbitraire de triangles. Conserver les sources par objet; découper les meshes selon les limites du format (à confirmer sur le moteur). Ne pas modifier main, le moteur ou la publication automatique.
## Architecture
Quatre niveaux souterrains, enveloppe cible 80 × 45 × 22 m, halle centrale 42 × 30 m et hauteur libre 18 m, cuve diamètre 12 m et hauteur 14 m; raccord ascenseur X=-40 Z=-34 à confirmer sur archive réelle. Cuve vitrée segmentée, salle de contrôle moderniste, filtration, pompes, tuyauteries, passerelles, escaliers, mosaïque et éclairage bleu/ambre. Ne pas percer la dalle existante avant contrôle des volumes et collisions.
## Pipeline
Sources procédurales et assets indépendants, IDs stables, UV et normales explicites, matériau par groupe, repères métriques Y vertical, variantes générées sans modifier master. Priorité LT2: conserver les surfaces contribuant aux rebonds même hors écran; densifier près des gradients lumineux; ne pas simplifier sur seule distance caméra.
## Validation 32768
8 familles × 4096 cas déterministes: indices/topologie, normales, UV, transformations, raccords, optique/matériaux, échantillonnage lumineux, budgets/LOD. Distinguer assertions géométriques, simulations analytiques et tests natifs. Aucune affirmation de rendu LT2 avant test moteur; aucune compilation automatique. Les essais synthétiques ne valident pas la scène complète.
## Blocages
Archive existante non extraite, intégration et dimensions non validées. Master complet et comparaison native à produire. Aucun changement de scène publiée.

## Monumentalité architecturale
Échelle humaine conservée; perspectives axiales, piliers béton 2 × 2 m, passerelles principales 3,5 m, balcons superposés, grande nef hydraulique, escaliers cérémoniels, salle de contrôle panoramique, galeries latérales et équipements industriels massifs. Les dimensions restent des cibles non validées contre la scène existante. Préserver la continuité lumineuse LT2, maillage adaptatif sans plafond global, assets séparés. Aucun changement de publication ni compilation.
