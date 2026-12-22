# 仓库贡献指南

## 项目结构与模块组织

本仓库用于维护可复用的智能体技能。每个技能存放在 `skills/<skill-name>/` 目录下。

- `skills/file-backup/`：规定单个文件备份的存储路径与命名规则。
- `skills/review-first/`：每轮在对话中展示完整修改方案，确认后再执行。
- `skills/review-first-doc/`：维护 Markdown 确认稿及索引，每轮说明变化并附链接，确认后再执行。
- `skills/agent-authoring/`：指导 Skill、AGENTS.md、CLAUDE.md 等智能体指令文档的编写与审查。

## 协作与修改规范

- **遵循指令编写规范**：每次执行任务前，必须先读取 [agent-authoring](skills/agent-authoring/SKILL.md)，在任务中应用相关规则，并在交付前按这些规则复核本次改动。
- **修改单个 Skill 时隔离上下文**：除 `agent-authoring` 及其按需引用的文件外，只读取目标 Skill 目录下的文件。除非用户明确要求，不读取其他 Skill 的 `SKILL.md` 或相关文件，避免不同 Skill 的指令互相干扰。

## Agent skills

### Issue tracker

本仓库使用 GitHub Issues（`YangtzeCoder/skillbox`，通过 `gh` CLI 操作）跟踪 Issue 与规格说明。详见 `docs/agents/issue-tracker.md`。

### Triage labels

使用 5 个默认分诊标签：`needs-triage`、`needs-info`、`ready-for-agent`、`ready-for-human`、`wontfix`。详见 `docs/agents/triage-labels.md`。

### Domain docs

采用单上下文（single-context）布局：根目录 `GLOSSARY.md` 与 `docs/adr/`。详见 `docs/agents/domain.md`。
