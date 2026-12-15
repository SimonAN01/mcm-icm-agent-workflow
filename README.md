# MCM/ICM Agent Workflow

为美赛英文 LaTeX 论文准备的一套工作流。指定题面、附件和原始模板后，智能体从建模连续做到复验。已有成稿从初验开始。全程只有一个 [SKILL.md](SKILL.md)，Writing DNA 在初稿与复验之间自动执行。

**读题建模 → 编程求解与制图 → LaTeX 成稿 → 初验并冻结 → Writing DNA 润色 → 复验**

## 开始

准备一个独立的比赛工作目录，放入题面、附件、当届规则和指定的原始模板。将题号、交付要求和已有决定写在任务说明中。新项目把模板及其编译依赖单独放在 template/。已有工程把干净源码副本放在 paper/，仍须保留独立的模板基准。勿在本仓库内存放比赛材料。

~~~text
contest/
  TASK.md
  problem/
  data/
  template/          原始 LaTeX 入口与依赖
  paper/             仅在接手已有工程时预先放入
~~~

在已登录的 Codex CLI 环境运行下列命令。将最后一行替换为比赛目录的实际绝对路径。相同命令可从当前状态继续。

~~~bash
git clone https://github.com/SimonAN01/mcm-icm-agent-workflow.git
cd mcm-icm-agent-workflow
bash run.sh /path/to/contest
~~~

启动器只调用一次 Codex，使用 workspace-write 沙箱。智能体读取唯一入口并执行各阶段，最后启动器独立复查 DONE 状态。仅在允许使用相应模型处理材料时执行。不会自动推送比赛资料或提交比赛。不要对不受信任的 LaTeX 工程或代码直接运行。

依赖为 Bash、Python 3.9+、Codex CLI、latexmk、原工程的编译引擎、字体与宏包、Poppler 提供的 pdftoppm 和 pdftotext。建模依赖按具体题目选用。可选的详细 PDF 分析需要 PyMuPDF 和 NumPy。使用其他智能体时也只读取同一个 SKILL.md，内部 STAGE.md 不是独立技能。

## 模板和队号

- 指定的官方 LaTeX 原件只读。禁止改变文档类、字号、字体、页边距、行距、页眉页脚、目录机制和既有章节顺序。用原引擎构建。历史模板和范文统计不作为当届规则。
- 缺队号时，工作副本内的 Team 或 TeamNumber 字段填小写 **xxx**。标准样稿值 0000、1111111 视为占位符。保留已提供的有效号码。自定义宏由智能体核查。队号仍为 xxx 时只能交付成稿，不能直接提交。
- 仓库保留上游 V3.1 英文美赛模板的 10 份原文件和 SHA-256 清单，只用于明确指定该模板的工程。它不是当届官方模板。沿用上游的目录宏语法修正，仅在该模板的新建副本与比较副本执行。没有给官方模板套用补丁。

## 如何判断是否完成

| 状态 | 智能体与脚本执行的工作 |
|---|---|
| DRAFT | 逐问完成研究和写作。检查模板、示例残留、引用、编译、页数。保留 paper/，冻结研究输入 |
| DNA | 只在 paper-dna/ 编辑英文、长段层次与图文解释。比较保护项并重新编译、渲染 |
| REVIEW | 逐问复算，核对限定词、列表、手写页码与每页 PDF。把真实结论与当前版本绑定 |
| DONE | 状态核对通过，控制台 after 给出已验 PDF 路径。源码为 paper-dna/，验收报告为 reports/VERIFY_REPORT.md |

.mcm/ 仅供本地保存快照、差异、日志和页面预览。不要把它放入提交件。数字、公式、图表、参考文献或受保护文件发生未经允许的变化时流程中止。只允许有限的正文标记调整，差异必须复核。脚本不能证明论证正确、语义等价或参赛合规。缺少证据或逐页检查时不得判为通过。生成报告和上传比赛是两件独立的事。

## 依据和测试

工作流继承自 [personal-use V3.1](https://github.com/SimonAN01/math-modeling-agent-workflow/tree/d54b113e652f70534dde4c26e955bfabdaaae93b)。原六阶段与模板源自 [MathModelAgent v0.0.23](https://github.com/jihe520/MathModelAgent/releases/tag/v0.0.23)。保留阶段中的研究检查，移除其他比赛入口和通用润色分支。tests/fixtures 只存算法回归测试材料。

[Writing DNA](skills/mcm-writing-dna/STAGE.md) 基于 308 篇历史论文的特征统计、24 组案例与[正文分层指南](skills/mcm-writing-dna/references/structure.md)。仓库提供研究索引、编辑规则和教学示例，不包含论文原件、原页画廊或参赛工程。

~~~bash
MCM_BUILD=1 python3 -B -m unittest discover -s tests -v
~~~

完整测试实际调用 pdfLaTeX 和 Poppler，使用虚构案例模拟研究和编辑步骤。启动器测试使用替身，不调用在线模型。
