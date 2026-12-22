# Issue tracker: GitHub

本仓库的 Issue 与规格说明（spec）统一存放在 GitHub Issues 中，所有操作通过 `gh` CLI 完成。

## 操作约定

- **创建 Issue**：`gh issue create --title "..." --body "..."`。多行正文使用 heredoc。
- **查看 Issue**：`gh issue view <number> --json number,title,body,labels,comments`。
- **列出 Issue**：`gh issue list --state open --json number,title,body,labels,comments --jq '[.[] | {number, title, body, labels: [.labels[].name], comments: [.comments[].body]}]'`，按需添加 `--label` 和 `--state` 过滤条件。
- **设为子 Issue（sub-issue）**：`gh issue create --parent <parent> ...`，或事后执行 `gh issue edit <parent> --add-sub-issue <child>`（需 `gh` 2.94+）。旧版 `gh` 使用 `gh api --method POST repos/<owner>/<repo>/issues/<parent>/sub_issues -F sub_issue_id=<child-db-id>`（数据库 ID，获取方式见下方**阻塞关系**）。若不可用，则在子 Issue 正文顶部写 `Part of #<parent>`。
- **阻塞关系（Blocking）**：优先使用 GitHub 原生 Issue 依赖。通过 `gh issue create --blocked-by <n>,<n> ...` 或 `gh issue edit <child> --add-blocked-by <blocker>` 添加（需 `gh` 2.94+）。旧版 `gh` 使用 `gh api --method POST repos/<owner>/<repo>/issues/<child>/dependencies/blocked_by -F issue_id=<blocker-db-id>`，其中 `<blocker-db-id>` 为阻塞 Issue 的数字**数据库 ID**（通过 `gh api repos/<owner>/<repo>/issues/<n> --jq .id` 获取，*不要*用 `#number` 或 `node_id`）。若原生依赖不可用，回退到在子 Issue 正文顶部写 `Blocked by: #<n>, #<n>`。当所有阻塞项均关闭时，该工单解除阻塞。
- **统计未关闭的阻塞项数量**：`gh api repos/<owner>/<repo>/issues/<n> --jq .issue_dependencies_summary.blocked_by`（仅统计 open 状态；为 `0` 表示可开始）。`gh issue view <n> --json blockedBy` 会包含已关闭的阻塞项，需过滤：`--jq '[.blockedBy.nodes[] | select(.state == "OPEN")] | length'`。
- **评论 Issue**：`gh issue comment <number> --body "..."`
- **添加 / 移除标签**：`gh issue edit <number> --add-label "..."` / `--remove-label "..."`
- **关闭 Issue**：先用 `gh issue comment <number> --body "..."` 发布关闭说明，再执行 `gh issue close <number>`（对已关闭的 Issue 执行 `gh issue close --comment` 会丢弃评论且仍返回退出码 0）。

仓库地址默认从 `git remote -v` 推断，`gh` 在仓库目录内会自动识别。

仅向用户自己的仓库提交 Issue，切勿提交到 `mattpocock/skills`（除非用户拥有该仓库）。在 fork 仓库中 `gh` 可能默认指向 upstream，因此每次会话首次执行 `gh issue create` 前，先运行 `gh repo view --json nameWithOwner` 确认目标仓库；若不是用户自己的仓库，先向用户确认再继续。

## 将 PR 作为分诊入口

**PRs as a request surface: no.** _（若本仓库将外部 PR 视作需求提交入口，将其改为 `yes`；`/triage` 会读取该标志。）_

当设置为 `yes` 时，PR 与 Issue 共用同一套标签和状态，使用对应的 `gh pr` 命令：

- **查看 PR**：先 `gh pr view <number>`，再 `gh pr view <number> --comments`（非 TTY 环境下 `--comments` 只输出评论、不输出正文），用 `gh pr diff <number>` 查看 diff。
- **列出待分诊的外部 PR**：`gh api --paginate 'repos/{owner}/{repo}/pulls?state=open' --jq '.[] | select(.author_association | IN("OWNER","MEMBER","COLLABORATOR") | not) | {number, title, author: .user.login, author_association, labels: [.labels[].name]}'`。
- **评论 / 打标 / 关闭**：`gh pr comment`、`gh pr edit --add-label`/`--remove-label`、`gh pr close`。

GitHub 的 Issue 与 PR 共用编号空间，遇到裸编号（如 `#42`）时先尝试 `gh pr view 42`，失败再回退到 `gh issue view 42`。

## 当技能要求“publish to the issue tracker”时

创建一个 GitHub Issue。

## 当技能要求“fetch the relevant ticket”时

按上文**查看 Issue** 的方式读取。

## Wayfinding 操作

供 `/wayfinder` 使用。**map** 是单个主 Issue，**child** 是挂在其下的子 Issue 工单。

- **Map**：带 `wayfinder:map` 标签的单个 Issue，正文记录 Notes / Decisions-so-far / Fog：`gh issue create --label wayfinder:map`。
- **子工单（Child ticket）**：作为 GitHub sub-issue 关联到 map（见上文**设为子 Issue**）。若未启用 sub-issue，将子工单加入 map 正文的任务列表，并在子工单正文顶部写 `Part of #<map>`。标签格式为 `wayfinder:<type>`（`research`/`prototype`/`grilling`/`task`）。认领后指派给负责开发者。
- **阻塞关系**：同上文**操作约定 → 阻塞关系**。
- **前沿查询（Frontier query）**：按 map 顺序列出未指派且无未关闭阻塞项的 open 子 Issue，取第一个：`gh api --paginate repos/{owner}/{repo}/issues/<map>/sub_issues --jq '.[] | select(.state == "open" and (.assignees | length) == 0 and .issue_dependencies_summary.blocked_by == 0) | "#\(.number) \(.title)"'`。若未启用 sub-issue，改为读取 map 正文的任务列表，过滤掉已有指派人或 `Blocked by` 行中含未关闭 Issue 的条目。
- **认领（Claim）**：`gh issue edit <n> --add-assignee @me`（作为会话中的首次写操作）。
- **解决（Resolve）**：执行 `gh issue comment <n> --body "<answer>"`，再 `gh issue close <n>`，最后在 map 的 `## Decisions so far` 标题下补充上下文指针（要点 + 链接）。
