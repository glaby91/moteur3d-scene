# CSE ASSETS UHD — méthode de fabrication
Projet CSE HYDRA-00-ALPHA. Master artistique indépendant de CSE WARP. Aucun plafond bloquant; seuil indicatif 100 millions de triangles évalués, instances incluses. Pas de décimation avant conversion par backend.
## Processus par référence
1. Collecter plans cotés, photos, modèles CAO et textures; consigner URL, licence, auteur, version, unités et dimensions. Ne pas redistribuer sans droits; distinguer référence et import réel.
2. Concevoir la pièce en UHD dans Blender, en mètres, avec origine, axes, surfaces, chanfreins, UV et matériaux PBR. Référence indépendante et réutilisable.
3. Décomposer toute machine en pièces: enveloppe, visserie, boutons, joints, supports, capteurs, affichages, connecteurs, composants internes visibles. Aucun objet monolithique si des pièces indépendantes sont nécessaires.
4. Définir les ports: position locale, normale sortante, type, diamètre nominal, interface, dégagement. Assemblage par transformation des ports et non par approximation visuelle.
5. Contrôler et corriger la pièce, puis simuler son assemblage et son contexte. Captures Blender réelles uniquement pour validation; concepts IA séparés.
6. Versionner le .blend, paramètres, provenance, rapport, rendus et exports. Conserver les sources modifiables. Publier les gros fichiers via artifacts ou stockage adapté, ne pas gonfler inutilement Git.
## Programme de 1000 contrôles/itérations par référence
| Domaine | Budget |
|---|---:|
| Forme et proportions | 200 |
| Géométrie, finitions, normales, UV | 200 |
| Emboîtements, ports, collisions, dégagements | 200 |
| Matériaux, textures et éclairages | 150 |
| Détails fonctionnels et ergonomie | 150 |
| Vues, composition et inspection visuelle | 100 |
Chaque passe identifie le test, les paramètres, le résultat, le défaut et la correction éventuelle. Distinguer échantillons, tests, variantes et véritables itérations de correction. Ne jamais annoncer 1000 passes réalisées si seuls 1000 points ont été échantillonnés. Pas d'acceptation artistique automatique.
## Ordre de fabrication
- Tuyauterie : tube droit, coude, té, réducteur, soudure, bride percée, joint, goujon, écrou, rondelle, vanne, capteur, support.
- Machines : pompe, moteur, convertisseur, collecteur, instrumentation; sous-ensembles avec interfaces.
- Architecture : pilier, chapiteau, arc, panneaux céramique, mosaïque, corniche, menuiserie, vitrage, garde-corps, escalier, luminaire.
- Mobilier : console soviétique, siège, banquette, table, rangement; boutons, jauges, écrans et fixations séparés.
- Vie : plantes, jardinières, objets du quotidien, détails de service.
- Assemblage : baie, salle, réseau, galerie, niveau, complexe; revue visuelle avant export WARP.
## État factuel
- master-budget.json : plafond supprimé, seuil 100M indicatif.
- assembly-spec.json : contrat des pièces et ports, spécification à implémenter.
- pipe_kit.py : premier assemblage Blender, pièces séparées, brides percées, 1000 échantillons d'alignement analytique du joint uniquement. Pas encore de validation mécanique/artistique complète ni import CAO externe.
- Workflow HYDRA UHD component workshop : premier lancement [47139619493](https://github.com/glaby91/moteur3d-scene/actions/runs/47139619493).
- Three.js preview : chaîne GLB et six captures validée techniquement, qualité artistique non acceptée.
## Règles de publication
Branche feature/hydra-01-master uniquement. Aucun changement de main ni compilation WARP. Le master reste UHD. Les budgets et LOD propres aux backends seront appliqués lors de la conversion. Inscription exacte CSE HYDRA-00-ALPHA; logo réservé, pas de logo inventé.


## Boucle de perfectionnement autonome — règle approuvée
Avant présentation d'une référence à l'utilisateur :
- Concevoir à partir des références artistiques et techniques, puis fabriquer les composants séparément en UHD.
- Produire de vrais rendus de la géométrie (ensemble, orthographies, détails et éclaté), inspecter les images effectivement récupérées, comparer aux références et relever les défauts.
- Corriger tout défaut détecté de forme, proportion, réalisme, texture, matériau, éclairage, raccordement, détail fonctionnel, ergonomie ou cadrage, puis recalculer et inspecter les nouveaux rendus. Les contrôles automatisés ne remplacent pas cette revue visuelle.
- Consigner les défauts, corrections, résultats et limites par révision. Ne pas confondre les 1000 contrôles/échantillons avec 1000 itérations artistiques.
- N'attribuer le statut PRET_POUR_REVUE qu'après inspection réelle et absence de défaut majeur identifié; si la revue reste impossible, noter NON_VERIFIE. Ne pas promettre une perfection absolue.
- Présenter à l'utilisateur uniquement les candidats suffisamment aboutis, avec rendus réels, fiches cotées, matériaux CSE et textures, justification, nombre de triangles et fichier source.
- L'utilisateur décide de l'acceptation artistique finale. Aucun assemblage général sans cette validation. Le master reste UHD sans plafond bloquant; aucune modification de WARP.


## Standard de définition industrielle

Le niveau cible est un dossier de définition permettant à un fabricant de comprendre et reproduire les pièces conventionnelles après validation technique. Voir [industrial-definition-standard.json](industrial-definition-standard.json). Les matériaux fictifs et la conversion Aeternium restent explicitement fictifs. Aucun prototype Blender ne vaut certification de fabrication. Plans cotés, nomenclatures, interfaces, coupes, tolérances, rendus réels et contrôles doivent être cohérents. Le STEP exige une véritable géométrie CAO, pas un simple renommage de maillage.
