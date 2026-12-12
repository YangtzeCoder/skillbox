# 仓库贡献指南

## 项目结构与模块组织

本仓库用于维护可复用的智能体技能。可发布技能位于 `skills/<skill-name>/`，项目专用 Codex 技能位于 `.agents/skills/<skill-name>/`：

- `skills/file-backup/`：规定单个文件备份的存储路径与命名规则。
- `skills/review-first/`：当用户要求修改前审核时，先提供 Markdown 草稿，获得明确确认后再修改。
- `skills/authoring-skills/`：指导 Agent Skill 的创建、修改与优化。

## 协作与修改规范

- **修改单个 Skill 时隔离上下文**：当用户针对某一个 skill 提出修改意见或任务时，只读取该目标 skill 目录下的文件；除非用户明确要求，不要读取仓库中其他 skill 的 `SKILL.md` 或相关文件，避免不同 skill 的指令之间互相干扰。
