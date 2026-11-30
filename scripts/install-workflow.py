"""Install or check the versioned Claude Code planning and exploration additions."""

import argparse
from datetime import datetime
import os
from pathlib import Path
import tempfile


ROOT = Path(__file__).resolve().parents[1]
FILES = (
    Path("agents/claude-explore.toml"),
    Path("skills/claude-code-plan/SKILL.md"),
)


def write_file(path: Path, content: bytes, previous: bytes | None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pending = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
            pending = Path(stream.name)
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        if previous is None:
            os.link(pending, path)
        else:
            if path.is_symlink() or path.read_bytes() != previous:
                raise OSError(f"Target changed during installation: {path}")
            os.replace(pending, path)
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=(ROOT / "VERSION").read_text().strip())
    parser.add_argument("action", choices=("install", "check"))
    parser.add_argument("--replace", action="store_true", help="Back up and replace differing files")
    args = parser.parse_args()
    if args.replace and args.action != "install":
        parser.error("--replace applies to install")

    codex_home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")).expanduser().resolve()
    existing = {}
    desired = {}
    for rel in FILES:
        target = codex_home / rel
        if target.is_symlink() or any(parent.is_symlink() for parent in target.parents if parent != codex_home):
            parser.error(f"Review the existing symbolic link before installing: {target}")
        if target.exists() and not target.is_file():
            parser.error(f"Expected a file at {target}")
        existing[rel] = target.read_bytes() if target.is_file() else None
        desired[rel] = (ROOT / "workflow" / rel).read_bytes()

    pending = [rel for rel in FILES if existing[rel] != desired[rel]]
    if args.action == "check":
        for rel in FILES:
            status = "current" if rel not in pending else "absent" if existing[rel] is None else "different"
            print(f"{status}: {codex_home / rel}")
        raise SystemExit(bool(pending))

    replacements = [rel for rel in pending if existing[rel] is not None]
    if replacements and not args.replace:
        parser.error("Existing files differ. Review them and use --replace to save a backup before updating.")
    if replacements:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        backup = codex_home / "backups" / "claude-codex-workflow" / stamp
        backup.mkdir(parents=True, mode=0o700)
        for rel in replacements:
            target = backup / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open("xb") as stream:
                stream.write(existing[rel])
                stream.flush()
                os.fsync(stream.fileno())
        print(f"Backup: {backup}")

    for rel in pending:
        write_file(codex_home / rel, desired[rel], existing[rel])
    for rel in FILES:
        if (codex_home / rel).read_bytes() != desired[rel]:
            parser.exit(1, f"Verification failed: {codex_home / rel}\n")
        print(f"Installed: {codex_home / rel}")


if __name__ == "__main__":
    main()
