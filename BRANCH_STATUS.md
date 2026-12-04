# État des branches — scène CSE WARP

Audit mis à jour le 4 décembre 2026.

## Repère immédiat

**Branche de travail et de publication :** `main`  
**Dernière révision publiée et marquée latest :** V17.645 (`scene-reflect-V17.645`).  
**Branche candidate :** `feature/v17.646-mockingjay-visible-placement-001`.

La release V17.645 contenait les fichiers du Geai moqueur, mais le rendu de l’application a révélé que la plaque était derrière le mur-rideau. V17.646 corrige son placement devant la façade; la publication sur `main` régénère les sidecars natifs et met la nouvelle release à latest.

La branche `codex/v17-623-glass-mosaic` est conservée comme branche historique. La branche `main` reste la source de travail et de publication.

## Branches observées

| Branche | Rôle |
|---|---|
| `main` | Branche par défaut, source de travail et de publication de la scène |
| `feature/v17.646-mockingjay-visible-placement-001` | Correction du placement extérieur du Geai moqueur |
| `codex/v17-623-glass-mosaic` | Branche historique de travail sur la mosaïque translucide |
| `package/pripyat-central-scene-20261124` | Package historique/alternative de la scène centrale de Pripiat |
| `package/pripyat-v16-compat-20261124` | Package historique de compatibilité V16/V17 |

Ne pas reprendre les branches `package/*` pour modifier la scène civique de référence.

## Publication

La release V17.646 doit être générée depuis `main`; le workflow recalcule les sidecars BVH et Z Reflect, puis marque la release comme latest.
