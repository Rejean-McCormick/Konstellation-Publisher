<!-- koa-c1-docs-20261207:begin -->
> **Actualisation opérationnelle — 7 décembre 2026 :** Prévol reproductible de code seul, manifeste vérifié, rollback simulé ; aucune voie de déploiement direct.  
> **Point d’entrée actuel :** [Guide d’utilisation pour les humains et les IA](ai/USAGE_C1.md) — commandes, interfaces, choix du périmètre, preuves et limites. Lire ce guide avant de suivre une procédure ancienne. Les états datés, anciens bilans et consignes de reprise ci-dessous restent des archives lorsqu’ils décrivent une situation antérieure ; les contrats, pins, verrous et preuves propriétaires restent applicables. Cette actualisation ne confère aucune qualification indépendante ni autorisation de publication.
<!-- koa-c1-docs-20261207:end -->

# C1 — Prévol local Publisher

Périmètre : code uniquement, candidat local non autorisé, aucun déploiement.

Le module server/integrations/c1-private-external.mjs est admis uniquement pour son chemin exact et son SHA-256 audité dans le snapshot Konstellation du 5 décembre (97b8ca460c4fdc6c1213ebddb40f25e8b92d2b0c1f8d6b42a24fc8f5aa4a6b1e). Il contient le lecteur des observations, pas les observations. Tout écart reste bloqué. Les autres chemins sensibles restent interdits ; les extensions de code sont restreintes, les JSON arbitraires hors contrats sont refusés. Cela ne constitue pas un scanner exhaustif de secrets ni une qualification de sécurité publique.

Le prévol compare les dépendances racine du lockfile, prépare le paquet v2.1 existant à contenu vide, vérifie le manifeste et les archives avec deploy_remote.verify_bundle, reconstruit le tar de code et compare son empreinte, simule un rollback après bascule. Le ZIP reste dans un dossier de diagnostic local hors dépôts. Le statut LOCAL_CANDIDATE_VERIFIED ne vaut ni qualification C3 ni autorisation C4. Si le lockfile réel manque, aucune archive n'est livrée. Ne pas créer un lockfile fictif.

Le chemin SCP de déploiement obsolète dans l'interface est retiré ; les commandes historiques de vérification distante restent disponibles mais ne sont jamais lancées par ce prévol. Le simulateur n'est pas un test VPS. VERSION et SOURCE-SHA256.txt restent historiques et inchangés. Aucun Git, npm install, SSH, Docker, Traefik ou publication n'est lancé.

Validation locale Linux : 30 tests et self-test réussis ; 122 fichiers du snapshot Konstellation recomposé satisfont la sélection code. Snapshot sans lockfile : refus conforme et rollback simulé réussi. Le paquetage du checkout Windows réel reste à vérifier.

## Logo statique audité (C1)

Seul `public/brand-logo.svg` est admis hors extensions de code, à empreinte SHA-256 exacte `6b02eaf8ab47803f58e8fd56c942c9438639c7a303fdb6a5ba4c5a3f9e137b28`. La vérification est répétée sur les octets effectivement archivés. Aucun autre SVG ni contenu privé n’est admis par cette exception. Un changement du logo exige un nouvel audit. La qualification et la publication restent bloquées.
