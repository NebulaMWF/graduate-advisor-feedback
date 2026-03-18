#!/usr/bin/env python3

import argparse
import json
from pathlib import Path


COMMAND_ALIASES = {
    "enable": "enable",
    "on": "enable",
    "resume": "enable",
    "start": "enable",
    "disable": "disable",
    "off": "disable",
    "pause": "disable",
    "stop": "disable",
    "status": "status",
    "state": "status",
    "check": "status",
    "reset": "reset_state",
    "clear": "reset_state",
    "reset-state": "reset_state",
    "reset_state": "reset_state",
    "normal": "mode_normal",
    "mode-normal": "mode_normal",
    "mode_normal": "mode_normal",
    "firm": "mode_firm",
    "mode-firm": "mode_firm",
    "mode_firm": "mode_firm",
    "strict": "mode_firm",
    "mode-strict": "mode_firm",
    "mode_strict": "mode_firm",
}

SKILL_ID = "graduate-advisor-feedback"


def config_path() -> Path:
    return Path(__file__).resolve().parents[1] / "config" / "settings.json"


def state_path() -> Path:
    return Path(__file__).resolve().parents[1] / "state" / "runtime_state.json"


def load_config() -> dict:
    path = config_path()
    if not path.exists():
        return {"enabled": True, "mode": "normal", "safe_mode": True, "safe_dataset_only": True, "max_task_history": 20}
    return json.loads(path.read_text(encoding="utf-8"))


def save_config(data: dict) -> None:
    path = config_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def reset_runtime_state() -> None:
    path = state_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps({"tasks": [], "last_active_task": None}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def normalize_command(raw: str) -> str:
    command = COMMAND_ALIASES.get(raw.strip().lower())
    if command is None:
        choices = ", ".join(sorted(COMMAND_ALIASES))
        raise ValueError(f"Unknown command: {raw}. Supported commands: {choices}")
    return command


def apply_command(command: str) -> dict:
    data = load_config()
    normalized = normalize_command(command)
    if normalized == "enable":
        data["enabled"] = True
        save_config(data)
        return {"skill": SKILL_ID, "command": normalized, "enabled": True, "mode": data.get("mode", "normal")}
    if normalized == "disable":
        data["enabled"] = False
        save_config(data)
        return {"skill": SKILL_ID, "command": normalized, "enabled": False, "mode": data.get("mode", "normal")}
    if normalized == "mode_normal":
        data["mode"] = "normal"
        save_config(data)
        return {"skill": SKILL_ID, "command": normalized, "enabled": data.get("enabled", True), "mode": "normal"}
    if normalized == "mode_firm":
        data["mode"] = "firm"
        save_config(data)
        return {"skill": SKILL_ID, "command": normalized, "enabled": data.get("enabled", True), "mode": "firm"}
    if normalized == "reset_state":
        reset_runtime_state()
        return {"skill": SKILL_ID, "command": normalized, "enabled": data.get("enabled", True), "mode": data.get("mode", "normal")}
    return {"skill": SKILL_ID, "command": normalized, **data}


def main() -> None:
    parser = argparse.ArgumentParser(description="Enable, disable, or inspect the graduate-advisor-feedback skill.")
    parser.add_argument("command", help="Command such as enable, disable, status, on, off, pause, or resume.")
    parser.add_argument("--json", action="store_true", help="Print JSON output.")
    args = parser.parse_args()

    result = apply_command(args.command)
    if args.json or result["command"] == "status":
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    state = "enabled" if result["enabled"] else "disabled"
    print(f"{SKILL_ID}: {state}")


if __name__ == "__main__":
    main()
