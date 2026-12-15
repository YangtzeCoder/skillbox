---
name: file-backup
description: 用于备份项目中的单个文件、在修改前保留副本，以及查找或恢复该文件的历史备份。
---

# 文件备份

## 确定备份目录

按以下优先级确定 `<backup-dir>`：

1. 用户本次明确指定的目录。
2. 适用的 `AGENTS.md` 中配置的备份目录。
3. 若均未指定，询问用户，推荐项目根目录下的 `backup/`，确认后使用。

仅在用户首次确认使用默认目录或明确要求更改备份目录配置时，更新项目根目录的 `AGENTS.md`（不存在则创建）。仅新增或更新备份目录配置，保留其他内容，避免重复记录。

临时指定目录不修改配置，更换目录不自动迁移已有备份。

## 通用规则

使用 Python 3.7+ 调用 [scripts/backup.py](scripts/backup.py)。

- `<skill-dir>` 为本技能所在目录。
- `--project-root` 使用项目根目录的绝对路径。
- `--backup-dir` 和 `--source` 可使用绝对路径或相对项目根目录的路径。
- `--source` 指向要备份、查找历史版本或恢复的单个文件。遇到符号链接时，操作实际目标并保留链接。实际目标必须位于项目内，且不得位于当前备份目录的 `files/` 下。
- 备份和恢复均尽可能保留原文件的权限和修改时间。
- 仅在脚本退出码为 `0` 时报告成功。失败时先排查原因，解决后按对应操作的规则重试。无法解决时停止操作并告知用户。

## 创建备份

若备份是修改的前置条件，备份成功后才能修改源文件。

```sh
python3 "<skill-dir>/scripts/backup.py" backup --project-root "<project-root>" --backup-dir "<backup-dir>" --source "src/config.yaml" --description "modify-config" --tag configuration --tag backend
```

用必填的 `--description` 描述操作目的。可选的 `--tag` 用于标记类别或模块，可重复传入。两者均须匹配小写 ASCII kebab-case（`[a-z0-9]+(?:-[a-z0-9]+)*`）。

备份目录所在的文件系统须支持硬链接。同名时脚本自动重试，不覆盖已有备份。成功后脚本输出实际备份路径，格式如下：

```text
<backup-dir>/files/<source-relative-path>/<YYYYMMDD-HHmmss>--<description>[+<tag>...]<ext>
```

## 查找备份

```sh
python3 "<skill-dir>/scripts/backup.py" list --project-root "<project-root>" --backup-dir "<backup-dir>" --source "src/config.yaml"
```

脚本按文件名中的时间戳从新到旧列出备份路径。根据用户指定的时间、描述或标签筛选并展示结果。没有匹配项时告知用户。仅要求查找时，不执行恢复。

## 恢复备份

### 选择版本

以文件名中的时间戳判断备份时间。恢复前自动创建的 `before-restore` 备份也参与版本选择。

- 未指定版本时，直接运行下方命令恢复最新备份。若最新时间戳并列，脚本会停止并列出候选版本，请用户选择。
- 用户指定版本时，先用 `list` 查找。若有多个匹配项，请用户选择。
- 没有匹配项时，告知用户并停止。

### 执行恢复

恢复指定版本时，在以下命令末尾追加 `--version "<完整备份文件名>"`，不含目录路径。

```sh
python3 "<skill-dir>/scripts/backup.py" restore --project-root "<project-root>" --backup-dir "<backup-dir>" --source "src/config.yaml"
```

脚本选定版本后，先在 `Selected:` 行输出备份文件名，再执行以下操作：

1. 若目标文件存在，先创建描述为 `before-restore` 的备份。备份失败则停止恢复。
2. 若目标文件不存在，按需创建父目录。
3. 复制完成后原子替换目标文件，保留历史备份。

选定版本后若恢复失败，重试时用 `--version` 指定原先 `Selected:` 行中的文件名，避免新建的恢复前备份被选为最新版本。

恢复成功后，告知用户恢复的版本、目标路径及恢复前创建的备份路径（如有）。
