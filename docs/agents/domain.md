# Domain Docs

本文件规定工程技能在探索代码库时如何读取和使用领域文档。本仓库采用**单上下文（single-context）**布局。

## 探索代码前先读这些文件

- 根目录的 **`GLOSSARY.md`**；若根目录存在 **`GLOSSARY-MAP.md`**，则按其索引读取与当前主题相关的各上下文 `GLOSSARY.md`。
- **`docs/adr/`**：读取与即将改动区域相关的架构决策记录（ADR）。在多上下文仓库中，还需检查 `src/<context>/docs/adr/`。

如果上述文件或目录尚不存在，**静默跳过并继续**，不要提示缺失，也不要建议预先创建。当术语或决策真正落定后，`/domain-modeling` 技能（经由 `/grill-with-docs` 或 `/improve-codebase-architecture` 触发）会按需创建它们。

## 文件结构

单上下文仓库（本仓库采用）：

```text
/
├── GLOSSARY.md
├── docs/adr/
│   ├── 0001-example-decision.md
│   └── 0002-another-decision.md
└── skills/
```

多上下文仓库（根目录存在 `GLOSSARY-MAP.md` 时）：

```text
/
├── GLOSSARY-MAP.md
├── docs/adr/                          ← 系统级决策
└── src/
    ├── ordering/
    │   ├── GLOSSARY.md
    │   └── docs/adr/                  ← 上下文级决策
    └── billing/
        ├── GLOSSARY.md
        └── docs/adr/
```

## 使用术语表中的词汇

当输出涉及领域概念（Issue 标题、重构提案、假设、测试名等）时，使用 `GLOSSARY.md` 中定义的术语，不要漂移到术语表已明确排除的同义词。

若所需概念尚未收录，通常意味着两件事之一：你在引入项目不使用的说法（请重新斟酌），或术语表确有缺口（记录下来留待 `/domain-modeling` 处理）。

## 显式标注 ADR 冲突

如果方案与现有 ADR 相矛盾，必须明确指出，而不是默默覆盖：

> _与 ADR-0007（……）冲突，但值得重新讨论，因为……_
