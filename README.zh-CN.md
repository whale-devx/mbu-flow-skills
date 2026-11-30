# MBUFlow

[English](README.md) · [ไทย](README.th.md) · **简体中文**

把一个功能拆成可以分别实现的工作单元（Unit）。团队先在 Mob 阶段审阅需求与设计、冻结接口约定，再由宿主在 Bolt 阶段实施各个单元。技能指导规划，本地 CLI 检查计划并预览将要创建的 GitHub Issues。

![冻结接口约定后分成两个独立单元，完成后一起进行集成验证。](docs/assets/unit-flow.svg)

## 安装并试用

```bash
npx skills add whale-devx/mbu-flow-skills --skill mbu-flow
```

开发时，可在仓库根目录运行 `npx skills add . --skill mbu-flow`。可移植技能位于 `skills/mbu-flow/`。可以请智能体“读取本仓库已有的 PRD 和设计，冻结接口约定，把功能拆成独立的 Unit，并使用当前策略预览 GitHub Issues”。

## 离线检查示例计划

需要 Python 3.11 或更新版本。示例提供的是规划数据。直接运行 `tickets` 会在本地显示草稿。

```bash
python -m venv .venv
# macOS/Linux; on Windows use .venv\Scripts\activate
source .venv/bin/activate
python -m pip install -r skills/mbu-flow/scripts/requirements.txt
python skills/mbu-flow/scripts/mbu.py validate --root examples/independent-units
python skills/mbu-flow/scripts/mbu.py tickets --root examples/independent-units
python -m unittest discover -s tests -v
```

用以下命令在目标项目中创建缺失的草稿文件。可选配置有 `minimal`、`backend`、`frontend` 和 `full`。从其他仓库运行时，要使用已安装技能的实际路径。

```bash
python skills/mbu-flow/scripts/mbu.py init --root /path/to/project --profile backend --repository owner/repo
```

## 核对单元修改的文件

在 Git 根目录使用经审阅的计划和策略，并提供该单元的起始提交和结束提交。

```bash
python skills/mbu-flow/scripts/mbu.py check-changes --root . --unit U001 --base <base-sha> --head HEAD
```

退出码 `0` 表示文件均在范围内，`1` 表示有越界路径，`2` 表示计划、单元编号或 Git 提交范围无效。确认代码能独立运行还需要实际测试。[验证指南](skills/mbu-flow/references/VERIFICATION.md)

## 创建 GitHub Issues

由维护者审阅计划，并在 `.mbu-flow/policy.yaml` 中授权目标仓库。已经登录 GitHub CLI 时可以添加 `--auth gh`，也可以通过密钥管理器提供 `MBUFLOW_GITHUB_TOKEN`。使用 `tickets --root /path/to/project --check` 核对已有条目，再用 `--apply` 创建已授权的缺失条目。离线预览无需凭据。

工具检查文件归属、接口约定的摘要、配额、仓库授权和重复条目。结果不确定的写入会被记录，供核实后处理。每个仓库应由一个本地写入端负责，保留已有的人工作业。

## 当前实现

`0.1.0-alpha.1` 包含 PRD、UX/UI、架构、接口及运维草稿模板，支持本地知识库文本检索。实际启动智能体、运行测试、合并和部署由宿主负责。Jira 和 GitHub Projects 集成仍在规划中。

MBUFlow 借鉴了 AI-DLC，为自己的工作单元设计了独立性规则。[PRD](docs/PRD.md) · [架构](docs/ARCHITECTURE.md) · [路线图](docs/ROADMAP.md) · [安全策略](SECURITY.md) · [贡献指南](CONTRIBUTING.md) · [Apache-2.0](LICENSE)
