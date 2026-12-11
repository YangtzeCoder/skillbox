---
name: file-backup
description: 备份项目中的单个文件，并定位或恢复已有备份。当用户要求备份单文件、修改文件前留存副本，或查找、恢复历史备份时使用。
---

# 文件备份

## 备份目录

按以下优先级确定 `<backup-dir>`：

1. **本次指定**：用户本次明确指定目录时，直接使用该目录（临时指定不修改 `AGENTS.md`）。
2. **已有配置**：否则，使用适用的 `AGENTS.md` 中的备份目录配置，不再重复询问。
3. **首次配置**：若无备份目录配置，询问用户并给出默认选项 `backup/`（相对项目根目录），等待确认后再使用。

更新 `AGENTS.md` 的规则：
- 仅在首次确认默认目录，或用户明确要求更改项目的备份目录配置时，写入项目根目录的 `AGENTS.md`（不存在则创建）。
- 仅新增或更新备份目录配置，保留其他内容，避免重复记录；更换目录时不自动迁移已有备份。

## 执行备份

默认使用 `python`（不可用时改用 `python3`）调用 [scripts/backup.py](scripts/backup.py)。正常执行无需读取源码；仅在脚本报错或需核对边界细节时读取。

```text
python "<skill-dir>/scripts/backup.py" --project-root "<project-root>" --backup-dir "<backup-dir>" --source "src/config.yaml" --description "modify-config" --tag configuration --tag backend
```

- `<skill-dir>` 为本技能所在目录；`--project-root` 使用项目根目录的绝对路径。
- `--backup-dir` 与 `--source` 均可传绝对路径或相对项目根目录的路径；`--source` 必须是项目内的单个文件。
- `--description` 必填（描述本次操作目的），`--tag` 可省略且可重复（标记类别或模块）。两者均须为非空小写 ASCII kebab-case（`[a-z0-9]+(?:-[a-z0-9]+)*`，勿传中文、大写、空格或 `--`/`+`）。
- 退出码为 `0` 时仅输出实际备份路径；脚本以独占模式写入，不会覆盖同名备份。

## 备份路径与查找

备份文件固定存放于：

```text
<backup-dir>/files/<source-relative-path>/<YYYYMMDD-HHmmss>--<description>[+<tag>...]<ext>
```

排查问题、查找或恢复历史备份时，直接列出 `<backup-dir>/files/<source-relative-path>/`，按时间戳、描述或标签定位文件。
