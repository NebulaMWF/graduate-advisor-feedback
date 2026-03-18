#!/usr/bin/env python3

import argparse
import json

from resolve_control_intent import resolve_intent
from toggle_skill import apply_command


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Resolve a natural-language control command and apply it to graduate-advisor-feedback."
    )
    parser.add_argument("text", help="Natural-language control text.")
    args = parser.parse_args()

    intent_result = resolve_intent(args.text)
    if not intent_result["matched"]:
        print(
            json.dumps(
                {
                    "skill": "graduate-advisor-feedback",
                    "matched": False,
                    "intent": "unknown",
                    "message": "No control intent matched. Do not toggle the switch.",
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return

    result = apply_command(intent_result["intent"])
    print(
        json.dumps(
            {
                "skill": "graduate-advisor-feedback",
                "matched": True,
                "intent": intent_result["intent"],
                "matched_phrases": intent_result["matched_phrases"],
                "result": result,
            },
            ensure_ascii=False,
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
