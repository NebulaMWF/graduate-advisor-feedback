#!/usr/bin/env python3

import argparse
import json

from prepare_command_injection import build_state_snapshot


def main() -> None:
    parser = argparse.ArgumentParser(description="View the current runtime task state for graduate-advisor-feedback.")
    parser.add_argument("--limit", type=int, default=5, help="How many recent tasks to show.")
    parser.add_argument("--format", choices=["json", "markdown"], default="json")
    args = parser.parse_args()

    snapshot = build_state_snapshot(args.limit)
    if args.format == "json":
        print(json.dumps(snapshot, ensure_ascii=False, indent=2))
        return

    print("# Advisor Runtime State")
    print()
    print(f"- enabled: `{snapshot['enabled']}`")
    print(f"- mode: `{snapshot['mode']}`")
    print(f"- safe_dataset_only: `{snapshot['safe_dataset_only']}`")
    print(f"- task_count: `{snapshot['task_count']}`")
    print()
    print("## Active Task")
    active = snapshot["active_task"]
    if active is None:
        print("- none")
    else:
        print(f"- task_key: `{active['task_key']}`")
        print(f"- scene: `{active['scene']}`")
        print(f"- count: `{active['count']}`")
        print(f"- escalation_level: `{active['escalation_level']}`")
        print(f"- escalation_label: `{active['escalation_label']}`")
        print(f"- last_text: `{active['last_text']}`")
    print()
    print("## Recent Tasks")
    for task in snapshot["recent_tasks"]:
        print(
            f"- `{task['task_key']}` [{task['scene']}] count={task['count']} "
            f"level={task['escalation_level']} ({task['escalation_label']}): {task['last_text']}"
        )


if __name__ == "__main__":
    main()
