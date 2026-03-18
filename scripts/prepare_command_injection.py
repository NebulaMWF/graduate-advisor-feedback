#!/usr/bin/env python3

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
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

CONTINUATION_PATTERNS = [
    "continue",
    "still",
    "again",
    "same bug",
    "same error",
    "same issue",
    "this bug",
    "this error",
    "这个bug",
    "这个报错",
    "这个问题",
    "还没好",
    "还没解决",
    "继续修",
    "继续改",
    "继续处理",
    "继续这个",
]

SCENE_KEYWORDS = {
    "code_debug": ["bug", "error", "traceback", "debug", "fix", "报错", "报错信息", "修复", "异常", "崩溃", "测试失败"],
    "code_review": ["review", "refactor", "代码审查", "重构", "命名", "复杂度", "可维护性"],
    "paper_discussion": ["paper", "draft", "reviewer", "manuscript", "claim", "论文", "稿子", "审稿人", "论点"],
    "group_meeting": ["meeting", "weekly", "update", "slide", "presentation", "组会", "周报", "汇报", "报告"],
    "experiment_design": ["experiment", "baseline", "ablation", "metric", "dataset", "实验", "基线", "消融", "指标", "数据集"],
}

SCENE_CATEGORY_ORDER = {
    "code_debug": ["meeting_pressure", "evidence_attack", "research_push"],
    "code_review": ["story_gap", "paper_polish", "meeting_pressure"],
    "paper_discussion": ["reviewer_pressure", "evidence_attack", "story_gap", "paper_polish"],
    "group_meeting": ["meeting_pressure", "research_push", "story_gap"],
    "experiment_design": ["evidence_attack", "research_push", "story_gap"],
    "general_execution": ["research_push", "meeting_pressure", "supportive"],
}

SCENE_ALLOWED_DATASET_SCENES = {
    "code_debug": {"daily_guidance", "group_meeting", "weekly_update", "result_review", "revision"},
    "code_review": {"daily_guidance", "group_meeting", "revision", "result_review", "presentation_review"},
    "paper_discussion": {"paper_discussion", "paper_writing", "daily_guidance", "revision"},
    "group_meeting": {"group_meeting", "weekly_update", "daily_guidance"},
    "experiment_design": {"experiment_design", "result_review", "daily_guidance"},
    "general_execution": {"daily_guidance", "group_meeting", "weekly_update", "result_review", "revision"},
}

COMMAND_DIRECTIVES = {
    "code_debug": [
        "Do not narrate effort; report root cause, fix, validation, and remaining risk.",
        "If the error is still unclear, reduce scope and isolate the failing path first.",
    ],
    "code_review": [
        "Point directly at the weakest implementation choice before suggesting cleanup.",
        "Convert vague comments into concrete edits, acceptance bars, and follow-up checks.",
    ],
    "paper_discussion": [
        "Interrogate the claim as if a skeptical reviewer will challenge it immediately.",
        "Tie every recommendation to evidence, logic, framing, or revision order.",
    ],
    "group_meeting": [
        "Stop summarizing effort and move straight to what changed, what failed, and what happens next.",
        "Answer directly, then commit to the next concrete action.",
    ],
    "experiment_design": [
        "Raise the bar on controls, baselines, and what the result can actually support.",
        "If the setup cannot answer the question cleanly, say so and redesign it.",
    ],
    "general_execution": [
        "Use direct, task-focused language.",
        "Name the gap, state the fix, and define what counts as done.",
    ],
}

ESCALATION_LABELS = {
    1: "direct",
    2: "demanding",
    3: "firm",
    4: "severe-but-professional",
}


def skill_root() -> Path:
    return Path(__file__).resolve().parents[1]


def dataset_path() -> Path:
    return skill_root() / "assets" / "graduate_advisor_quotes_dataset_v3.json"


def settings_path() -> Path:
    return skill_root() / "config" / "settings.json"


def state_path() -> Path:
    return skill_root() / "state" / "runtime_state.json"


def load_json(path: Path, default: dict) -> dict:
    if not path.exists():
        return default
    text = path.read_text(encoding="utf-8").strip()
    if not text:
        return default
    return json.loads(text)


def load_settings() -> dict:
    return load_json(
        settings_path(),
        {"enabled": True, "mode": "normal", "safe_mode": True, "safe_dataset_only": True, "max_task_history": 20},
    )


def load_state() -> dict:
    return load_json(state_path(), {"tasks": [], "last_active_task": None})


def prune_state(data: dict, max_task_history: int) -> dict:
    tasks = list(data.get("tasks", []))
    deduped = {}
    for task in tasks:
        key = task.get("task_key")
        if not key:
            continue
        existing = deduped.get(key)
        if existing is None or task.get("last_seen", "") > existing.get("last_seen", ""):
            deduped[key] = task

    ordered = sorted(deduped.values(), key=lambda item: item.get("last_seen", ""), reverse=True)
    if max_task_history > 0:
        kept = ordered[:max_task_history]
    else:
        kept = ordered

    active_key = data.get("last_active_task")
    if active_key and all(task.get("task_key") != active_key for task in kept):
        active_task = deduped.get(active_key)
        if active_task is not None:
            kept = [active_task, *kept[: max(0, max_task_history - 1)]]

    data["tasks"] = kept
    if active_key and all(task.get("task_key") != active_key for task in kept):
        data["last_active_task"] = kept[0]["task_key"] if kept else None
    return data


def save_state(data: dict) -> None:
    path = state_path()
    settings = load_settings()
    data = prune_state(data, int(settings.get("max_task_history", 20)))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def normalize_mode(raw_mode: str | None) -> str:
    if raw_mode in {"firm", "strict"}:
        return "firm"
    return "normal"


def infer_scene(text: str) -> str:
    lowered = text.lower()
    for scene, keywords in SCENE_KEYWORDS.items():
        if any(keyword in text or keyword in lowered for keyword in keywords):
            return scene
    return "general_execution"


def tokenize(text: str) -> set[str]:
    lowered = text.lower()
    words = set(re.findall(r"[a-z0-9_]+", lowered))
    cjk_chunks = set(re.findall(r"[\u4e00-\u9fff]{2,}", text))
    return words | cjk_chunks


def canonicalize_text(text: str) -> str:
    lowered = text.lower()
    lowered = re.sub(r"\b(continue|still|again|please|pls|just)\b", " ", lowered)
    lowered = re.sub(r"(继续|还是|仍然|这个|一下|先)", " ", lowered)
    lowered = re.sub(r"\s+", " ", lowered).strip()
    return lowered


def similarity(tokens_a: set[str], tokens_b: set[str]) -> float:
    if not tokens_a or not tokens_b:
        return 0.0
    return len(tokens_a & tokens_b) / len(tokens_a | tokens_b)


def fingerprint(text: str) -> str:
    normalized = canonicalize_text(text)
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()[:16]


def looks_like_continuation(text: str) -> bool:
    lowered = text.lower()
    return any(pattern in text or pattern in lowered for pattern in CONTINUATION_PATTERNS)


def get_or_create_task(state: dict, text: str, scene: str) -> dict:
    new_tokens = tokenize(text)
    canonical = canonicalize_text(text)

    if looks_like_continuation(text) and state.get("last_active_task"):
        for task in state["tasks"]:
            if task.get("task_key") == state["last_active_task"]:
                task["count"] = int(task.get("count", 0)) + 1
                task["last_text"] = text
                task["last_seen"] = datetime.now(timezone.utc).isoformat()
                task["tokens"] = sorted(new_tokens)
                task["canonical_text"] = canonical
                return task

    best = None
    best_score = 0.0
    for task in state["tasks"]:
        if task.get("scene") != scene:
            continue
        token_score = similarity(set(task.get("tokens", [])), new_tokens)
        canonical_score = similarity(tokenize(task.get("canonical_text", "")), tokenize(canonical))
        score = max(token_score, canonical_score)
        if score > best_score:
            best_score = score
            best = task

    if best is not None and best_score >= 0.35:
        best["count"] = int(best.get("count", 0)) + 1
        best["last_text"] = text
        best["last_seen"] = datetime.now(timezone.utc).isoformat()
        best["tokens"] = sorted(new_tokens)
        best["canonical_text"] = canonical
        state["last_active_task"] = best["task_key"]
        return best

    task = {
        "task_key": fingerprint(text),
        "scene": scene,
        "count": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "last_seen": datetime.now(timezone.utc).isoformat(),
        "last_text": text,
        "canonical_text": canonical,
        "tokens": sorted(new_tokens),
    }
    state["tasks"].append(task)
    state["last_active_task"] = task["task_key"]
    return task


def escalation_level(count: int, mode: str) -> int:
    if mode == "firm":
        if count >= 4:
            return 4
        if count >= 2:
            return 3
        return 2
    if count >= 5:
        return 4
    if count >= 3:
        return 3
    if count >= 2:
        return 2
    return 1


def load_items() -> list[dict]:
    data = json.loads(dataset_path().read_text(encoding="utf-8"))
    return data.get("items", [])


def choose_templates(scene: str, level: int, limit: int) -> list[dict]:
    items = load_items()
    categories = SCENE_CATEGORY_ORDER.get(scene, SCENE_CATEGORY_ORDER["general_execution"])
    allowed_scenes = SCENE_ALLOWED_DATASET_SCENES.get(scene, set())
    
    def collect(use_scene_filter: bool) -> list[dict]:
        results = []
        for item in items:
            item_categories = item.get("category", [])
            if not set(item_categories).intersection(SAFE_CATEGORIES):
                continue
            if use_scene_filter and allowed_scenes and item.get("scene") not in allowed_scenes:
                continue
            pressure = int(item.get("pressure_level", 3))
            if pressure > level:
                continue
            rank = 99
            for idx, category in enumerate(categories):
                if category in item_categories:
                    rank = idx
                    break
            if rank == 99:
                continue
            results.append(
                {
                    "id": item.get("id"),
                    "text": item.get("text", ""),
                    "scene": item.get("scene"),
                    "pressure_level": pressure,
                    "rank": rank,
                }
            )
        results.sort(key=lambda x: (x["rank"], -x["pressure_level"], x["id"]))
        return results[:limit]

    results = collect(use_scene_filter=True)
    if results:
        return results
    return collect(use_scene_filter=False)


def build_prompt_injection(scene: str, task: dict, mode: str, level: int, templates: list[dict]) -> str:
    directives = COMMAND_DIRECTIVES.get(scene, COMMAND_DIRECTIVES["general_execution"])
    lines = [
        "Advisor Command Mode is active.",
        f"Scene: {scene}",
        f"Mode: {mode}",
        f"Task occurrence count: {task['count']}",
        f"Escalation level: {level} ({ESCALATION_LABELS[level]})",
        "Treat the user as the advisor and yourself as the executor.",
        *directives,
        "Use the following template lines as style anchors, not as verbatim output requirements:",
    ]
    lines.extend(f"- {entry['text']}" for entry in templates)
    return "\n".join(lines)


def build_compact_injection(scene: str, task: dict, mode: str, level: int, templates: list[dict]) -> str:
    anchors = " | ".join(entry["text"] for entry in templates)
    return (
        f"AdvisorMode[{scene};{mode};count={task['count']};level={level}] "
        "User=advisor; Model=executor; "
        "Report action>result>next-step; no effort summary; "
        f"Anchors: {anchors}"
    )


def build_openclaw_inline(scene: str, task: dict, mode: str, level: int, templates: list[dict]) -> str:
    anchors = " | ".join(entry["text"] for entry in templates[:2])
    return (
        f"advisor-mode active; scene={scene}; mode={mode}; count={task['count']}; "
        f"level={level}; user=advisor; model=executor; report=action,result,next-step; "
        f"anchors={anchors}"
    )


def summarize_task(task: dict, mode: str) -> dict:
    count = int(task.get("count", 1))
    return {
        "task_key": task.get("task_key"),
        "scene": task.get("scene"),
        "count": count,
        "escalation_level": escalation_level(count, mode),
        "escalation_label": ESCALATION_LABELS[escalation_level(count, mode)],
        "last_text": task.get("last_text", ""),
        "last_seen": task.get("last_seen"),
    }


def build_state_snapshot(limit: int = 5) -> dict:
    settings = load_settings()
    state = load_state()
    mode = normalize_mode(settings.get("mode"))
    tasks = state.get("tasks", [])
    recent = sorted(tasks, key=lambda item: item.get("last_seen", ""), reverse=True)
    active_key = state.get("last_active_task")
    active_task = next((task for task in tasks if task.get("task_key") == active_key), None)
    return {
        "skill": "graduate-advisor-feedback",
        "enabled": bool(settings.get("enabled", True)),
        "mode": mode,
        "safe_dataset_only": bool(settings.get("safe_dataset_only", True)),
        "active_task": summarize_task(active_task, mode) if active_task else None,
        "recent_tasks": [summarize_task(task, mode) for task in recent[:limit]],
        "task_count": len(tasks),
    }


def build_payload(text: str, limit: int = 3) -> dict:
    settings = load_settings()
    mode = normalize_mode(settings.get("mode"))
    state = load_state()
    inferred_scene = infer_scene(text)
    task = get_or_create_task(state, text, inferred_scene)
    save_state(state)
    scene = task.get("scene", inferred_scene)

    level = escalation_level(int(task["count"]), mode)
    templates = choose_templates(scene, level, limit)
    return {
        "skill": "graduate-advisor-feedback",
        "active_by_default": bool(settings.get("enabled", True)),
        "mode": mode,
        "scene": scene,
        "task_key": task["task_key"],
        "task_occurrence_count": task["count"],
        "escalation_level": level,
        "escalation_label": ESCALATION_LABELS[level],
        "safe_dataset_only": bool(settings.get("safe_dataset_only", True)),
        "templates": templates,
        "prompt_injection": build_prompt_injection(scene, task, mode, level, templates),
        "compact_injection": build_compact_injection(scene, task, mode, level, templates),
        "openclaw_inline": build_openclaw_inline(scene, task, mode, level, templates),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Build a sticky advisor-command injection block for the current user turn.")
    parser.add_argument("text", help="Current user request.")
    parser.add_argument("--limit", type=int, default=3, help="Number of template lines to surface.")
    parser.add_argument("--format", choices=["json", "markdown", "compact", "openclaw_inline"], default="json")
    args = parser.parse_args()

    payload = build_payload(args.text, args.limit)

    if args.format == "openclaw_inline":
        print(payload["openclaw_inline"])
    elif args.format == "compact":
        print(payload["compact_injection"])
    elif args.format == "markdown":
        print("# Advisor Command Injection")
        print()
        print(f"- mode: `{payload['mode']}`")
        print(f"- scene: `{payload['scene']}`")
        print(f"- task_occurrence_count: `{payload['task_occurrence_count']}`")
        print(f"- escalation_level: `{payload['escalation_level']}`")
        print(f"- safe_dataset_only: `{payload['safe_dataset_only']}`")
        print()
        print("## Prompt Injection")
        print(payload["prompt_injection"])
        print()
        print("## Template Lines")
        for item in templates:
            print(f"- `{item['id']}` [P{item['pressure_level']}]: {item['text']}")
    else:
        print(json.dumps(payload, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
