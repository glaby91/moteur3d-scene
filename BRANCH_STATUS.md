# État des branches — scène CSE WARP

Audit mis à jour le 12 décembre 2026.

## Repère immédiat

**Branche de travail et de publication :** `main`  
**Révision principale retenue :** V17.650 (`scene-z-orb-V17.650`), promotion par le workflow après contrôle SHA256.  
**Dernière release native validée :** V17.650, issue du run 49008469439 ; V17.649 conservée comme retour arrière.

V17.647 repart du maître UHD détaillé, retire la plaque, ajoute deux suspentes et 53 points lumineux, et ouvre la travée centrale en vitrages clairs intégrés à la trame acier.

V17.648 conserve ce master et ces suspentes ; elle remplace les 53 lentilles discrètes par une constellation de 160 points lumineux, dont 15 accents plus éclatants sur les sillons des plumes. La publication sur `main` a régénéré le BVH et les sidecars optiques avant de marquer la release comme latest.

V17.649 ajoute trois miroirs plans hexagonaux de 4 m sur la paroi ouest du hall, orientés vers le bassin. Les trois faces sont des candidats réfléchissants séparés du cadre et des suspentes. Ils restent à environ 10,4 m du plan de la fresque. La prise en charge des récepteurs courbes ou de l’eau ondulée n’est pas incluse.

La branche `codex/v17-623-glass-mosaic` est conservée comme branche historique. La branche `main` reste la source de travail et de publication.

## Branches observées

| Branche | Rôle |
|---|---|
| `main` | Branche par défaut, source de travail et de publication de la scène |
| `feature/v17.648-mockingjay-sparkle-001` | Branche fusionnée : constellation lumineuse étincelante du Geai moqueur |
| `feature/v17.647-master-mockingjay-detail-001` | Relief maître détaillé, suspentes, LEDs et travée vitrée |
| `feature/v17.646-mockingjay-visible-placement-001` | Correction du placement extérieur du Geai moqueur |
| `codex/v17-623-glass-mosaic` | Branche historique de travail sur la mosaïque translucide |
| `package/pripyat-central-scene-20261124` | Package historique/alternative de la scène centrale de Pripiat |
| `package/pripyat-v16-compat-20261124` | Package historique de compatibilité V16/V17 |

Ne pas reprendre les branches `package/*` pour modifier la scène civique de référence.

## Publication

La publication V17.649 depuis `main` a recompilé la scène, régénéré le BVH et l’index Z Reflect, puis créé la release. Le contrôle final confirme les trois faces dans le cache runtime et la parité de l’index sur 29 vues simulées ; le maximum observé est de trois candidats non plafonnés.


## Z-ORB V17.650

620 faces miroir, 310 panneaux, 12 lumières, 8 caméras. Tests natifs 2/2 réussis. La promotion réutilise exactement les octets déjà publiés. Reflets incomplets et mémoire à diagnostiquer ; aucune fusion du moteur 009.
