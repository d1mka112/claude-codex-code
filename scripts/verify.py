"""Check the rendered Codex base prompt without sending a model request."""

import argparse
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
VARIANTS = ("claude-wording", "claude-short", "engineering")


def read_base(items: list[dict]) -> str:
    for item in items:
        if item.get("type") == "message" and item.get("role") == "developer":
            texts = [part["text"] for part in item["content"] if part.get("type") == "input_text"]
            if texts:
                return "\n".join(texts).strip()
    raise ValueError("No developer message found in the Codex prompt output")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("variant", choices=VARIANTS)
    parser.add_argument("--profile")
    parser.add_argument("--expect-absent", action="store_true", help="Expect no bundled variant")
    args = parser.parse_args()

    command = ["codex"]
    if args.profile:
        command.extend(["-p", args.profile])
    command.extend(["debug", "prompt-input"])
    try:
        result = subprocess.run(command, check=True, capture_output=True, text=True, timeout=30)
        base = read_base(json.loads(result.stdout))
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        parser.exit(2, f"Could not inspect the base prompt ({type(error).__name__}).\n")

    match = next(
        (name for name in VARIANTS if (ROOT / "prompts" / f"{name}.md").read_text().strip() == base),
        None,
    )
    if args.expect_absent and match is None:
        print("No bundled adapted prompt is loaded.")
    elif not args.expect_absent and match == args.variant:
        print(f"Base prompt matches {match}.")
    else:
        parser.exit(1, f"Unexpected base prompt: {match or 'outside the bundled variants'}.\n")


if __name__ == "__main__":
    main()
