<!-- koa-c1-docs-20261207:begin -->
> **Actualisation opérationnelle — 7 décembre 2026 :** Prévol reproductible de code seul, manifeste vérifié, rollback simulé ; aucune voie de déploiement direct.  
> **Point d’entrée actuel :** [Guide d’utilisation pour les humains et les IA](docs/ai/USAGE_C1.md) — commandes, interfaces, choix du périmètre, preuves et limites. Lire ce guide avant de suivre une procédure ancienne. Les états datés, anciens bilans et consignes de reprise ci-dessous restent des archives lorsqu’ils décrivent une situation antérieure ; les contrats, pins, verrous et preuves propriétaires restent applicables. Cette actualisation ne confère aucune qualification indépendante ni autorisation de publication.
<!-- koa-c1-docs-20261207:end -->

<!-- koa-multilingual-v6-20261129:begin -->
> **Référence de développement multilingue :** [Architecture multilingue du dépôt](docs/MULTILINGUE_ARCHITECTURE.md). Elle décrit le fonctionnement cible achevé et prévaut sur les anciennes orientations linguistiques. Les [adaptations et vérifications du code](docs/CODE_A_METTRE_A_JOUR_MULTILINGUE.md) sont suivies séparément. Les états de version, preuves historiques, verrous et contrats d’exécution propriétaires restent inchangés.
<!-- koa-multilingual-v6-20261129:end -->

# Konstellation Publisher 0.2.0-alpha.2 — transaction rehearsal (NO LIVE DEPLOY)

<!-- koa-knowledge-update-ku9-20261211:begin -->
> **KU9 private qualification — 2026-12-11:** Private KU9 qualification is not Publisher qualification or release authorization. [Read the dated qualification record](docs/KU9_PRIVATE_PUBLICATION_BOUNDARY_2026-12-11.md).
<!-- koa-knowledge-update-ku9-20261211:end -->


**Complete Publisher code repository, with a local transactional rollback simulator.** The original Konstellation Publisher 0.1.3 path to live Docker / shared Traefik mutation has been **removed from the remote entrypoint**. This release cannot publish remotely. A Python-only simulation does NOT prove the real VPS deployment or C1/C2/C3 authorization.

## Windows — installation and start

1. Back up your Publisher code and separately retain your existing private `konstellation_publisher.config.json`.
2. Extract the files directly into the Publisher code directory (repository root contains `Konstellation_Publisher.pyw`). Do not place files into your corpus directory.
3. Open `Start_Konstellation_Publisher.bat`.
4. Select an existing Konstellation **1.x checkout at a matching commit with `package-lock.json`**.
5. `Vérifier Konstellation` and `Préparer le paquet` work locally. `Simulation rollback (locale)` rehearses a failure after traffic cutover and checks restoration in a **temporary sandbox**.
6. **Publier** remains blocked before SSH/Docker/Traefik. A prepared ZIP does **not** grant permission to deploy it.

The previous local `Konstellation-1.0.0-rc.2-LOT1.zip` lacked `package-lock.json`. That checkout must fail closed. Do **not** copy an unrelated lockfile: use a consistent, qualified version.

## Test commands

```powershell
py -3.12 Konstellation_Publisher.pyw --self-test
py -3.12 -m unittest discover -s tests -v
py -3.12 publisher_transaction.py --simulate
py -3.12 publisher_transaction.py --simulate --fail public
```

Simulated failure points: `stage`, `candidate`, `switch_before`, `switch_after`, `public`, `restore`, and `restore_probe`. `switch_after` represents an exception after the route changed; tests additionally emulate a `KeyboardInterrupt` before the journal records completion. Any ambiguous or unverifiable rollback becomes `RECOVERY_REQUIRED` and blocks further transactions.

## Technical boundaries

- `publisher_bundle.py`: allowlisted local code packaging; returns `konstellation-publisher/v2.1` manifest. The public data archive is empty and publication authorization remains `NOT_VERIFIED`.
- `deploy_remote.py`: validates full SHA-256 of source archive, empty content archive, runtime Dockerfile and Compose template, deployer and transaction script. Rejects unsafe tar entries, duplicate paths and incompatible schema. **No live deployment methods remain.**
- `publisher_transaction.py`: implementation-independent journal/lock, readiness before cutover, durable `CUTOVER_INTENT`, post-cutover validation, rollback and recovery. Its only included backend is `SandboxBackend`, which simulates an atomic routing file in an ephemeral directory. Historic terminal journals are archived before a new transaction.
- `templates/`: public profile explicitly configured; Dockerfile uses `npm ci`; readiness requires `/api/ready`, not merely an open HTTP port.

No SSH credentials, VPS addresses, `.git/`, private reports, old packages, Wikidata dump, content collections or secrets are bundled. Existing data on D: is untouched.

## Still REQUIRED before live publication

1. Independent trustworthy C1 qualification, C2 scoped authorization/revocation and C3 immutable-publication receipts bound to the **exact same** release/data/permissions and issuer trust roots.
2. Actual Docker **candidate deployment** independent of production traffic, image digests, readiness and policy checks.
3. Traefik staging/cutover/restore behind a controlled lock without restarting the shared Konnaxion edge; rollback of previous application image, environment, content and route.
4. Tests with a staging VPS, DNS/TLS, negative failure injection including reboot/power interruption, secret management, and Windows GUI validation.

**Do not use this alpha to replace an operational production deployment tool.** Keep the old version backed up until these gates pass. See `docs/VALIDATION_0_2_ALPHA2_FR.md`.

> **Final-system Branch 03 alignment (2026-11-09):** See [the release/distribution/exploration integration note](docs/FINAL_SYSTEM_BRANCH03.md). The seven-owner pipeline is a target with independently gated qualification, permission, packaging and readers. This source snapshot does not authorize public publication or deployment.

## Konstellation / Koreograph compatibility (2026-11-27)

The reviewed Konstellation 1.0.0-rc.2 snapshot includes Koreograph 0.3.4. Its runtime code is covered by the existing source allowlist; `artifacts/`, diagnostic reports and qualification scripts outside the allowlist are not bundled. The public Compose template explicitly disables Koreograph (both existing feature-flag spellings). This is defense in depth, not permission to deploy. The matching owner lockfile remains mandatory: the snapshot omitted it; do not fabricate or copy one. SemantiK stays disabled in the example. Profile 3 fixtures in Phrase Ops do not establish an active RuntimeSet: retain existing profile 2 pins until explicit owner verification. No remote operation or live compatibility proof is implied.


## Private federation boundary — 2026-12-18

Konstellation Light has a separate candidate local-only federated reader. See [the private/publication boundary](docs/KU9_PRIVATE_PUBLICATION_BOUNDARY_2026-12-11.md). The 45 private repository snapshots, derived catalogs, inventories, local source links and reports are not Publisher inputs. Existing release gates remain authoritative.
