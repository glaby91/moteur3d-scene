# État des branches — scène CSE WARP

Audit mis à jour le 4 décembre 2026.

## Repère immédiat

**Branche de travail et de publication :** `main`  
**Dernière révision publiée et marquée latest :** V17.646 (`scene-reflect-V17.646`).  
**Branche candidate :** `feature/v17.647-master-mockingjay-detail-001`.

V17.647 repart du maître UHD détaillé, retire la plaque, ajoute deux suspentes et 53 points lumineux, et ouvre la travée centrale en vitrages clairs intégrés à la trame acier. La publication sur `main` régénère le BVH et les sidecars optiques avant de marquer la release comme latest.

La branche `codex/v17-623-glass-mosaic` est conservée comme branche historique. La branche `main` reste la source de travail et de publication.

## Branches observées

| Branche | Rôle |
|---|---|
| `main` | Branche par défaut, source de travail et de publication de la scène |
| `feature/v17.647-master-mockingjay-detail-001` | Relief maître détaillé, suspentes, LEDs et travée vitrée |
| `feature/v17.646-mockingjay-visible-placement-001` | Correction du placement extérieur du Geai moqueur |
| `codex/v17-623-glass-mosaic` | Branche historique de travail sur la mosaïque translucide |
| `package/pripyat-central-scene-20261124` | Package historique/alternative de la scène centrale de Pripiat |
| `package/pripyat-v16-compat-20261124` | Package historique de compatibilité V16/V17 |

Ne pas reprendre les branches `package/*` pour modifier la scène civique de référence.

## Publication

La release V17.647 doit être générée depuis `main`; le workflow recalcule les sidecars BVH et Z Reflect, puis marque la release comme latest.

