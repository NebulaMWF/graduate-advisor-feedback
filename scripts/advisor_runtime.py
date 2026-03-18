#!/usr/bin/env python3

import argparse
import json

from prepare_command_injection import build_payload, build_state_snapshot
from resolve_control_intent import resolve_intent
from toggle_skill import apply_command


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Single runtime entrypoint for graduate-advisor-feedback: execute control commands or emit task injection."
    )
    parser.add_argument("text", nargs="?", help="Current user text.")
    parser.add_argument("--limit", type=int, default=3, help="Number of template lines to surface for task injection.")
    parser.add_argument("--show-state", action="store_true", help="Show current runtime state instead of handling a user text.")
    parser.add_argument(
        "--format",
        choices=["json", "markdown", "compact", "openclaw_inline"],
        default="openclaw_inline",
        help="Output format for non-control requests.",
    )
    args = parser.parse_args()

    if args.show_state:
        snapshot = build_state_snapshot(args.limit)
        print(json.dumps(snapshot, ensure_ascii=False, indent=2))
        return

    if not args.text:
        parser.error("text is required unless --show-state is used")

    intent = resolve_intent(args.text)
    if intent["matched"]:
        result = apply_command(intent["intent"])
        print(
            json.dumps(
                {
                    "skill": "graduate-advisor-feedback",
                    "type": "control",
                    "intent": intent["intent"],
                    "matched_phrases": intent["matched_phrases"],
                    "result": result,
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return

    payload = build_payload(args.text, args.limit)
    if args.format == "json":
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    elif args.format == "markdown":
        print("# Advisor Runtime Injection")
        print()
        print(payload["prompt_injection"])
    elif args.format == "compact":
        print(payload["compact_injection"])
    else:
        print(payload["openclaw_inline"])


if __name__ == "__main__":
    main()
