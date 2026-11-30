"""Install an adapted base prompt for a Codex profile, project, or account."""

import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import re
import stat
import tempfile
import tomllib


ROOT = Path(__file__).resolve().parents[1]
PROFILES = {
    "claude-wording": "sol-opus-6-2",
    "engineering": "sol-engineering-6-2",
}


def set_top_level(content: str, key: str, value: str) -> str:
    settings = tomllib.loads(content)
    if settings.get(key) == value:
        return content

    assignment = f"{key} = {json.dumps(value, ensure_ascii=False)}"
    expected = {**settings, key: value}
    newline = "\r\n" if "\r\n" in content else "\n"
    if key not in settings:
        return assignment + newline + content

    # Existing installations write single-line, quoted values. Validate the
    # entire document to ensure we didn't mistake a nested key for this one.
    pattern = re.compile(
        rf"""^(?P<indent>[ \t]*){re.escape(key)}[ \t]*=[ \t]*(?:"(?:[^"\\\r\n]|\\.)*"|'[^'\r\n]*')(?P<suffix>[ \t]*(?:#[^\r\n]*)?)(?=\r?$)""",
        re.MULTILINE,
    )
    for match in pattern.finditer(content):
        line = match["indent"] + assignment + match["suffix"]
        candidate = content[:match.start()] + line + content[match.end():]
        try:
            parsed = tomllib.loads(candidate)
        except tomllib.TOMLDecodeError:
            continue
        if parsed == expected:
            return candidate
    raise ValueError(f"Set the existing top-level {key} in the TOML manually.")


def update_config(path: Path, values: dict[str, str]) -> Path | None:
    if path.is_symlink():
        raise ValueError(f"{path} is a symlink. Edit its source TOML directly.")
    original = path.read_bytes() if path.exists() else None
    content = original.decode("utf-8") if original is not None else ""
    for key, value in values.items():
        content = set_top_level(content, key, value)
    updated = content.encode("utf-8")
    if updated == original:
        return None

    path.parent.mkdir(parents=True, exist_ok=True)
    mode = stat.S_IMODE(path.stat().st_mode) if original is not None else 0o600
    backup = None
    if original is not None:
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        backup = path.with_name(f"{path.name}.bak-{stamp}")
        fd = os.open(backup, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "wb") as file:
            file.write(original)
            file.flush()
            os.fsync(file.fileno())

    pending = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as file:
            pending = Path(file.name)
            file.write(updated)
            file.flush()
            os.fchmod(file.fileno(), mode)
            os.fsync(file.fileno())
        current = path.read_bytes() if path.exists() else None
        if path.is_symlink() or current != original:
            raise ValueError(f"{path} changed during installation. Run again after reviewing it.")
        os.replace(pending, path)
    finally:
        if pending is not None:
            pending.unlink(missing_ok=True)
    return backup


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version=(ROOT / "VERSION").read_text().strip())
    parser.add_argument("scope", choices=("profile", "project", "global"))
    parser.add_argument("variant", choices=PROFILES)
    parser.add_argument("--worktree", type=Path, help="Git worktree root for project scope")
    args = parser.parse_args()

    if (args.scope == "project") != (args.worktree is not None):
        parser.error("--worktree is required for project scope and applies only there")

    codex_home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")).expanduser().resolve()
    name = PROFILES[args.variant]
    template_path = ROOT / "profiles" / f"{name}.config.toml"
    settings = tomllib.loads(template_path.read_text())
    prompt_path = (template_path.parent / settings["model_instructions_file"]).resolve()
    if not prompt_path.read_text().strip():
        parser.error(f"Prompt is empty at {prompt_path}")
    values = {"model_instructions_file": str(prompt_path)}

    if args.scope == "profile":
        path = codex_home / f"{name}.config.toml"
        values["model"] = settings["model"]
    elif args.scope == "global":
        path = codex_home / "config.toml"
    else:
        worktree = args.worktree.expanduser().resolve()
        if not (worktree / ".git").exists():
            parser.error(f"Specify the root of a Git checkout or worktree, got {worktree}")
        path = worktree / ".codex" / "config.toml"

    try:
        backup = update_config(path, values)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Installation stopped: {error}\n")
    print(f"Configuration: {path}")
    print(f"Prompt: {prompt_path}")
    if backup:
        print(f"Backup: {backup}")
    if args.scope == "profile":
        print(f"Launch: codex -p {name}")


if __name__ == "__main__":
    main()
