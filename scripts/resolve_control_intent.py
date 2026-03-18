#!/usr/bin/env python3

import argparse
import json
import re


INTENT_PATTERNS = {
    "enable": [
        "开启导师反馈模式",
        "打开导师反馈模式",
        "启用导师反馈模式",
        "恢复导师反馈模式",
        "重新开启导师反馈模式",
        "重新启用导师反馈模式",
        "开启导师模式",
        "打开导师模式",
        "启用导师模式",
        "恢复导师模式",
        "重新开启导师模式",
        "重新启用导师模式",
        "开启这个skill",
        "启用这个skill",
        "打开这个skill",
        "开启这个技能",
        "启用这个技能",
        "打开这个技能",
        "turn on advisor feedback mode",
        "enable advisor feedback mode",
        "resume advisor feedback mode",
        "turn advisor feedback mode on",
        "start advisor feedback mode",
        "turn on advisor mode",
        "enable advisor mode",
        "resume advisor mode",
        "turn on this skill",
        "enable this skill",
        "resume this skill",
    ],
    "disable": [
        "关闭导师反馈模式",
        "关掉导师反馈模式",
        "停用导师反馈模式",
        "禁用导师反馈模式",
        "暂停导师反馈模式",
        "关闭导师模式",
        "关掉导师模式",
        "停用导师模式",
        "禁用导师模式",
        "暂停导师模式",
        "关闭这个skill",
        "关掉这个skill",
        "停用这个skill",
        "禁用这个skill",
        "暂停这个skill",
        "关闭这个技能",
        "关掉这个技能",
        "停用这个技能",
        "禁用这个技能",
        "暂停这个技能",
        "turn off advisor feedback mode",
        "disable advisor feedback mode",
        "pause advisor feedback mode",
        "turn advisor feedback mode off",
        "stop advisor feedback mode",
        "turn off advisor mode",
        "disable advisor mode",
        "pause advisor mode",
        "turn off this skill",
        "disable this skill",
        "pause this skill",
    ],
    "status": [
        "查看导师反馈模式状态",
        "检查导师反馈模式状态",
        "导师反馈模式状态",
        "导师反馈模式开了吗",
        "导师反馈模式现在开着吗",
        "导师反馈模式现在是开还是关",
        "查看导师模式状态",
        "检查导师模式状态",
        "导师模式状态",
        "导师模式开了吗",
        "导师模式现在开着吗",
        "导师模式现在是开还是关",
        "查看这个skill状态",
        "检查这个skill状态",
        "这个skill开着吗",
        "这个技能开着吗",
        "查看这个技能状态",
        "检查这个技能状态",
        "check advisor feedback mode status",
        "is advisor feedback mode enabled",
        "advisor feedback mode status",
        "what is the advisor feedback mode status",
        "is advisor feedback mode on",
        "which mode is active",
        "check advisor mode status",
        "is advisor mode enabled",
        "check this skill status",
        "is this skill enabled",
        "skill status",
    ],
    "mode_normal": [
        "切换到普通模式",
        "切换普通模式",
        "开启普通模式",
        "使用普通模式",
        "恢复普通模式",
        "切换到普通反馈模式",
        "使用普通反馈模式",
        "normal mode",
        "switch to normal mode",
        "use normal mode",
        "switch back to normal mode",
        "enable normal mode",
        "use normal feedback mode",
    ],
    "mode_firm": [
        "切换到坚定模式",
        "切换坚定模式",
        "开启坚定模式",
        "使用坚定模式",
        "切换到坚定反馈模式",
        "开启坚定反馈模式",
        "使用坚定反馈模式",
        "firm mode",
        "switch to firm mode",
        "use firm mode",
        "enable firm mode",
        "enable firm feedback mode",
        "use firm feedback mode",
        "切换到严格模式",
        "开启严格模式",
        "strict mode",
        "switch to strict mode",
        "切换到高压反馈模式",
        "开启高压反馈模式",
        "turn on high pressure feedback mode",
    ],
    "reset_state": [
        "重置任务状态",
        "清空任务状态",
        "重置当前任务状态",
        "清空当前任务状态",
        "清空导师反馈模式状态",
        "reset task state",
        "clear task state",
        "reset advisor feedback state",
        "clear advisor feedback state",
        "forget current task",
    ],
}


def normalize_text(text: str) -> str:
    lowered = text.strip().lower()
    lowered = re.sub(r"\s+", "", lowered)
    lowered = re.sub(r"[，。！？、,.!?;:：'\"“”‘’()（）\\-]+", "", lowered)
    return lowered


def resolve_intent(text: str) -> dict:
    normalized = normalize_text(text)
    for intent, phrases in INTENT_PATTERNS.items():
        matched = [phrase for phrase in phrases if normalize_text(phrase) in normalized]
        if matched:
            return {
                "matched": True,
                "intent": intent,
                "matched_phrases": matched,
                "normalized_text": normalized,
            }
    return {
        "matched": False,
        "intent": "unknown",
        "matched_phrases": [],
        "normalized_text": normalized,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Resolve natural-language control phrases for graduate-advisor-feedback.")
    parser.add_argument("text", help="Natural-language command text.")
    args = parser.parse_args()
    print(json.dumps(resolve_intent(args.text), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
