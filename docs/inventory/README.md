# Copie historique de l’inventaire kOA (49 dépôts)

Ce dossier conserve une **copie antérieure de 49 dépôts**, utilisée comme référence historique locale. Elle **ne constitue plus l’inventaire courant** : le référentiel de coordination C0 recense 55 dépôts dans `docs/inventory/repositories.json` au 23 novembre 2026. Ne pas utiliser cette copie pour inférer un droit de publication ou pour synchroniser aveuglément les dépôts.

- [`repositories.json`](repositories.json) — **copie machine historique**, 49 dépôts retenus lors de cette capture.
- [`repositories.md`](repositories.md) — vue humaine générée du même périmètre.
- `GITHUB_DESCRIPTIONS.md` — fichier **non présent dans ce snapshot** ; ne pas utiliser comme preuve courante.
- `apps-skope-ekole.json` — fichier **non présent dans ce snapshot** ; métadonnées historiques non vérifiées.

## Référence d’actualité

L’inventaire à consulter en premier est celui du dépôt **kOA Digital Ecosystem (C0)** : `C:\mycode\kOA_Digital_Ecosystem\kOA_Digital_Ecosystem\docs\inventory\repositories.json` ou son [fichier sur GitHub](https://github.com/Rejean-McCormick/kOA-Digital-Ecosystem/blob/main/docs/inventory/repositories.json). Les fichiers de ce dossier sont conservés à l’identique pour la traçabilité, non promus automatiquement à 55.

## Règle de périmètre historique

Une entrée est conservée si elle appartient au portefeuille kOA déclaré, dispose d'une identité GitHub et d'un chemin local déclaré, et n'est pas explicitement exclue ou retirée. Les projets hors périmètre, les espaces de textes et d'expérimentation, les clones Wiki/tiers, les chemins introuvables et les relevés historiques ne font pas partie du registre.

Le statut de vérification repris dans chaque ligne décrit **la qualité de la dernière observation disponible** ; il ne certifie pas que le disque ou `origin` sont inchangés aujourd'hui. Une remote locale non vérifiée est signalée telle quelle, pas présentée comme vérifiée.

## Sécurité de synchronisation

L'inventaire est **descriptif, non prescriptif**. Une entrée `scope=PUBLIC` ne vaut ni autorisation GitSink ni preuve que le dépôt est prêt au push. La sélection explicite, le contrôle de la racine Git, la comparaison directe de `origin`, et les contrôles de publication s'appliquent au moment de toute opération.

Pour l’état des intégrations, consulter les documents C0 tenus séparément : [statut de maturité](https://github.com/Rejean-McCormick/kOA-Digital-Ecosystem/blob/main/docs/status/current.md) et [architecture et frontières d’autorité](https://github.com/Rejean-McCormick/kOA-Digital-Ecosystem/blob/main/docs/target/architecture.md). Les anciens liens relatifs sortaient de cette copie documentaire et sont indisponibles dans le snapshot Publisher.
