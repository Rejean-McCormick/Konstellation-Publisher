"""Non-destructive, fail-closed safety checks for Konstellation Publisher.

This does NOT approve public data publication. No C1/C2/C3 trusted verifier is
currently wired; a live deployment MUST remain disabled.
"""
from __future__ import annotations

import hashlib
import io
import gzip
import json
from pathlib import Path
import tarfile


class PublicationBlocked(RuntimeError):
    pass


REQUIRED_FILES = (
    'package.json', 'package-lock.json', 'astro.config.mjs',
    'svelte.config.js', 'server/index.mjs', 'server/config.mjs',
    'src/pages/index.astro',
)
# Package allowlist for the actual Konstellation source tree, not directories
# containing arbitrary local/private build output.
ALLOWED_ROOT_FILES = {
    'package.json', 'package-lock.json', 'astro.config.mjs',
    'svelte.config.js',
}
ALLOWED_TOP_DIRECTORIES = {'server', 'src', 'public', 'contracts'}
BLOCKED_NAMES = {'.env', '.git', '.ssh', '.npmrc', 'secrets', 'private',
                 'node_modules', '__pycache__', '.DS_Store'}
# Reviewed exact source bytes, not an exception for private data or arbitrary .mjs.
REVIEWED_PRIVATE_CODE = {
    'server/integrations/c1-private-external.mjs':
        '97b8ca460c4fdc6c1213ebddb40f25e8b92d2b0c1f8d6b42a24fc8f5aa4a6b1e',
}
# Only the exact reviewed static logo is allowed, not the SVG extension.
REVIEWED_PUBLIC_ASSETS = {
    'public/brand-logo.svg':
        '6b02eaf8ab47803f58e8fd56c942c9438639c7a303fdb6a5ba4c5a3f9e137b28',
}
CODE_SUFFIXES = {
    'server': {'.mjs', '.js'},
    'src': {'.mjs', '.js', '.svelte', '.astro', '.css'},
    'public': {'.mjs', '.js', '.html', '.css'},
}
BLOCKED_SUFFIXES = {'.key', '.pem', '.p12', '.pfx', '.sqlite', '.db',
                    '.bak', '.log', '.tmp'}


def digest_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def audit_checkout(root: Path) -> dict:
    root = root.resolve(strict=True)
    for rel in REQUIRED_FILES:
        f = root / rel
        if not f.is_file() or f.is_symlink():
            raise PublicationBlocked(f'Fichier indispensable absent ou lien symbolique: {rel}')
    try:
        package = json.loads((root / 'package.json').read_text(encoding='utf-8'))
        lock = json.loads((root / 'package-lock.json').read_text(encoding='utf-8'))
    except (ValueError, OSError) as exc:
        raise PublicationBlocked('package.json / lockfile non valide') from exc
    version = package.get('version')
    if not isinstance(version, str) or not version.startswith('1.'):
        raise PublicationBlocked('Publisher v0.2 exige Konstellation 1.x; aucun ancien moteur accepté')
    if lock.get('name') != package.get('name') or lock.get('version') != version:
        raise PublicationBlocked('package-lock.json incohérent avec package.json')
    rootlock = (lock.get('packages') or {}).get('', {})
    if rootlock.get('version') != version or rootlock.get('name') != package.get('name'):
        raise PublicationBlocked('Lockfile racine incohérent')
    for field in ('dependencies', 'devDependencies', 'optionalDependencies', 'peerDependencies'):
        if (package.get(field) or {}) != (rootlock.get(field) or {}):
            raise PublicationBlocked(f'Lockfile racine incohérent: {field}')
    scripts = package.get('scripts') or {}
    if not all(isinstance(scripts.get(k), str) and scripts[k] for k in ('build','start','release:check')):
        raise PublicationBlocked('Scripts de release obligatoires absents')
    return {'version': version, 'package_lock_sha256': digest_file(root/'package-lock.json'),
            'qualification': 'NOT_VERIFIED', 'publication_authorization': 'NOT_VERIFIED'}


def _include_file(root: Path, path: Path) -> bool:
    rel = path.relative_to(root)
    parts = rel.parts
    if not parts:
        return False
    if len(parts) == 1:
        return parts[0] in ALLOWED_ROOT_FILES
    if parts[0] not in ALLOWED_TOP_DIRECTORIES:
        return False
    if any(x in BLOCKED_NAMES or x.lower().startswith('.env') or x.startswith('.backup') for x in parts):
        raise PublicationBlocked(f'Fichier sensible sous chemin de source autorisé: {rel.as_posix()}')
    name = rel.as_posix()
    if name in REVIEWED_PRIVATE_CODE:
        if digest_file(path) != REVIEWED_PRIVATE_CODE[name]:
            raise PublicationBlocked(f'Module C1 audité modifié: {name}')
    elif any(x in part.lower() for part in parts for x in ('secret', 'credential', 'password', 'private')) or path.name.lower().endswith(('.local.json','.private.json')):
        raise PublicationBlocked(f'Nom sensible sous source autorisée: {name}')
    if name in REVIEWED_PUBLIC_ASSETS:
        if digest_file(path) != REVIEWED_PUBLIC_ASSETS[name]:
            raise PublicationBlocked(f'Ressource publique auditée modifiée: {name}')
        return True
    if parts[0] in CODE_SUFFIXES and path.suffix.lower() not in CODE_SUFFIXES[parts[0]]:
        raise PublicationBlocked(f'Fichier hors profil code audité: {name}')
    if parts[0] == 'contracts' and not (path.name.endswith('.schema.json') or path.name == 'README.md'):
        raise PublicationBlocked(f'Fichier hors profil contrats audité: {name}')
    if path.suffix.lower() in BLOCKED_SUFFIXES:
        raise PublicationBlocked(f'Extension sensible sous source autorisée: {rel.as_posix()}')
    return True


def build_code_tar(root: Path, output: Path) -> dict:
    root = root.resolve(strict=True)
    summary = audit_checkout(root)
    selected = []
    for base_name in sorted(ALLOWED_TOP_DIRECTORIES):
        base = root/base_name
        if not base.exists():
            continue
        if base.is_symlink():
            raise PublicationBlocked(f'Dossier source symbolique interdit: {base_name}')
        for item in base.rglob('*'):
            if item.is_symlink():
                raise PublicationBlocked(f'Lien symbolique interdit: {item.relative_to(root)}')
            if item.is_file() and _include_file(root,item):
                selected.append(item)
    selected.extend(root/name for name in sorted(ALLOWED_ROOT_FILES))
    if not all(x.is_file() for x in selected):
        raise PublicationBlocked('Fichier racine requis manquant dans allowlist')
    output.parent.mkdir(parents=True, exist_ok=True)
    # Reproducible *code* archive: timestamps/uid/gid and gzip metadata do not
    # depend on which operator's machine packaged the exact same source bytes.
    # This remains a local candidate bundle, NOT publication authorization.
    with output.open('wb') as target, gzip.GzipFile(filename='', mode='wb', fileobj=target, mtime=0) as gz:
        with tarfile.open(fileobj=gz, mode='w', format=tarfile.PAX_FORMAT) as tf:
            for item in sorted(selected, key=lambda f: f.relative_to(root).as_posix()):
                rel = item.relative_to(root).as_posix()
                meta = tarfile.TarInfo(rel)
                meta.size = item.stat().st_size
                meta.mtime = 0
                meta.uid = meta.gid = 0
                meta.uname = meta.gname = ''
                # Explicit read-only regular files; executability is provided by
                # the runtime/scripts, never by an uncontrolled source mode bit.
                meta.mode = 0o644
                if rel in REVIEWED_PRIVATE_CODE:
                    raw = item.read_bytes()
                    if hashlib.sha256(raw).hexdigest() != REVIEWED_PRIVATE_CODE[rel]:
                        raise PublicationBlocked(f'Module C1 audité modifié pendant le paquetage: {rel}')
                    meta.size = len(raw)
                    tf.addfile(meta, fileobj=io.BytesIO(raw))
                elif rel in REVIEWED_PUBLIC_ASSETS:
                    raw = item.read_bytes()
                    if hashlib.sha256(raw).hexdigest() != REVIEWED_PUBLIC_ASSETS[rel]:
                        raise PublicationBlocked(f'Ressource publique auditée modifiée pendant le paquetage: {rel}')
                    meta.size = len(raw)
                    tf.addfile(meta, fileobj=io.BytesIO(raw))
                else:
                    with item.open('rb') as source:
                        tf.addfile(meta, fileobj=source)
    return {**summary,'included_files':len(selected),'archive_sha256':digest_file(output)}


def assert_no_unqualified_content(pack_file: str | None, lenses_dir: str | None) -> None:
    if pack_file or lenses_dir:
        raise PublicationBlocked('Import de données/Lens bloqué: aucun vérificateur C1/C2/C3 fiable raccordé. Rien ne sera empaqueté.')


def assert_live_deploy_permitted() -> None:
    raise PublicationBlocked('Déploiement public désactivé dans 0.2.0-alpha.2: autorisation C1/C2/C3 et staging/rollback VPS non qualifiés. Aucun SSH/Docker/Traefik exécuté.')
