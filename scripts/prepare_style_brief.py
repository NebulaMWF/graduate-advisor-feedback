#!/usr/bin/env python3

import argparse
import json
import os
from collections import Counter
from pathlib import Path


SAFE_CATEGORIES = {
    "research_push",
    "meeting_pressure",
    "story_gap",
    "reviewer_pressure",
    "evidence_attack",
    "paper_polish",
    "supportive",
    "schedule_pressure",
}

BLOCKED_CATEGORIES = {
    "admin_exploitation",
    "ambiguity_promise",
    "authority_shift",
    "authorship_guilt",
    "comparison_shaming",
    "effort_shaming",
    "graduation_threat",
    "grant_labor",
    "horizontal_project",
    "innovation_denial",
    "literature_shaming",
    "moral_blackmail",
    "paper_authorship",
    "power_display",
    "pressure_minimization",
    "project_first",
    "pseudo_encouragement",
}

SCENE_PRIORITIES = {
    "paper_discussion": ["reviewer_pressure", "story_gap", "evidence_attack", "paper_polish"],
    "paper_writing": ["paper_polish", "story_gap", "reviewer_pressure"],
    "group_meeting": ["meeting_pressure", "story_gap", "research_push"],
    "weekly_update": ["meeting_pressure", "schedule_pressure", "research_push"],
    "experiment_design": ["evidence_attack", "research_push", "story_gap"],
    "project_execution": ["research_push", "schedule_pressure", "meeting_pressure"],
    "daily_guidance": ["research_push", "supportive", "story_gap"],
    "graduation": ["schedule_pressure", "supportive", "story_gap"],
}

CATEGORY_GUIDANCE = {
    "research_push": "Raise the acceptance bar and stop counting motion as progress.",
    "meeting_pressure": "Force a direct answer, then require the next concrete step.",
    "story_gap": "Point out where motivation, method, evidence, and claim fail to close the loop.",
    "reviewer_pressure": "Stress-test the argument from the perspective of a skeptical reviewer.",
    "evidence_attack": "Separate what the data supports from what the author wants to claim.",
    "paper_polish": "Push framing, clarity, and writing quality until the core contribution is visible.",
    "supportive": "Acknowledge that the problem is fixable, then redirect to the exact weak point.",
    "schedule_pressure": "Turn urgency into a concrete work plan, deadline, or review checkpoint.",
}

AVOID_RULES = [
    "Do not attack intelligence, worth, personality, or future.",
    "Do not use graduation, authorship, or opportunity as leverage.",
    "Do not compare the target to peers, juniors, or other labs.",
    "Do not use guilt, gratitude, loyalty, or sacrifice rhetoric.",
    "Do not leave pressure vague; always pair it with a next action.",
]

STYLE_RULES = [
    "Keep the pressure on the work product, not the person.",
    "Use short, direct sentences with specific nouns and verbs.",
    "Name the gap before proposing fixes.",
    "Ask for evidence, logic, framing, or execution quality.",
    "End with a concrete revision task, experiment, or deadline.",
]


def skill_root() -> Path:
    return Path(__file__).resolve().parents[1]


def resolve_settings_path(explicit_path: str | None) -> Path:
    if explicit_path:
        return Path(explicit_path)
    return skill_root() / "config" / "settings.json"


def load_settings(settings_path: Path) -> dict:
    if not settings_path.exists():
        return {"enabled": True, "mode": "normal", "safe_mode": True, "safe_dataset_only": True}
    return json.loads(settings_path.read_text(encoding="utf-8"))


def env_enabled_override() -> bool | None:
    raw = os.getenv("GRADUATE_ADVISOR_FEEDBACK_ENABLED")
    if raw is None:
        return None
    value = raw.strip().lower()
    if value in {"1", "true", "yes", "on"}:
        return True
    if value in {"0", "false", "no", "off"}:
        return False
    return None


def resolve_dataset_path(explicit_path: str | None) -> Path:
    candidates = []
    if explicit_path:
        candidates.append(Path(explicit_path))

    candidates.extend(
        [
            skill_root() / "assets" / "graduate_advisor_quotes_dataset_v3.json",
            skill_root() / "graduate_advisor_quotes_dataset_v3.json",
        ]
    )

    for candidate in candidates:
        if candidate.exists():
            return candidate

    raise FileNotFoundError("Could not locate graduate_advisor_quotes_dataset_v3.json")


def display_path(path: Path) -> str:
    try:
        return str(path.relative_to(skill_root()))
    except ValueError:
        return str(path)


def load_items(dataset_path: Path) -> list[dict]:
    data = json.loads(dataset_path.read_text(encoding="utf-8"))
    return data.get("items", [])


def normalize_mode(raw_mode: str | None) -> str:
    if raw_mode in {"firm", "strict"}:
        return "firm"
    return "normal"


def effective_pressure_for_mode(target_pressure: int, mode: str) -> int:
    if mode == "firm":
        return min(4, target_pressure + 1)
    return target_pressure


def score_item(item: dict, scene: str | None, target_pressure: int, mode: str) -> int:
    score = 0
    item_categories = item.get("category", [])
    item_scene = item.get("scene")
    item_pressure = item.get("pressure_level", 3)

    if scene and item_scene == scene:
        score += 8

    priorities = SCENE_PRIORITIES.get(scene or "", [])
    for idx, category in enumerate(priorities):
        if category in item_categories:
            score += 6 - idx

    score += max(0, 4 - abs(int(item_pressure) - target_pressure))
    safe_tones = {"firm", "serious", "technical", "critical", "cold", "plain"}
    if mode == "firm":
        safe_tones.update({"blunt", "directive", "assertive", "urgent"})
        if int(item_pressure) >= 4:
            score += 2
    score += 1 if item.get("tone") in safe_tones else 0
    return score


def filter_items(items: list[dict], scene: str | None, target_pressure: int, mode: str) -> list[dict]:
    filtered = []
    for item in items:
        categories = set(item.get("category", []))
        if not categories.intersection(SAFE_CATEGORIES):
            continue
        if categories.intersection(BLOCKED_CATEGORIES):
            continue
        if int(item.get("pressure_level", 3)) > max(target_pressure + 1, 4):
            continue
        filtered.append(item)

    filtered.sort(key=lambda item: score_item(item, scene, target_pressure, mode), reverse=True)
    return filtered


def make_example(item: dict) -> dict:
    categories = [c for c in item.get("category", []) if c in SAFE_CATEGORIES]
    lead_category = categories[0] if categories else "supportive"
    return {
        "source_id": item.get("id"),
        "scene": item.get("scene"),
        "tone": item.get("tone"),
        "pressure_level": item.get("pressure_level"),
        "category": lead_category,
        "safe_paraphrase": CATEGORY_GUIDANCE.get(lead_category, CATEGORY_GUIDANCE["supportive"]),
    }


def build_brief(
    items: list[dict],
    scene: str | None,
    target_pressure: int,
    mode: str,
    settings: dict,
    limit: int,
    dataset_path: Path,
) -> dict:
    chosen = items[:limit]
    category_counts = Counter()
    for item in chosen:
        for category in item.get("category", []):
            if category in SAFE_CATEGORIES:
                category_counts[category] += 1

    dominant_categories = [category for category, _ in category_counts.most_common(4)]
    if not dominant_categories and scene in SCENE_PRIORITIES:
        dominant_categories = SCENE_PRIORITIES[scene][:3]

    action_templates = [CATEGORY_GUIDANCE[category] for category in dominant_categories if category in CATEGORY_GUIDANCE]
    if not action_templates:
        action_templates = [CATEGORY_GUIDANCE["supportive"]]

    return {
        "skill": "graduate-advisor-feedback",
        "mode": mode,
        "dataset_path": display_path(dataset_path),
        "scene": scene,
        "pressure": target_pressure,
        "safe_dataset_only": settings.get("safe_dataset_only", True),
        "matched_examples": len(chosen),
        "dominant_categories": dominant_categories,
        "style_rules": STYLE_RULES,
        "avoid_rules": AVOID_RULES,
        "action_templates": action_templates,
        "examples": [make_example(item) for item in chosen],
    }


def render_markdown(brief: dict) -> str:
    lines = [
        "# Graduate Advisor Feedback Brief",
        "",
        f"- mode: `{brief['mode']}`",
        f"- scene: `{brief['scene']}`" if brief["scene"] else "- scene: `auto`",
        f"- pressure: `{brief['pressure']}`",
        f"- safe_dataset_only: `{brief['safe_dataset_only']}`",
        f"- matched_examples: `{brief['matched_examples']}`",
        f"- dominant_categories: `{', '.join(brief['dominant_categories']) or 'supportive'}`",
        "",
        "## Style Rules",
    ]
    lines.extend(f"- {rule}" for rule in brief["style_rules"])
    lines.extend(["", "## Avoid Rules"])
    lines.extend(f"- {rule}" for rule in brief["avoid_rules"])
    lines.extend(["", "## Action Templates"])
    lines.extend(f"- {template}" for template in brief["action_templates"])
    lines.extend(["", "## Dataset-Derived Examples"])
    for example in brief["examples"]:
        lines.append(
            f"- `{example['source_id']}` [{example['scene']}/{example['tone']}/P{example['pressure_level']}] "
            f"`{example['category']}`: {example['safe_paraphrase']}"
        )
    return "\n".join(lines)


def build_disabled_payload(settings_path: Path) -> dict:
    return {
        "enabled": False,
        "reason": "graduate-advisor-feedback is disabled",
        "settings_path": display_path(settings_path),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a safe, high-standard graduate-advisor feedback brief from the local corpus.")
    parser.add_argument("--dataset", help="Override dataset path.")
    parser.add_argument("--settings", help="Override local settings.json path.")
    parser.add_argument("--scene", help="Scene such as paper_discussion, group_meeting, or weekly_update.")
    parser.add_argument("--pressure", type=int, default=3, help="Target pressure from 1 to 5.")
    parser.add_argument("--limit", type=int, default=6, help="How many dataset-derived examples to surface.")
    parser.add_argument("--status", action="store_true", help="Print resolved enable/disable state and exit.")
    parser.add_argument("--ignore-disabled", action="store_true", help="Run even if the local switch is disabled.")
    parser.add_argument("--format", choices=["json", "markdown"], default="markdown")
    args = parser.parse_args()

    settings_path = resolve_settings_path(args.settings)
    settings = load_settings(settings_path)
    env_override = env_enabled_override()
    enabled = settings.get("enabled", True) if env_override is None else env_override

    if args.status:
        print(
            json.dumps(
                {
                    "skill": "graduate-advisor-feedback",
                    "enabled": enabled,
                    "mode": normalize_mode(settings.get("mode")),
                    "env_override": env_override,
                    "settings_path": display_path(settings_path),
                    "settings": settings,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return

    if not enabled and not args.ignore_disabled:
        payload = build_disabled_payload(settings_path)
        if args.format == "json":
            print(json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            print(
                "# Graduate Advisor Feedback Brief\n\n"
                "- enabled: `false`\n"
                f"- mode: `{normalize_mode(settings.get('mode'))}`\n"
                f"- reason: `{payload['reason']}`\n"
                f"- settings_path: `{payload['settings_path']}`\n\n"
                "Enable it with `scripts/toggle_skill.py enable`, or pass `--ignore-disabled` for a one-off run."
            )
        return

    mode = normalize_mode(settings.get("mode"))
    target_pressure = effective_pressure_for_mode(min(5, max(1, args.pressure)), mode)
    dataset_path = resolve_dataset_path(args.dataset)
    items = load_items(dataset_path)
    filtered = filter_items(items, args.scene, target_pressure, mode)
    brief = build_brief(filtered, args.scene, target_pressure, mode, settings, args.limit, dataset_path)

    if args.format == "json":
        print(json.dumps(brief, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(brief))


if __name__ == "__main__":
    main()
