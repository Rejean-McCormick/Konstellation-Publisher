# Lot 6 — revue de `SOURCE-SHA256.txt` (24 novembre 2026)

## Constat reproductible sur le SmartDump

La liste racine `SOURCE-SHA256.txt` contient **20 entrées**, dont **16 exactes** et **4 divergentes** par rapport aux octets du snapshot reçu :

| Fichier | SHA-256 enregistré | SHA-256 constaté dans le snapshot |
|---|---|---|
| `.gitignore` | `973ae997c31bed40165cb3337175c3ba87a8a5ee7d82dc93581700529a3d3ec3` | `fdbe235a3236801ccf2f6935e7c228cc31a6808e14481bd6c1a7651ba5c46f38` |
| `README.md` | `8053ddfb1aa618c7bd04aada0b36f203870cfc4876c002845885534d47fee2f8` | `58fbea078b750141cf957923c584c1b71563c3159542dea6e9bfe964ea5557e4` |
| `publisher_safety.py` | `bb1e6f7e8110a0d03568a115360b45dc3ce99acc449a46e0c259386d954f0fd5` | `0ffd380e57a2b2f28fa990660f32f82ff451241548af87eb1da58d8ae57c8114` |
| `tests/test_safety.py` | `5fe1e26aed486288c0ebdec9836400a76fc6fba89f3ffdc0a2f02fb65db56f9a` | `69f6bab00fec2793469b7272cce14057f2ffab1f828cf5e62d314110141ad2fe` |

Ce résultat ne démontre **pas** si la liste est un inventaire historique scellé, une liste opérationnelle exigée par un release process ou un inventaire qui aurait dû être rafraîchi. Aucun recalcul ni réécriture n'est donc appliqué sans décision du propriétaire.

## Suites à décider

1. Vérifier l'intention et la provenance du fichier d'origine ; archiver un état historique plutôt que le modifier s'il est scellé.
2. S'il s'agit du manifeste courant, reconstruire l'inventaire depuis les fichiers autorisés et qualifier la procédure sous contrôle propriétaire.
3. Ne pas confondre cette liste avec la vérification d'archive transactionnelle `publisher_bundle.py` / `deploy_remote.py` : les verrous C1/C2/C3, l'autorisation de publication et le refus de déploiement distant restent actifs.

Les **23 tests Python Publisher** réussissaient sur la copie auditée ; cela ne valide ni la liste d'empreintes ni un déploiement réel. **Aucune publication n'est autorisée par cette note.**
