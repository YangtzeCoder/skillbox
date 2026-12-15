# Skillbox

可复用的智能体技能集合。

- [file-backup](skills/file-backup/SKILL.md)：约定单个文件备份的目录与命名规则。
- [review-first](skills/review-first/SKILL.md)：每轮在对话中展示完整修改方案，确认后再执行。
- [review-first-doc](skills/review-first-doc/SKILL.md)：维护 Markdown 确认稿及索引，每轮说明变化并附链接，确认后再执行。
- [agent-authoring](skills/agent-authoring/SKILL.md)：指导 Skill、AGENTS.md、CLAUDE.md 等智能体指令文档的编写与审查。

## 安装

可以使用 [`npx skills`](https://github.com/vercel-labs/skills) 安装本仓库中的技能。以下命令会交互式选择安装目标 Agent。

### GitHub（默认）

单独安装某个技能：

```bash
npx skills add YangtzeCoder/skillbox --skill file-backup
npx skills add YangtzeCoder/skillbox --skill review-first
npx skills add YangtzeCoder/skillbox --skill review-first-doc
npx skills add YangtzeCoder/skillbox --skill agent-authoring
```

安装全部技能：

```bash
npx skills add YangtzeCoder/skillbox --skill '*'
```

### CNB

也可以从 CNB 安装：

```bash
npx skills add https://cnb.cool/xiong/skillbox.git --skill file-backup
npx skills add https://cnb.cool/xiong/skillbox.git --skill review-first
npx skills add https://cnb.cool/xiong/skillbox.git --skill review-first-doc
npx skills add https://cnb.cool/xiong/skillbox.git --skill agent-authoring
```

安装全部技能：

```bash
npx skills add https://cnb.cool/xiong/skillbox.git --skill '*'
```

### 更新通过 `npx skills` 安装的技能

更新已安装的技能（包括从 GitHub 或 CNB 安装的技能）：

```bash
npx skills update
```

### 手动安装

将对应的提示发给 Agent 即可。

```text
请从 https://cnb.cool/xiong/skillbox.git 安装技能 file-backup。
```

```text
请从 https://cnb.cool/xiong/skillbox.git 安装技能 review-first。
```

```text
请从 https://cnb.cool/xiong/skillbox.git 安装技能 review-first-doc。
```

```text
请从 https://cnb.cool/xiong/skillbox.git 安装技能 agent-authoring。
```

```text
请从 https://cnb.cool/xiong/skillbox.git 安装全部技能。
```
