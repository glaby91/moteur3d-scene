# État des branches — scène CSE WARP

Audit mis à jour le 4 décembre 2026. Les branches sont conservées ; ce repère précise seulement laquelle suivre.

## Repère immédiat

**Branche de travail et de publication :** [`main`](https://github.com/glaby91/moteur3d-scene/tree/main)  
**Dernière révision publiée :** V17.644.
**Branche candidate :** `feature/v17.645-mockingjay-facade-001` (patch de façade, sidecars non recalculés).
**PR ouverte :** V17.645 — emblème bronze du Geai moqueur (patch candidat, sidecars non recalculés).

La branche `codex/v17-623-glass-mosaic` est conservée comme branche historique. `main` est la branche à utiliser pour les prochaines modifications de scène et publications.

## Branches observées

| Branche | Rôle |
|---|---|
| `main` | Branche par défaut, source de travail et de publication de la scène |
| `codex/v17-623-glass-mosaic` | Branche historique de travail sur la mosaïque translucide |
| `package/pripyat-central-scene-20261124` | Package historique/alternative de la scène centrale de Pripiat |
| `package/pripyat-v16-compat-20261124` | Package de compatibilité V16/V17 de cette scène |

Ne pas reprendre les branches `package/*` pour modifier la scène civique de référence du moteur.

## Règle de travail

Modifier les données et scripts de scène sur `main`, puis vérifier la génération et la publication. Le moteur récupère la release de scène selon son workflow ; les dépôts moteur et scène restent séparés.

La branche `feature/v17.645-mockingjay-facade-001` porte une proposition V17.645 ; `main` et la release V17.644 restent inchangés jusqu’à validation et publication. Aucune branche historique n’a été supprimée, fermée, renommée ou déplacée.
