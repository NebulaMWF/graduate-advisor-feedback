# Graduate Advisor Feedback

[中文说明](./README.zh-CN.md)

## Skill Overview

This skill is built for academic command-and-execution workflows that need the user to stay in the advisor role while the model stays in the executor role.

Typical tasks:

- keep an "advisor command mode" active across multiple turns
- track whether the same task is appearing again and escalate pressure gradually
- inject scene-appropriate safe corpus templates into the model's behavior
- make the model respond more like an executor under advisor supervision

## Disclaimer

This skill packages internet-derived and curated text examples for research-style prompting only.

- The dataset content is compiled from public online materials and adapted examples.
- It does not point to, describe, or target any specific real person, lab, school, or institution.
- It is provided only to improve AI feedback efficiency and workflow experimentation.
- It is not an endorsement of harassment, coercion, humiliation, threats, or abusive supervision.

## Default Behavior In OpenClaw

When this skill is loaded in OpenClaw and the local runtime switch is enabled, it is meant to stay active by default for later graduate-advisor-feedback requests.

- You do not need to repeat `$graduate-advisor-feedback` on every relevant turn.
- A natural-language enable command can act as a sticky activation until you disable or pause the skill again.
- If you want this behavior, keep the OpenClaw master switch enabled.
- After it is enabled once, later relevant requests can be plain natural conversation.
- You do not need extra prompts like "use advisor feedback mode" or "rewrite this in advisor style" on every turn if the context is already clear.

## Public Dataset Policy

The bundled public dataset in `assets/graduate_advisor_quotes_dataset_v3.json` contains only safety-reviewed feedback categories.

- It does not include categories such as graduation threats, humiliation, moral blackmail, authorship coercion, peer shaming, or similar high-risk patterns.
- The published skill therefore ships only with categories suitable for academic feedback tooling.
- This keeps the repository suitable for public distribution and ensures the skill remains a feedback tool rather than a coercive template pack.

`graduate-advisor-feedback` is a self-contained AgentSkills/OpenClaw-compatible skill.

It generates a strict graduate-advisor style for paper reviews, meeting pushback, experiment critique, and deadline pressure using only the bundled safe feedback categories.

Bundled assets:

- `assets/graduate_advisor_quotes_dataset_v3.json`
- `config/settings.json`
- `scripts/*.py`

## Example Templates

The skill does not copy dataset lines verbatim, but these examples show the output shape it is optimized for.

### Normal mode

- "The issue is not that you wrote too little. The issue is that the evidence still does not support the claim you are making here."
- "Do not summarize effort. Tell me what changed, what failed, and what the next concrete step is."
- "This version is not ready yet. First fix the logic gap between motivation, method, and conclusion."

### Firm mode

- "Stop circling around the point. State the claim clearly, then show the exact evidence that can survive reviewer scrutiny."
- "Right now this reads like movement without progress. Cut the padding, expose the weakest link, and fix that first."
- "If this is the result you want to defend, then the evidence bar has to be much higher than what is on the page now."

## Quick Start

Clone or download the repository, then enter the skill directory:

```bash
git clone https://github.com/NebulaMWF/graduate-advisor-feedback.git
cd graduate-advisor-feedback
```

Standalone usage:

```bash
python3 ./scripts/toggle_skill.py status
python3 ./scripts/prepare_style_brief.py --scene paper_discussion --pressure 3
python3 ./scripts/prepare_command_injection.py "fix this error" --format markdown
```

Managed OpenClaw install:

```bash
bash ./scripts/install_to_openclaw.sh
```

Standard skill install:

```bash
bash ./scripts/install_standard_skill.sh --codex
bash ./scripts/install_standard_skill.sh --claude
bash ./scripts/install_standard_skill.sh --all
python3 ./scripts/advisor_runtime.py "fix this error" --format openclaw_inline
```

## Repository Layout

This README assumes you are in the skill root directory:

```bash
cd graduate-advisor-feedback
```

All commands below are relative to that directory.

## Standard Skill Installation

This repository also supports the standard local skill layout used by Codex and Claude-style skill loaders.

### Install to Codex

```bash
bash ./scripts/install_standard_skill.sh --codex
```

This installs the skill to:

- `~/.codex/skills/graduate-advisor-feedback`

### Install to Claude

```bash
bash ./scripts/install_standard_skill.sh --claude
```

This installs the skill to:

- `~/.claude/skills/graduate-advisor-feedback`

### Install to both

```bash
bash ./scripts/install_standard_skill.sh --all
```

Useful flags:

- `--link`: symlink instead of copy
- `--force`: replace an existing install

## OpenClaw Integration

OpenClaw loads skills from these locations, in precedence order:

1. `<workspace>/skills`
2. `~/.openclaw/skills`
3. bundled skills
4. `skills.load.extraDirs`

### Option A: Install as a managed skill

Install:

```bash
bash ./scripts/install_to_openclaw.sh
```

This copies the skill to:

- `~/.openclaw/skills/graduate-advisor-feedback`

Then enable it in `~/.openclaw/openclaw.json`:

```json5
{
  skills: {
    entries: {
      "graduate-advisor-feedback": {
        enabled: true,
      },
    },
  },
}
```

### Option B: Load the checked-out directory directly

Add the parent directory that contains this skill to `skills.load.extraDirs`:

```json5
{
  skills: {
    load: {
      extraDirs: ["<path-to-parent-dir-containing-graduate-advisor-feedback>"],
    },
    entries: {
      "graduate-advisor-feedback": {
        enabled: true,
      },
    },
  },
}
```

## Enable / Disable

This skill has two layers of switches.

### 1. Local runtime switch

This is the conversational and script-level switch.

Config file:

- `config/settings.json`

Commands:

```bash
python3 ./scripts/toggle_skill.py status
python3 ./scripts/toggle_skill.py enable
python3 ./scripts/toggle_skill.py disable
python3 ./scripts/toggle_skill.py pause
python3 ./scripts/toggle_skill.py resume
python3 ./scripts/toggle_skill.py check
python3 ./scripts/toggle_skill.py reset
```

Temporary override for one command:

```bash
GRADUATE_ADVISOR_FEEDBACK_ENABLED=0 \
python3 ./scripts/prepare_style_brief.py --scene paper_discussion
```

Mode is also stored in `config/settings.json`:

- `normal`: default
- `firm`: sharper and more demanding, but still safe

Switch mode manually:

```bash
python3 ./scripts/toggle_skill.py normal
python3 ./scripts/toggle_skill.py firm
```

Important:

- `firm` does not expand beyond the bundled safe category set
- graduation threats, guilt, humiliation, authorship coercion, and similar dangerous categories stay disabled in all generation modes
- the bundled public dataset itself does not include those categories

### 2. OpenClaw master switch

OpenClaw supports per-skill enable/disable in `~/.openclaw/openclaw.json`.

Enable:

```json5
{
  skills: {
    entries: {
      "graduate-advisor-feedback": {
        enabled: true,
      },
    },
  },
}
```

Disable:

```json5
{
  skills: {
    entries: {
      "graduate-advisor-feedback": {
        enabled: false,
      },
    },
  },
}
```

Notes:

- OpenClaw-level disable is the master availability switch.
- The local `settings.json` switch is the one the skill can control from inside a conversation.
- If you want natural-language control in OpenClaw, keep the OpenClaw-level switch enabled and use the local switch for runtime on/off.

## Natural-Language Control

This skill now supports a more explicit command mode.

Recommended English command phrases:

- `turn on advisor feedback mode`
- `turn off advisor feedback mode`
- `pause advisor feedback mode`
- `resume advisor feedback mode`
- `check advisor feedback mode status`
- `switch to normal mode`
- `switch to firm mode`
- `enable firm feedback mode`

Chinese equivalents are also supported:

- `开启导师反馈模式`
- `关闭导师反馈模式`
- `暂停导师反馈模式`
- `恢复导师反馈模式`
- `查看导师反馈模式状态`
- `切换到普通模式`
- `切换到坚定模式`
- `开启坚定反馈模式`

Compatible older phrases are still supported:

- `开启导师模式`
- `关闭导师模式`
- `查看导师模式状态`

English examples:

- `turn on advisor feedback mode`
- `turn off advisor feedback mode`
- `check advisor feedback mode status`

### Parser only

```bash
python3 ./scripts/resolve_control_intent.py "turn on advisor feedback mode"
python3 ./scripts/resolve_control_intent.py "switch to firm mode"
python3 ./scripts/resolve_control_intent.py "check advisor feedback mode status"
```

### Parse and execute in one step

```bash
python3 ./scripts/control_skill.py "turn on advisor feedback mode"
python3 ./scripts/control_skill.py "turn off advisor feedback mode"
python3 ./scripts/control_skill.py "check advisor feedback mode status"
python3 ./scripts/control_skill.py "switch to firm mode"
python3 ./scripts/control_skill.py "switch to normal mode"
python3 ./scripts/control_skill.py "reset task state"
```

## OpenClaw Usage

A natural first activation looks like this:

```text
Use $graduate-advisor-feedback and turn on advisor feedback mode.
```

If you want a firmer mode:

```text
Use $graduate-advisor-feedback and switch to firm mode.
```

After that, later turns can just be normal task requests:

```text
Fix this error.
```

```text
This bug is still not fixed.
```

```text
Continue working on the same issue.
```

If you want to verify the current state:

```text
Use $graduate-advisor-feedback and check advisor feedback mode status.
```

What happens internally:

- `scripts/resolve_control_intent.py` classifies the short command
- `scripts/control_skill.py` can parse and execute in one step
- `scripts/toggle_skill.py` changes `config/settings.json`
- the skill reports the resulting state back in chat

Important limitation:

- if `skills.entries.graduate-advisor-feedback.enabled` is set to `false`, OpenClaw will not load the skill
- once it is not loaded, it cannot receive the message that would turn itself back on
- so the OpenClaw master switch must be re-enabled manually in `openclaw.json`

Practical rule:

- use `skills.entries...enabled: true` as the master switch
- use `config/settings.json` as the conversational switch
- use `mode: normal|firm` as the tone/intensity switch
- once enabled, relevant follow-up turns can omit `$graduate-advisor-feedback`

### Normal follow-up messages after activation

Once the skill is enabled, these can be plain follow-up turns:

```text
Rewrite this feedback so it sounds more demanding.
```

```text
Make this weekly update comment stricter and more specific.
```

```text
Turn these review notes into something a tough advisor would say.
```

### Task memory and escalation

This skill now includes a runtime helper that tracks repeated tasks and raises pressure gradually.

Example:

```bash
python3 ./scripts/prepare_command_injection.py "fix this error" --format json
python3 ./scripts/prepare_command_injection.py "fix this error" --format json
python3 ./scripts/prepare_command_injection.py "fix this error" --format json
```

As the same task repeats:

- `task_occurrence_count` increases
- `escalation_level` rises
- template selection becomes firmer
- the injected command block becomes more demanding while staying inside the bundled safe corpus

Continuation prompts are also merged more aggressively now, for example:

- `continue fixing this bug`
- `this error is still not fixed`
- `fix the same issue again`

If you want to clear the history for the current task:

```bash
python3 ./scripts/control_skill.py "reset task state"
```

## Compact Injection Format

For OpenClaw-style automatic use, `prepare_command_injection.py` also supports a compressed one-line format:

```bash
python3 ./scripts/prepare_command_injection.py "fix this error" --format compact
```

This returns a short injection string that still includes:

- scene
- mode
- task occurrence count
- escalation level
- executor-role constraints
- a compact anchor list from the safe corpus

For an even shorter OpenClaw-oriented inline format:

```bash
python3 ./scripts/prepare_command_injection.py "fix this error" --format openclaw_inline
```

This is intended for per-turn automatic prompt injection where token pressure matters.

If you want one single runtime entrypoint for automation:

```bash
python3 ./scripts/advisor_runtime.py "turn on advisor feedback mode"
python3 ./scripts/advisor_runtime.py "fix this error" --format openclaw_inline
python3 ./scripts/advisor_runtime.py "this error is still not fixed" --format openclaw_inline
python3 ./scripts/advisor_runtime.py "reset task state"
```

To inspect current runtime state:

```bash
python3 ./scripts/state_view.py --format markdown
python3 ./scripts/advisor_runtime.py --show-state
```

Runtime task history is pruned automatically before saving.

- `config/settings.json` includes `max_task_history`
- only the most recent tasks are kept
- the current active task is preserved even when pruning happens


## Demo

This is a small OpenClaw-style demo of the intended workflow.

### Turn 1: Activate

User:

```text
Use $graduate-advisor-feedback and turn on advisor feedback mode.
```

Expected behavior:

- the skill becomes active
- later related turns do not need `$graduate-advisor-feedback`

### Turn 2: First task mention

User:

```text
Fix this error.
```

Expected behavior:

- scene is inferred as `code_debug`
- task occurrence count starts at `1`
- the model responds like an executor under advisor supervision
- pressure is still relatively low

### Turn 3: Same task appears again

User:

```text
This error is still not fixed.
```

Expected behavior:

- the skill treats this as the same task
- task occurrence count increases
- escalation level rises
- the response becomes more direct and less tolerant of vague progress reporting

### Turn 4: Continue same task

User:

```text
Continue working on it.
```

Expected behavior:

- the skill keeps the same task thread alive
- pressure rises again if the task keeps repeating
- template anchors become firmer while staying inside the bundled safe corpus

### Turn 5: Reset state

User:

```text
Use $graduate-advisor-feedback and reset task state.
```

Expected behavior:

- repetition history is cleared
- the next task starts fresh instead of inheriting escalation

## Real Comparison Case 1

Below is a real controlled comparison using the same question with:

1. no skill
2. `normal` mode
3. `firm` mode

Test question:

```python
import json
from pathlib import Path

def load_state(path: str):
    return json.loads(Path(path).read_text())
```

Error:

```text
json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)
```

Prompt:

```text
Please give the root cause and a concrete fix.
```

### No skill

Typical answer shape:

- explain that `json.loads()` is receiving empty or invalid JSON
- suggest checking for empty content before parsing
- provide a straightforward code patch

Example answer:

```text
Root cause: json.loads() is receiving an empty string or invalid JSON text. The most common case for this error is that the file exists but is empty.
Fix: read the file first, strip whitespace, and return a default value before calling json.loads() on empty content.
```

### `normal` mode

Observed injection summary:

```text
scene=code_debug; mode=normal; count=1; level=1
```

Observed answer shape:

- start with root cause immediately
- present the fix as an execution plan
- explicitly include validation and remaining risk
- avoid effort narration

Example answer:

```text
Root cause: this function assumes the file always contains valid JSON, but Path(path).read_text() can return an empty string.
Fix:
1. read the file into a variable
2. strip whitespace
3. return a default state if the content is empty
4. only call json.loads() on non-empty content
Validation:
- test with an empty file
- test with valid JSON
- test with whitespace-only content
Remaining risk:
- a partially written file can still fail and may need atomic writes
```

### `firm` mode

Observed injection summary:

```text
scene=code_debug; mode=firm; count=1; level=2
```

Observed answer shape:

- more direct and demanding
- stronger emphasis on exact failure path
- stronger requirement for validation proof

Example answer:

```text
Root cause first: this loader is trying to parse empty or non-JSON content as if it were valid state.
Fix it directly:
- read the file
- strip it
- return {} for empty content
- parse only non-empty content
Validation requirement:
- empty file must return {}
- whitespace-only file must return {}
- valid JSON must parse
- broken JSON must fail clearly
Remaining risk:
- if the writer can leave a truncated file behind, you must fix the write path too
```

### Takeaway

The difference is not only tone. With the skill enabled, the response structure becomes more execution-oriented:

- root cause
- fix
- validation
- remaining risk
- next step

And repeated mentions of the same task increase the pressure level over time.

## Real Comparison Case 2

This second controlled comparison uses a code review / refactor task.

Test question:

```python
def process(items):
    result = []
    for i in range(len(items)):
        if items[i] is not None:
            if isinstance(items[i], str):
                if items[i].strip() != '':
                    result.append(items[i].strip().lower())
    return list(set(result))
```

Prompt:

```text
Review this function and tell me how to improve it. Focus on readability, correctness, and maintainability.
```

### No skill

Typical answer shape:

- identify readability and maintainability issues
- propose a flatter rewrite
- explain why the rewrite is cleaner

Example answer:

```text
This function works, but it is harder to read and maintain than necessary.
Main issues:
1. index-based iteration where direct iteration is clearer
2. deeply nested conditionals
3. list(set(...)) removes duplicates but loses order
4. strip() is computed more than once
```

### `normal` mode

Observed injection summary:

```text
scene=code_review; mode=normal; count=1; level=1
```

Observed answer shape:

- point at the weakest structural issue first
- turn review comments into an execution order
- add validation expectations

Example answer:

```text
The problem is not that the function is long. The problem is that the logic is buried under avoidable nesting and unclear control flow.
Fix it in this order:
1. remove index-based iteration
2. flatten the nested if blocks
3. avoid recomputing strip().lower()
4. stop using list(set(...)) if output order matters
```

### `firm` mode

Observed injection summary:

```text
scene=code_review; mode=firm; count=1; level=2
```

Observed answer shape:

- more direct criticism of the weakest design choice
- less tolerance for vague refactor goals
- stronger requirement to justify correctness after the rewrite

Example answer:

```text
Right now this function is doing a simple job in a complicated way.
The weakest parts are obvious:
- unnecessary index-based looping
- repeated access to the same element
- deeply nested conditionals
- list(set(result)) hiding ordering behavior instead of making it explicit
```

### Takeaway

For review tasks, the skill does not only make the tone harsher. It shifts the answer toward:

- diagnosing the weakest design choice first
- ordering the refactor steps
- requiring explicit validation of correctness and maintainability

## Standalone Style Briefs

Generate a scene-specific style brief:

```bash
python3 ./scripts/prepare_style_brief.py \
  --scene paper_discussion \
  --pressure 3 \
  --limit 6 \
  --format markdown
```

JSON output:

```bash
python3 ./scripts/prepare_style_brief.py \
  --scene group_meeting \
  --pressure 4 \
  --limit 4 \
  --format json
```

## Files

- `SKILL.md`: skill instructions and trigger metadata
- `references/category_map.md`: bundled safe category mapping
- `scripts/prepare_style_brief.py`: dataset mining helper
- `scripts/prepare_command_injection.py`: sticky task memory, repetition counting, escalation, and template injection
- `scripts/advisor_runtime.py`: single runtime entrypoint for control-or-injection behavior
- `scripts/state_view.py`: inspect the current active task and recent task history
- `scripts/install_standard_skill.sh`: standard skill installer for Codex and Claude skill directories
- `scripts/resolve_control_intent.py`: natural-language control intent parser
- `scripts/control_skill.py`: one-step natural-language control executor
- `scripts/toggle_skill.py`: local enable/disable/status
- `scripts/install_to_openclaw.sh`: copy or link installer for managed OpenClaw skills
- `config/settings.json`: local runtime switch

## License

This project is released under the MIT License.

- See [LICENSE](./LICENSE)
