# HYDRA — séquence d’upgrade esthétique R2 (45 références)

**Date :** 4 décembre 2026  
**Branche :** `feature/hydra-01-master`  
**Portée :** les 30 assets principaux de l’Atlas et les 15 références séparées du catalogue. Ce catalogue est évolutif et ne constitue pas la nomenclature complète de la scène.

## Vague A — Atlas (30)

Tous les assets principaux reçoivent une seconde révision et une passe de détails sobre : plaques d’identification intégrées, repères d’état cohérents par famille et détails de finition attachés. AET-CONV reçoit une lecture conceptuelle claire de l’entrée électrique et de la sortie lumineuse ; AET-CORE reçoit une identité optique mieux cadrée. Les ajouts restent à l’intérieur de l’enveloppe nominale.

Les quatre écarts dimensionnels identifiés en R1 restent des points de conception : ARC-STAIR-001, CLG-VALVE-001, FUR-CHAIR-001 et PWR-ISO-001. La passe ne doit pas les masquer par une mise à l’échelle arbitraire.

## Vague B — références séparées (15)

La première revue des rendus de CLG-001, PIPE-ELBOW-001, ARC-COLUMN-001, FUR-BENCH-001, CTL-BUTTON-001, CTL-GAUGE-001, MEC-ROTOR-001, PC-01…PC-06 et des deux LUMINA est en cours. Après clôture du rendu de base, ces 15 sources seront reprises par familles : raccords et équipements d’atelier, capsules photoniques, puis convertisseurs lumineux LUMINA.

## Contrôle

1. Générer les révisions de chaque vague depuis les sources suivies.
2. Rouvrir les fichiers Blender enregistrés, recompter les triangles et mesurer les enveloppes.
3. Inspecter hero/front/top pour cadrage, chevauchements, lisibilité, cohérence des matériaux et lecture de la fonction.
4. Inscrire les notes après inspection réelle; maintenir les éléments sous 9/10 en reprise.
5. Conserver `acceptedForAssembly=false` partout jusqu’à validation explicite.

Les AET, PHOTON-CAP et LUMINA représentent des concepts fictifs. Aucun fonctionnement ni rendement électrique/lumineux n’est démontré.


### Correctifs issus du contrôle visuel R2

Le premier smoke a révélé que plusieurs repères de face étaient cachés derrière les lisses déjà présentes. La passe R2 a donc été reprise avant la vague complète : les ajouts se calent maintenant sur la surface réelle du maillage; la façade ARC-WALL reçoit quatre cassettes émaillées contrastées avec halos bronze et détails ion-glass; le convertisseur porte des mentions plus lisibles « ELECTRIC IN » et « LIGHT OUT ». Le parseur accepte les enveloppes en objet, liste ou chaîne. Les aperçus locaux de ces deux assets conservent leur enveloppe nominale après audit. Une nouvelle exécution de smoke en rendu final précède la vague Atlas.
