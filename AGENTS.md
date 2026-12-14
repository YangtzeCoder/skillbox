# 仓库贡献指南

## 项目结构与模块组织

本仓库用于维护可复用的智能体技能。可发布技能位于 `skills/<skill-name>/`，项目专用 Codex 技能位于 `.agents/skills/<skill-name>/`：

- `skills/file-backup/`：规定单个文件备份的存储路径与命名规则。
- `skills/review-first/`：每轮在对话中展示完整修改方案，确认后再执行。
- `skills/review-first-doc/`：维护 Markdown 确认稿及索引，每轮说明变化并附链接，确认后再执行。
- `skills/authoring-skills/`：指导 Agent Skill 的创建、修改与优化。

## 协作与修改规范

- **遵循 Skill 编写规范**：每次执行任务前，必须先读取 [authoring-skills](skills/authoring-skills/SKILL.md)，并在任务中应用其相关规则。
- **修改单个 Skill 时隔离上下文**：除 `authoring-skills` 及其按需引用的文件外，只读取目标 Skill 目录下的文件。除非用户明确要求，不读取其他 Skill 的 `SKILL.md` 或相关文件，避免不同 Skill 的指令互相干扰。
