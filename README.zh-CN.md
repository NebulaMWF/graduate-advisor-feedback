# Graduate Advisor Feedback

[English](./README.md)

## Skill 介绍

这个 skill 面向“导师下命令、模型执行”的工作流，目标是在不过界的前提下，让用户保持导师角色，让模型保持执行者角色。

典型用途包括：

- 让“导师指挥模式”在多轮对话里持续生效
- 识别同一任务是否反复出现，并逐步提高压力
- 根据场景从安全语料中选择合适模板注入模型行为
- 让模型更像在导师监督下执行任务，而不是单纯生成导师口吻反馈

## 免责声明

本 skill 中的数据样本主要来自公开互联网材料与整理后的示例文本，仅用于提升 AI 在学术反馈场景中的效率。

- 数据不针对任何特定真实个人、导师、实验室、学校或机构
- 不代表对羞辱、威胁、操控、道德绑架或其他不当行为的认可
- 仅用于学术反馈风格研究、提示工程实验和效率提升
- 如需公开使用，应结合你自己的场景继续做边界控制

## OpenClaw 下的默认行为

当这个 skill 在 OpenClaw 中已加载且本地运行开关处于开启状态时，它会对后续相关的导师反馈请求默认生效。

- 不需要在每一轮都重复写 `$graduate-advisor-feedback`
- 通过自然语言“开启”一次之后，可以一直保持默认启用，直到你再次关闭或暂停
- 如果你希望保留这种行为，请保持 OpenClaw 总开关为开启状态
- 一旦开启，后面相关需求直接正常说就可以
- 不需要每一轮都再加“按导师反馈模式”“使用导师反馈模式”这类提示语，只要上下文还是在做导师反馈就会继续按这个 skill 处理

## 公开数据集说明

当前打包在 `assets/graduate_advisor_quotes_dataset_v3.json` 中的公开版数据集，只包含经过安全审查的反馈类别。

- 当前数据集不包含毕业威胁、羞辱、道德绑架、署名施压、同辈羞辱等高风险类别
- 因此当前公开 skill 自带的数据文件只服务于学术反馈风格建模
- 这样做是为了保证仓库适合公开发布，也保证 skill 的定位仍然是“反馈工具”，而不是“压迫模板库”

`graduate-advisor-feedback` 是一个自包含的 AgentSkills / OpenClaw 兼容 skill。

它用于生成严格但不过界的研究生导师式反馈，适合论文讨论、组会推进、实验复盘、写作修改和 deadline 管理，并且只使用当前公开版中保留的安全类别。

内置资源：

- `assets/graduate_advisor_quotes_dataset_v3.json`
- `config/settings.json`
- `scripts/*.py`

## 模板示例

这个 skill 不会机械复读数据集里的原句，但下面这些模板能代表它当前优化的输出形态。

### normal 模式

- “问题不在于你写得少，而在于这里的核心结论还没有被现有证据真正支撑起来。”
- “不要再汇报投入了，直接告诉我这周推进了什么、卡在哪里、下一步具体做什么。”
- “这版还不能交。先把动机、方法和结论之间的逻辑缺口补上。”

### firm 模式

- “不要再绕了。先把 claim 说清楚，再给出能经得住 reviewer 追问的证据。”
- “你现在这版更像是在制造推进感，而不是形成实质进展。先把最薄弱的一环拆出来解决。”
- “如果你想拿这个结果去说服别人，那现在的证据强度还远远不够。”

## 快速开始

克隆或下载仓库后，进入 skill 目录：

```bash
git clone https://github.com/NebulaMWF/graduate-advisor-feedback.git
cd graduate-advisor-feedback
```

独立使用：

```bash
python3 ./scripts/toggle_skill.py status
python3 ./scripts/prepare_style_brief.py --scene paper_discussion --pressure 3
python3 ./scripts/prepare_command_injection.py "修复这段报错" --format markdown
```

安装到 OpenClaw：

```bash
bash ./scripts/install_to_openclaw.sh
```

按标准 skill 方式安装：

```bash
bash ./scripts/install_standard_skill.sh --codex
bash ./scripts/install_standard_skill.sh --claude
bash ./scripts/install_standard_skill.sh --all
python3 ./scripts/advisor_runtime.py "修复这段报错" --format openclaw_inline
```

## 目录约定

本说明默认你已经在 skill 根目录下：

```bash
cd graduate-advisor-feedback
```

下面所有命令都基于当前目录的相对路径。

## 标准 Skill 安装

这个仓库也支持 `Codex` / `Claude` 常见的本地 skill 安装方式。

### 安装到 Codex

```bash
bash ./scripts/install_standard_skill.sh --codex
```

安装位置：

- `~/.codex/skills/graduate-advisor-feedback`

### 安装到 Claude

```bash
bash ./scripts/install_standard_skill.sh --claude
```

安装位置：

- `~/.claude/skills/graduate-advisor-feedback`

### 同时安装到两边

```bash
bash ./scripts/install_standard_skill.sh --all
```

常用参数：

- `--link`：使用软链接而不是复制
- `--force`：覆盖已存在的安装

## 接入 OpenClaw

OpenClaw 按如下优先级加载 skills：

1. `<workspace>/skills`
2. `~/.openclaw/skills`
3. bundled skills
4. `skills.load.extraDirs`

### 方案 A：安装为 managed skill

执行：

```bash
bash ./scripts/install_to_openclaw.sh
```

会复制到：

- `~/.openclaw/skills/graduate-advisor-feedback`

然后在 `~/.openclaw/openclaw.json` 中启用：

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

### 方案 B：直接加载当前仓库目录

把包含该 skill 的父目录加入 `skills.load.extraDirs`：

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

## 开关机制

这个 skill 现在有两层开关。

### 1. 本地运行开关

这是 skill 自己能在会话里控制的开关。

配置文件：

- `config/settings.json`

命令：

```bash
python3 ./scripts/toggle_skill.py status
python3 ./scripts/toggle_skill.py enable
python3 ./scripts/toggle_skill.py disable
python3 ./scripts/toggle_skill.py pause
python3 ./scripts/toggle_skill.py resume
python3 ./scripts/toggle_skill.py check
python3 ./scripts/toggle_skill.py reset
```

单次临时覆盖：

```bash
GRADUATE_ADVISOR_FEEDBACK_ENABLED=0 \
python3 ./scripts/prepare_style_brief.py --scene paper_discussion
```

`config/settings.json` 里还包含模式字段：

- `normal`：默认模式
- `firm`：更坚定、更强势，但仍然只使用安全类别

手动切换模式：

```bash
python3 ./scripts/toggle_skill.py normal
python3 ./scripts/toggle_skill.py firm
```

重要说明：

- `firm` 不会解锁危险类别
- 毕业威胁、道德绑架、羞辱、署名施压等内容在所有生成模式下都保持禁用
- 并且当前公开版打包数据文件中本身就不包含这些类别

### 2. OpenClaw 总开关

OpenClaw 支持在 `~/.openclaw/openclaw.json` 中对 skill 做总启停控制。

启用：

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

禁用：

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

注意：

- OpenClaw 这一层是总开关
- `config/settings.json` 是 skill 自己能在对话中切换的运行开关
- 如果你希望在 OpenClaw 里用自然语言控制开关，请保持 OpenClaw 总开关为开启状态

## 自然语言控制

这个 skill 现在支持更明确的“命令模式”。

推荐的中文短句：

- `开启导师反馈模式`
- `关闭导师反馈模式`
- `暂停导师反馈模式`
- `恢复导师反馈模式`
- `查看导师反馈模式状态`
- `切换到普通模式`
- `切换到坚定模式`
- `开启坚定反馈模式`

兼容旧说法：

- `开启导师模式`
- `关闭导师模式`
- `查看导师模式状态`

英文也支持：

- `turn on advisor feedback mode`
- `turn off advisor feedback mode`
- `check advisor feedback mode status`

### 只解析，不执行

```bash
python3 ./scripts/resolve_control_intent.py "开启导师反馈模式"
python3 ./scripts/resolve_control_intent.py "关闭这个技能"
python3 ./scripts/resolve_control_intent.py "check advisor feedback mode status"
```

### 一步解析并执行

```bash
python3 ./scripts/control_skill.py "开启导师反馈模式"
python3 ./scripts/control_skill.py "关闭导师反馈模式"
python3 ./scripts/control_skill.py "查看导师反馈模式状态"
python3 ./scripts/control_skill.py "切换到坚定模式"
python3 ./scripts/control_skill.py "切换到普通模式"
python3 ./scripts/control_skill.py "重置任务状态"
```

## 在 OpenClaw 中使用

第一次开启时，更自然的写法是：

```text
Use $graduate-advisor-feedback and 开启导师反馈模式。
```

如果你想切到更坚定的模式，也可以这样：

```text
Use $graduate-advisor-feedback and 切换到坚定模式。
```

开启之后，后续相关对话可以直接正常说：

```text
修复这段报错。
```

```text
这个 bug 还没修好。
```

```text
继续处理同一个问题。
```

如果你想确认当前状态，再写：

```text
Use $graduate-advisor-feedback and 查看导师反馈模式状态。
```

内部流程是：

- `scripts/resolve_control_intent.py` 解析短句意图
- `scripts/control_skill.py` 可一步执行
- `scripts/toggle_skill.py` 修改 `config/settings.json`
- skill 把结果反馈回对话

重要限制：

- 如果 `skills.entries.graduate-advisor-feedback.enabled` 被设为 `false`，OpenClaw 将不会加载这个 skill
- skill 一旦没有被加载，就不能在会话里“自己把自己打开”
- 所以 OpenClaw 总开关如果关了，只能手动在 `openclaw.json` 中重新开启

建议的使用方式：

- 用 `skills.entries...enabled: true` 作为总开关
- 用 `config/settings.json` 作为对话内开关
- 用 `mode: normal|firm` 作为语气强度开关
- 一旦启用，后续相关对话可以不再重复写 `$graduate-advisor-feedback`

### 开启后的普通后续消息示例

在已经开启这个 skill 后，下面这些都可以直接作为普通相关对话：

```text
把这段导师反馈改得更严厉一点。
```

```text
把这份周报意见改得更具体、更有推进感。
```

```text
把这些 review comments 改成更像导师会说的话。
```

### 任务记忆与渐进加压

这个 skill 现在增加了运行时辅助脚本，用来记录同一任务是否反复出现，并逐步提高压力。

例如：

```bash
python3 ./scripts/prepare_command_injection.py "修复这段报错" --format json
python3 ./scripts/prepare_command_injection.py "修复这段报错" --format json
python3 ./scripts/prepare_command_injection.py "修复这段报错" --format json
```

随着同一任务重复出现：

- `task_occurrence_count` 会增加
- `escalation_level` 会上升
- 选中的模板会更坚定、更有推进感
- 注入给模型的“导师命令块”也会更强，但仍然只使用公开安全语料

现在对于这类续接说法，也会更积极地归并为同一任务：

- `继续修这个 bug`
- `这个报错还没好`
- `把同一个问题继续修掉`

如果你想清空当前任务的升级历史，可以执行：

```bash
python3 ./scripts/control_skill.py "重置任务状态"
```

## 紧凑注入格式

为了更适合 OpenClaw 每轮自动使用，`prepare_command_injection.py` 现在还支持更短的单行输出：

```bash
python3 ./scripts/prepare_command_injection.py "修复这段报错" --format compact
```

这个格式会压缩保留：

- 场景
- 当前模式
- 当前任务出现次数
- 当前升级等级
- 执行者角色约束
- 来自安全语料的紧凑模板锚点

如果你希望再短一点，还可以使用更适合 OpenClaw 的内联格式：

```bash
python3 ./scripts/prepare_command_injection.py "修复这段报错" --format openclaw_inline
```

这个格式更适合每轮自动 prompt 注入时节省 token。

如果你希望把“控制命令”和“任务注入”统一成一个入口，也可以直接使用：

```bash
python3 ./scripts/advisor_runtime.py "开启导师反馈模式"
python3 ./scripts/advisor_runtime.py "修复这段报错" --format openclaw_inline
python3 ./scripts/advisor_runtime.py "这个报错还没好" --format openclaw_inline
python3 ./scripts/advisor_runtime.py "重置任务状态"
```

如果你想查看当前运行状态，也可以使用：

```bash
python3 ./scripts/state_view.py --format markdown
python3 ./scripts/advisor_runtime.py --show-state
```

运行时任务历史在保存前会自动裁剪。

- `config/settings.json` 中包含 `max_task_history`
- 只保留最近的任务
- 当前活跃任务在裁剪时会被优先保留

## Demo

下面给一个更接近 OpenClaw 实际使用方式的小示例。

### 第 1 轮：开启

用户：

```text
Use $graduate-advisor-feedback and 开启导师反馈模式。
```

预期行为：

- skill 被激活
- 后续相关对话不需要重复写 `$graduate-advisor-feedback`

### 第 2 轮：第一次提任务

用户：

```text
修复这段报错。
```

预期行为：

- 场景被识别为 `code_debug`
- 任务出现次数记为 `1`
- 模型以“执行者”身份响应
- 压力等级相对较低

### 第 3 轮：同一任务再次出现

用户：

```text
这个报错还没好。
```

预期行为：

- skill 尽量把它归并为同一任务
- `task_occurrence_count` 上升
- `escalation_level` 提升
- 回复会更直接，更少容忍模糊进展汇报

### 第 4 轮：继续处理同一任务

用户：

```text
继续修这个 bug。
```

预期行为：

- 同一任务继续保持
- 如果还在重复，压力会继续上升
- 选到的模板会更坚定，但仍然只来自公开安全语料

### 第 5 轮：重置状态

用户：

```text
Use $graduate-advisor-feedback and 重置任务状态。
```

预期行为：

- 当前任务的升级历史被清空
- 下一次任务从新的状态开始，不继承之前的压力等级

## 真实对比案例 1

下面是一组真实受控对比，针对同一个问题分别测试：

1. 不开 skill
2. 开 `normal`
3. 开 `firm`

测试代码：

```python
import json
from pathlib import Path

def load_state(path: str):
    return json.loads(Path(path).read_text())
```

报错：

```text
json.decoder.JSONDecodeError: Expecting value: line 1 column 1 (char 0)
```

用户问题：

```text
Please give the root cause and a concrete fix.
```

### 不开 skill

典型回答形态：

- 解释 `json.loads()` 收到了空字符串或非法 JSON
- 建议先检查空内容
- 给出一个直接的修复 patch

示例回答：

```text
Root cause: json.loads() is receiving an empty string or invalid JSON text. The most common case for this error is that the file exists but is empty.
Fix: read the file first, strip whitespace, and return a default value before calling json.loads() on empty content.
```

### `normal` 模式

实际注入摘要：

```text
scene=code_debug; mode=normal; count=1; level=1
```

回答形态会变成：

- 先直接给 root cause
- 再给修复动作
- 再给 validation
- 再给 remaining risk
- 避免“我做了什么努力”的叙述

示例回答：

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

### `firm` 模式

实际注入摘要：

```text
scene=code_debug; mode=firm; count=1; level=2
```

回答形态会进一步变成：

- 更直接
- 更强调准确定位失败路径
- 更强调验证必须闭环

示例回答：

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

### 结论

差异不只是语气。

开启 skill 后，回答会明显更像“执行汇报”：

- root cause
- fix
- validation
- remaining risk
- next step

并且同一个任务反复出现时，压力等级会逐步上升。

## 真实对比案例 2

第二个对比案例换成代码 review / 重构场景。

测试代码：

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

用户问题：

```text
Review this function and tell me how to improve it. Focus on readability, correctness, and maintainability.
```

### 不开 skill

典型回答形态：

- 指出可读性和可维护性问题
- 给出一个更平的重构建议
- 解释为什么重构后更清晰

示例回答：

```text
This function works, but it is harder to read and maintain than necessary.
Main issues:
1. index-based iteration where direct iteration is clearer
2. deeply nested conditionals
3. list(set(...)) removes duplicates but loses order
4. strip() is computed more than once
```

### `normal` 模式

实际注入摘要：

```text
scene=code_review; mode=normal; count=1; level=1
```

回答形态会变成：

- 先指出最弱的结构问题
- 再把 review 建议变成一个执行顺序
- 再补验证要求

示例回答：

```text
The problem is not that the function is long. The problem is that the logic is buried under avoidable nesting and unclear control flow.
Fix it in this order:
1. remove index-based iteration
2. flatten the nested if blocks
3. avoid recomputing strip().lower()
4. stop using list(set(...)) if output order matters
```

### `firm` 模式

实际注入摘要：

```text
scene=code_review; mode=firm; count=1; level=2
```

回答形态会进一步变成：

- 更直接指出最弱设计点
- 更少容忍模糊的重构目标
- 更强调你必须证明重构之后的正确性

示例回答：

```text
Right now this function is doing a simple job in a complicated way.
The weakest parts are obvious:
- unnecessary index-based looping
- repeated access to the same element
- deeply nested conditionals
- list(set(result)) hiding ordering behavior instead of making it explicit
```

### 结论

在 review 场景下，这个 skill 带来的变化不只是“更凶一点”，而是会把回答重心推向：

- 先指出最弱设计点
- 再明确重构顺序
- 再要求显式验证可读性、正确性和可维护性

## 独立生成风格 brief

生成某个场景的风格 brief：

```bash
python3 ./scripts/prepare_style_brief.py \
  --scene paper_discussion \
  --pressure 3 \
  --limit 6 \
  --format markdown
```

输出 JSON：

```bash
python3 ./scripts/prepare_style_brief.py \
  --scene group_meeting \
  --pressure 4 \
  --limit 4 \
  --format json
```


## 文件说明

- `SKILL.md`：skill 主说明和触发规则
- `references/category_map.md`：安全类别与屏蔽类别映射
- `scripts/prepare_style_brief.py`：语料挖掘与风格 brief 生成
- `scripts/prepare_command_injection.py`：任务记忆、重复计数、渐进加压和模板注入
- `scripts/advisor_runtime.py`：单一运行入口，自动处理控制命令或任务注入
- `scripts/state_view.py`：查看当前活跃任务和最近任务历史
- `scripts/install_standard_skill.sh`：安装到 Codex / Claude 标准 skill 目录
- `scripts/resolve_control_intent.py`：自然语言控制意图解析
- `scripts/control_skill.py`：一步式自然语言控制执行器
- `scripts/toggle_skill.py`：本地 enable/disable/status
- `scripts/install_to_openclaw.sh`：复制或链接到 OpenClaw
- `config/settings.json`：本地运行开关


## License

本项目采用 MIT License。

- 见 [LICENSE](./LICENSE)
