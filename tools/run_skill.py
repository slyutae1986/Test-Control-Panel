"""
Skill Runner for Test Control Platform

Usage:
    python tools/run_skill.py patch.diff_only --task "Fix execution imports"
"""

import argparse
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = ROOT / "skills"


def load_registry() -> dict:
    registry_file = SKILLS_DIR / "registry.yaml"
    return yaml.safe_load(registry_file.read_text())


def render_skill(skill_name: str, task: str) -> str:
    registry = load_registry()
    meta = registry["skills"].get(skill_name)
    if not meta:
        raise ValueError(f"Skill not found: {skill_name}")

    template_path = SKILLS_DIR / meta["file"]
    template = template_path.read_text()

    return template.replace("{{TASK}}", task)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("skill", help="Skill name, e.g. patch.diff_only")
    parser.add_argument("--task", default="(no task provided)")
    args = parser.parse_args()

    prompt = render_skill(args.skill, args.task)

    print("=" * 70)
    print(f"SKILL PROMPT: {args.skill}")
    print("=" * 70)
    print(prompt)


if __name__ == "__main__":
    main()
