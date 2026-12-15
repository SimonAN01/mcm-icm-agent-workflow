# MCM/ICM Agent Workflow

唯一入口是 [SKILL.md](SKILL.md)。先按[美赛章法](skills/5writing/contest-pattern.md)分配篇幅，每问从已核实的答案写到图表和验证。Writing DNA 参与初稿，冻结后只润色表达。所有图强制使用 [figures4papers](skills/3coding-visual/figure-gate.md)。

## 一张图读懂流程

四个状态负责记录进度。六个模块分别处理开题、建模、求解、图表、写作和复验。按问循环，先保住每问可复核的答案，再决定是否做额外探索。

![美赛工作流状态、逐问循环与返工路径](docs/workflow.png)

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

### 在 Codex 中启动

完整演练可在独立比赛目录打开 Codex，使用 [Goal](https://developers.openai.com/cookbook/examples/codex/using_goals_in_codex)。用当前机器的绝对路径替换示例中的工作流路径，确保会话有权限读取该目录。将下面一段作为一条消息发出。短任务可直接描述范围，无需 Goal。

~~~text
/goal 按 /path/to/mcm-icm-agent-workflow/SKILL.md 完整演练当前目录 TASK.md 指定的赛题。先读题面、附件、规则、模板和现有状态，续做已有进度。逐问建模、求解、独立验证、制图与写作，完成初验、Writing DNA 润色和复验。每次准备结束前检查所有小问和必交物，能继续就修复并重验。以本版 status 为 DONE、绑定当前 Revision 的 PASS 报告、已核对的 PDF 和源码为完成证据。真实阻断时列明已试方法、未验证项和恢复步骤。不得虚构数据或人工签字，不发布、不提交。
~~~

Goal 维持目标，控制器负责记录进度，二者没有自动绑定。核对当前目标用 /goal，恢复暂停的目标用 /goal resume。旧 DONE 有新增要求时先从干净副本开始。不要在同一目录同时运行两套会话。

### 通过终端启动

全链自动运行适用于演练。实赛由队员完成实质决策，先核对[赛年、时间与 AI 使用](skills/_references/comap.md)，图版统一由 Python + Matplotlib 实现，其他语言生成的研究结果只读导入。在已登录的 Codex CLI 环境运行下列命令。替换为当前工作流和独立比赛目录的实际绝对路径。相同命令可从当前状态继续。

~~~bash
cd /path/to/07_MCM-ICM-Agent-Workflow
bash run.sh /path/to/contest
~~~

启动器只调用一次 codex exec，不自动开启 Goal，也不会在提前退出后自动重试。未到 DONE 时检查日志和状态，恢复该目录继续。启动器使用 workspace-write 沙箱。智能体读取唯一入口并执行各阶段，最后启动器独立复查 DONE 状态。仅在允许使用相应模型处理材料时执行。不会自动推送比赛资料或提交比赛。不要对不受信任的 LaTeX 工程或代码直接运行。

依赖为 Bash、Python 3.9+、Codex CLI、latexmk、原工程的编译引擎、字体与宏包、Poppler 提供的 pdftoppm 和 pdftotext。含图稿还需 Matplotlib 和 Poppler 的 pdffonts。建模依赖按题目选用。可选的详细 PDF 分析需要 PyMuPDF 和 NumPy。使用其他智能体时也只读取同一个 SKILL.md，内部 STAGE.md 不是独立技能。

## 绘图版本

仓库内置 Chen Liu 的 [scientific-figure-making](skills/scientific-figure-making/STAGE.md)，固定在 [daa2833，CC BY-NC 4.0](skills/scientific-figure-making/NOTICE.md)。只需本地读取，无须全局安装。按[绘图说明](skills/3coding-visual/figure-gate.md)从 figure-plan.json 生成图版。旧项目的绘图回执不自动继承。用干净的 DRAFT 副本重绘，不要覆盖旧案例或在原项目上改回执。既有无图稿保留原流程。

## 模板和队号

- 指定的官方 LaTeX 原件只读。本项目新稿按[连续页码、两级目录](skills/5writing/contest-pattern.md#连续页码)及[每段首行缩进 2em](skills/5writing/contest-pattern.md#首行缩进)先派生授权副本再 init。冻结模板后禁止改变文档类、字号、字体、页边距、行距、页眉页脚、目录机制和既有章节顺序。用原引擎构建。历史模板和范文统计不作为当届规则。
- 缺队号时，工作副本内的 Team 或 TeamNumber 字段填小写 **xxx**。标准样稿值 0000、1111111 视为占位符。保留已提供的有效号码。自定义宏由智能体核查。队号仍为 xxx 时只能交付成稿，不能直接提交。
- 仓库保留上游 V3.1 英文美赛模板的 10 份原文件和 SHA-256 清单，只用于明确指定该模板的工程。它不是当届官方模板。沿用上游的目录宏语法修正，仅在该模板的新建副本与比较副本执行。没有给官方模板套用补丁。

## 固定论文结构

init 生成 layout.json 后按[固定章法](skills/5writing/contest-pattern.md)替换旧章名，只允许 Task 区随题变化。非任务目录在开题和终审逐项核对。各问按[题型选择与图文衔接](skills/5writing/task-pages.md)组织。Our Work 与论文图表按[读图指南](skills/3coding-visual/visual-reference.md)设计。按题面总上限先扣除摘要、目录、文书、参考文献等实际占页，再安排引言至模型评价。可行时以 23–25 正文页为目标。脚本按导出文本找标题与页码，规则适用性、图表含义和 AI 披露要逐项复核。

## 如何判断是否完成

| 状态 | 智能体与脚本执行的工作 |
|---|---|
| DRAFT | 逐问完成研究和写作。检查模板、示例残留、引用、编译、页数。preview 逐页看图并填写 PAGE_REVIEW.json。advance 验证每问答案定位、结果文件和逐图记录后冻结。冻结后发现问题用 rework 退回初稿 |
| DNA | 只在 paper-dna/ 编辑英文、长段层次与图文解释。比较保护项并重新编译、渲染 |
| REVIEW | 逐问复算，核对限定词、列表、手写页码与每页 PDF。把真实结论与当前版本绑定 |
| DONE | 状态核对通过，控制台 after 给出已验 PDF 路径。源码为 paper-dna/，验收报告为 reports/VERIFY_REPORT.md |

续做先查 status 与 .mcm/state.json。缺 quality 的旧项目不会补跑新检查，启动器见 DONE 会直接退出。需要新标准时从干净副本重新初验。DONE 只表示流程结束，实际提交另须队员核验。

.mcm/ 仅供本地保存快照、差异、日志和页面预览。不要把它放入提交件。数字、公式、图表、参考文献或受保护文件发生未经允许的变化时流程中止。只允许有限的正文标记调整，差异必须复核。脚本不能证明论证正确、语义等价或参赛合规。缺少证据或逐页检查时不得判为通过。生成报告和上传比赛是两件独立的事。

## 依据和测试

工作流继承自 [personal-use V3.1](https://github.com/SimonAN01/math-modeling-agent-workflow/tree/d54b113e652f70534dde4c26e955bfabdaaae93b)。原六阶段与模板源自 [MathModelAgent v0.0.23](https://github.com/jihe520/MathModelAgent/releases/tag/v0.0.23)。保留阶段中的研究检查，移除其他比赛入口和通用润色分支。tests/fixtures 只存算法回归测试材料。

[Writing DNA](skills/mcm-writing-dna/STAGE.md) 基于 308 篇历史论文的特征统计、24 组案例与[正文分层指南](skills/mcm-writing-dna/references/structure.md)。仓库提供研究索引、编辑规则和教学示例，不包含论文原件、原页画廊或参赛工程。

~~~bash
MCM_BUILD=1 python3 -B -m unittest discover -s tests -v
~~~

完整测试实际调用 pdfLaTeX 和 Poppler，使用虚构案例模拟研究和编辑步骤。启动器测试使用替身，不调用在线模型。
