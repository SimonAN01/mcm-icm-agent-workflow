# 从任务答案到英文段落

以下英文为虚构练习，只示范写法。保留实际稿中的条件、数据和措辞强度。括号内为可回查的历史队号及 PDF 物理页，均为局部观察。

## 1. Title

把读者真正要解决的冲突和研究对象放在同一视野。题目先说对象也可以先抛问题。只有正文的确解决了标题里的难题，才保留双关或悬念。避免把算法缩写并列成标题。稿件已锁定标题时只提供建议。

> How Long Can a Reservoir Meet Demand During a Dry Summer?

## 2. Summary Sheet

先在草稿外按题面列一行一问的答案。开头用能解释建模必要性的具体矛盾、未观测量或决策目标。可用问题句引出反常现象（2604991，第 1 页），也可直接交代受哪些约束的决策（2600475，第 1 页）。字数紧时优先删除常识背景。

选择下面一种组织方式，也可局部混用。

- 各问相互依赖。首问写产出的量、如何得到、可信到什么程度。次问把该量当输入，给出它改变的判断。例句见下。若输入是估计量，后文始终称 estimated，不能写成 observed。
- 各问独立。用短的任务名、对象名或 For Task 2 帮助读者定位。每问优先给方法在本题中做了什么，接一个能直接回答题目的结果。若题面要完整清单，可指向正文中的表并在摘要概括关键取舍。
- 交付建议优先。受众已经知道问题时可先写决策，再交代支持它的条件和代价。不要把背景比例、拟合成绩和方案改善混在一起。

**合成示例**。原稿已给定，需求看不全，模型用刷卡和人工计数估计客流，基于这些估计比较班次，模拟中等候时间从 12 分钟降到 9 分钟，车队规模不变，未检验周末。

> Fare records omit riders who board without tapping in. We combine fare records with manual counts to estimate weekday demand. Using these estimates, we compare timetables for the existing fleet. In simulation, the revised timetable cuts mean waiting time from 12 to 9 minutes. The comparison covers weekdays only.

最后一句若仅重复前文，可与上一句合并为 “In weekday simulations, …”。结尾落在题目要求的交付、关键权衡或能改变建议的边界。不要把每问的数字再抄一遍。手稿没有检验就不加检验，只有方向证据就保留方向。

## 3–5. Introduction、Restatement、Our Work

- 按[引言版面](../../5writing/contest-pattern.md#锁定版面)核实 1.1 首段点明对象、次段引出问题。若有[背景图](../../5writing/task-pages.md#背景图)，引图只说图中能看到的内容，保留来源和版本。1.2 后直接接 1.3，不预留页底空白。涉及[数据处理](../../5writing/task-pages.md#数据处理归属)时先定位对应任务。
- 背景交代一个会改变模型选择的事实。例如同一场比赛只公布总排名，观众票数不可见。删去不参与推理的行业史。题面事实不能伪装成作者发现。
- 重述保留每问动作、判断标准、输出和限制。estimate、rank、validate、recommend 各自对应不同交付。不要把要求证明的命题降成实验观察。
- 路线图已经标注模型名时，正文解释箭头。例如 “The demand estimates determine how many vehicles each route needs. We use those fleet requirements to compare operating costs.” 如两问分别使用同一份原始数据，不能写成前问输出进入后问。

## 6–7. Assumptions、Notations

假设说明简化哪一环、凭什么可用、违反时影响哪个输出。已有理由和边界可以嵌入一段，沿用模板的编号方式。2604991 第 5 页把等效模型的复杂度与建模目标放在一起讨论。若只有假设没有理由，标给作者，不能虚构文献。

> We hold arrivals constant within each interval because the counts are recorded hourly. This approximation smooths short queues that form just after a train arrives.

2.2 默认列名下直接排符号，润色时不增加组名。保留[三列符号表](../../math-modeling-three-line-tables/STAGE.md#符号表固定三列)，不合并不同单位、不改变下标和量纲。公式旁优先解释符号扮演的角色。2600475 第 7 页在目标式后说明分期成本、时间和权重之间的关系。避免把全表搬到公式下面。

## 8. Data

先写样本单位，再说明缺口、处理和受影响范围。区分未观测、没有发生和真实的零。2330760 第 9 页和 2500439 第 6 页展示不同填补口径，不能照搬处理方法。时间预测要保留原训练截止日、测试窗口和可用信息范围。别把同一批数据上的拟合称为外推检验。

## 9–10. Model Development、Solution

- 先解释现实条件怎样变成目标、约束、状态或误差项。公式前给读者一个理由，公式后解释一项变化会如何传导。核对符号方向和边界。2418251 第 13 页展示了从输入特征到输出量的变量解释。
- 模型选择写清此处要解决的困难。求解段交代已有的搜索空间、求解步骤、停止条件和解的性质。省去安装软件与尝试顺序。求得可行解、当前最好解、经证明最优解分别表述。
- 弱句 “The algorithm performs very well.” 若原始证据只表明搜索过程中找到的最低成本为 420，写 “The lowest cost found in the search was 420.” 不把搜索范围外的方案排除掉。

## 11–12. Results、Figures and Tables

结果句贴近基线、比较口径和任务答案，后接可支持的解释。图注负责对象、轴、颜色、分组和单位，正文负责指出读者要看哪一处变化，以及它影响哪个选择。保留原图号与引用命令。2504188 第 12 页在网络图中先定前后状态，再解释可达线路变化。2515324 第 11 页先读出峰形，再联系季节。

> Figure 4 shows two queues of similar length before noon. After noon, the queue at the east gate grows while the west gate remains below capacity.

若只有图上相关趋势，保留 occurs alongside 或 is consistent with。没有独立识别时不加 causes。百分比与百分点、总量与人均、均值与分位数不可替换。

## 13. Sensitivity and Validation

把参数变动的现实含义放在前面，再写已检验范围、输出响应和决策是否改变。2602555 第 19 页先解释参数控制的约束强度。2603456 第 17 页展示同一组参数在不同城市的重要性排序。只有局部检验时不得声称普遍稳健。

> Raising the demand forecast by 10% increases the estimated cost by 6%. Route B remains the least expensive of the three routes tested.

第二句需要原始结果真的比较过三条路线。误差小不自动代表决策稳定，预测检验也不能替代机制验证。

## 14–15. Model Evaluation 与结论安排

Model Evaluation 下用无编号的 Strengths、Limitations。每项用行内粗体短语领起一个自然段，只要求优点条数大于局限条数，不固定数量或比例。先核对不同证据，不通过拆分、虚构优势或省略重要限制凑比例。优点落到能完成什么比较或能排除哪种误解。局限沿“省略的因素 → 受影响的估计或使用条件”写。2228168 第 23 页把运输距离近似与现实运输差异关联起来。2507587 第 24 页讨论几何近似的影响。保留能改变判断的限定，删掉纯粹自我辩护。

> Distances are measured between district centers. The estimates may therefore understate travel times in districts with few road crossings.

默认不另设全文 Conclusion。把关键判断放在相应任务末段、摘要与必要的文书中。若题面需要单列结论，按用户要做的决定串起各问。若方案随条件变化，交代切换条件。研究未得到阈值时不要杜撰。没有新证据时不添加新解释或新数字。

## 16. Memo、Letter、Brief、Flyer

先认清读者握有什么决定权。第一段交代建议和理由，再写实施次序、代价与需要重估的条件。2600475 第 22 页开门见山提出运输组合，2603456 第 24 页按阶段组织给校方的行动。2202748 第 25 页给出重新计算的节奏。保留题面指定格式、对象和篇幅，不将同一份摘要换个称呼交付。面向公众的单页材料先写读者能做的事，少用符号表和算法名。
