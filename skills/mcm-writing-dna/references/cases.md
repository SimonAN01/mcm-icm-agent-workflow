# 原页精读 · 24 例

以物理页编号。英文为该案例的局部编辑示范，按原文信息改写，未独立验证原研究。作者核验意见不得写入正文。只查当前任务相关的条目。

## 01　摘要 · 从反常现象引出机制
2026_A_O_2604991 · PDF 1　题目里的三个名词各自负担一个解释，读完能回到开头的疑问。

**把异常放在术语前**　标题先问电量去了哪里。首段让同一部充满电的手机出现两种续航，再引出连续时间模型。对比已经足够，开头不用先讲智能手机有多普及。

> A full charge can last all day or run out before lunch. We model how the load on the battery changes over time to explain that difference.

**情景对比要有可比的端点**　游戏与待机拉开区间，再解释为何屏幕看似空闲仍在耗电。机制名称只在首次出现时加粗，读者沿黑体定位，再读紧随其后的因果链。

> Across six simulated scenarios, battery life ranges from 4.6 hours during gaming to more than 100 hours on standby. Even an idle phone can draw substantial power after a network request.

**把影响大小和可干预性分开**　写出电池属性解释的方差后立刻转向用户能控制的部分。不能把方差贡献率改写成节电百分比。第 21 页把这个转折落实成了行动顺序。

> Battery capacity and health account for 76% of the variation in runtime. We therefore rank the factors users can change separately.

## 02　摘要 · 四问摘要如何接成一条线
2026_C_O_2602555 · PDF 1　先分清可观测的淘汰记录与不可观测的票数，再沿用同一估计量。

**框架名可以后移**　首段先写赛制，第二句指出公众票数缺失。把这两句压成一个可识别的推断问题，保留公开信息与目标量的差别。

> Judges’ scores and weekly eliminations are public, but audience vote shares are not. We use the elimination rule to infer those shares.

**分子、分母和验证对象同句**　正文给出赛季数、周数和命中数。历史淘汰已进入推断约束，因此宜写重现，不能写成在未知赛季预测真实选票的准确率。

> Across 34 seasons, the fitted model reproduces the recorded elimination in 270 of 274 weeks (98.5%).

**让末句接回第一问**　原稿最后用票数估计与不确定性串起后续任务。保留这一句的功能，避免把各问的数字在末段再报一遍。

> The rule comparisons use the estimated vote shares from the first task. Their interpretation depends on how tightly the elimination records constrain those estimates.

## 03　摘要 · 同题对照，先讲读者的困惑
2026_C_M_2610530 · PDF 1　与第 2 例对读。开头的吸引力与推断的可信度需要分别判断。

**用具体冲突代替概念定义**　这份 M 奖稿从技术更好的选手可能出局写起。比直接列出评委分与票数更容易理解研究动机。保留可能性，删去未经量化的频率判断。

> A stronger dancer can leave the show before a weaker one. How much of that reversal can the voting rule explain?

**删去不交代结果的过程句**　综述、预处理、可视化占据一段，却没说明处理改变了什么。将空间让给约束来自哪些观测，数据处理细节回到正文。

> Each week’s scores and elimination restrict the vote shares that could have produced the recorded outcome.

**不要跨队比较准确率**　该稿报告 99.77% 的历史重现指标。相邻案例的分母和评价设置未必相同。保留作者对指标的定义，在比较模型之前先对齐样本单位。

> The model reproduces historical outcomes with a reported accuracy of 99.77%. The underlying votes remain unobserved.

## 04　摘要 · 短摘要也要留下失效条件
2024_C_O_2406324 · PDF 1　迁移误差上升是对使用者有价值的答案。可以给它留出独立一句。

**给标题一个可计算的落点**　大标题与摘要居中，正文很短。开头先说明研究对象，再把势头落到逐点变化的量。把被动句换成主动定义，避免主语连续跳变。

> We measure momentum in the 2023 Wimbledon men’s matches with an exponentially weighted moving average.

**按职责拆掉算法串**　原段把时序预测、迁移和解释连成一串。按读者关心的预测与解释分层，不把变量重要性写成因果效应。

> An LSTM forecasts changes in momentum. We use XGBoost and SHAP to identify the features associated with those changes.

**给反例留一个完整句子**　作者把跨赛事误差放在末尾。页面空白较多，可另起一段说明适用范围。没有误差表或检验时，不能自行补幅度，也不能归因于性别。

> Prediction error rose when we applied the model to women’s matches at the 2023 US Open. The comparison changes both the tournament and the player population.

## 05　路线与机理 · 让路线图交代各问的依赖
2026_B_O_2600475 · PDF 4　图前只需交代箭头代表什么，图后马上解释决定量级的假设。

**找到真正的汇合点**　上方任务要求环境评价和写信。若只说下面是我们的工作，读者仍不知道三块并列模块将如何进入最后的建议。

> We compare construction, reliability and water supply before assessing the environmental cost of each transport plan.

**并列模块与贯穿模块分层**　顶排并列三个题块，中层横跨全宽，底部统一收束。适合共用评价标准的任务。图注补出这些层的关系，避免只写 Our Work。

> Figure 2. Construction and supply scenarios feed a common environmental assessment and a final recommendation.

**把倍数假设紧跟在图后**　单港还是全系统直接改变运力。将条件与乘法同句表达，区分题面原数与作者的口径选择。不要只保留大号的总数。

> We interpret the annual limit of 179,000 metric tons as a per-harbour capacity. The three harbours can therefore lift 537,000 metric tons per year in total.

## 06　路线与机理 · 双时间尺度怎样画出反馈
2024_D_O_2429211 · PDF 13　主图回答两种决策如何协作，正文负责解释这种协作有什么用。

**先提出协调问题**　图前已有日尺度操作和月计划之间的约束。用这个矛盾引图，读者才知道为什么要分成两套调度。

> Daily dam operations must respect the monthly water-level targets, even on days when releases are restricted.

**把反馈量写在回边上**　两个大框和颜色区分周期，外侧回路用于更新模型。图形改版时可在交接处直接写月目标、日放水量和监测数据，避免读者只看见流程动作。

> Figure 8. Monthly targets guide daily releases. Monitoring data return to the planning model for the next update.

**把时滞翻成操作含义**　下方结论先指出上下游关系，再说明为什么上游要提前行动。保留时滞，删除重复的“有效管理”。

> Changes at Lake Superior reach Lake Ontario after a delay. The upstream schedule must therefore anticipate downstream needs.

## 07　路线与机理 · 表给数值，剖面图给基准
2022_B_O_2228168 · PDF 8　一页同时容纳数据表、示意图和不等式，前提是三者各回答一个问题。

**先固定同一个单位**　表题注明英尺，行把水面、坝顶和坝轴高程对齐。不同对象放列上，比两段分别报数更容易核对。

> Table 2 lists the reference elevations for both dams in feet, using the same three landmarks at each site.

**标高和水深不要混用**　剖面图里的水平线让读者看清高程差从哪里量起。尺寸箭头和符号要贴在对应基准旁，不能把三个独立高度画成逐段相加。

> Figure 3. The water surface and dam base define the vertical distance used to calculate water depth.

**公式前先说明相减的意义**　图后先解释符号，再把几何关系送进约束。对编辑而言，必须保住参照面、符号方向和原公式，不能仅以“高度”统称。

> We subtract the base elevation from the water-surface elevation before applying the depth constraint.

## 08　路线与机理 · 同一时刻，两条曲线
2026_A_O_2618526 · PDF 17　读者要判断触发时刻，而非比较两个纵轴上的数值高低。

**用事件组织段落**　原文把功率切换、温度拐点和保护作用连在一起。先写图上能定位的时刻及响应，再谈模型机理。

> At about nine minutes, the simulated temperature levels off near 45 °C as the power setting drops from 8.5 W to 2.5 W.

**保留时间对齐，拆开量纲**　原图使用双轴和两种线型。若可重绘，采用上下两行共用时间轴，加一条贯穿两行的触发线。避免把曲线交点解释成物理相等。

> Figure 8. Temperature and power around the throttling event. The marker identifies the time of the power reduction.

**下一节换问题就换尺度**　后面由单次轨迹进入环境温度与负载组合。过渡句交代哪些输入现在被改变，一条轨迹本身无法验证全域稳定性。

> We next vary ambient temperature and system load to locate the conditions under which throttling occurs.

## 09　结果与检验 · 五行表格怎样支撑一个选择
2026_C_O_2602555 · PDF 19　复核参数取值的关键是看平台从哪里开始，不能只挑最大数。

**把抽象参数翻译成约束强弱**　先说参数怎样改变淘汰约束，再列测试点。读者由此知道提高参数值意味着模型更难接受什么情况。

> Larger values of k penalize departures from the recorded elimination order more heavily. We vary k from 5 to 25 in steps of 5.

**用一行标记代替整列高亮**　表中 15、20、25 三行的一致率相同，15 这一行直接标明被选。保留五个取值，避免只报最优结果。精确查值用表即可。

> Consistency rises from 97.1% at k = 5 to 98.5% at k = 15. It remains at 98.5% at both higher settings.

**把另一列写进选择理由**　后一列仍由 0.62 增至 0.65。不能简单写所有输出不变。分清作者采用的准则与其他可选目标。

> We select k = 15, the lowest tested value on the consistency plateau. Increasing k to 25 raises the certainty index from 0.62 to 0.65 without improving consistency.

## 10　结果与检验 · 图和正文说的是同一次模拟吗
2026_A_O_2604991 · PDF 20　正例与反例在同一页。借鉴两表并排，暂停沿用样本量。

**两张子表服务不同读者**　左边给全局敏感度，右边给实际参数扰动后的续航变化。二者的数值含义不同，不能把 Sobol 指数乘一百后写成对应的续航改善。

> Table 4 separates the contribution of each input to output variance from the change in runtime under a specified perturbation.

**先交代传播了什么不确定性**　把电池制造差异、健康程度和显示效率这些来源接到续航分布上。段内写的是 1,000 次。记录此数，先不要替作者做选择。

> We propagate uncertainty in battery capacity, battery health and display efficiency through the runtime model for video playback.

**图注与正文的样本量冲突**　图 12 的图注写 100 次。正文写 1,000 次。需要回查模拟日志、筛选条件与绘图数组。下句仅为给作者的核验意见，不能放进成稿。

> Author query. Did Figure 12 use all 1,000 simulations or a subset of 100? Check the plotted sample before reporting the interval.

## 11　结果与检验 · 重要性排名怎样变成建议
2026_A_O_2604991 · PDF 21　上一页的方差分解先经过可控性筛选，才成为下一页的行动清单。

**先剔除读者改变不了的量**　容量与健康占比很高，却不是当前用户能直接调节的项。建议段第一句交代筛选准则，避免把模型里的最重要因素当作首要干预。

> Battery properties explain most of the variation in runtime. We restrict the user recommendations to settings that can be changed on the device.

**缩小表格承担的任务**　该表只需把优先级、参数、指数和下文条目连起来。把同一概念的符号与通俗名称保持一致，避免用户需要翻回上一页。

> Among adjustable factors, screen brightness has the largest total-order sensitivity index, followed by background activity and network use.

**动作、范围与情景同段**　亮度由 100% 降至 50% 是操作，续航增加是模型估计，视频场景是适用范围。保留三个要素，别把个例改成设备通则。

> For the video scenario, the model estimates that reducing brightness from 100% to 50% adds about two to three hours of runtime.

## 12　结果与检验 · 前沿展示权衡，表格交付方案
2024_B_O_2407038 · PDF 15　一张三维图能展示可选空间，却不适合让读者从透视图上精确读数。

**首次出现前沿先定义目标**　明确成本、可用性与准备时间。多个目标共同决定选择时，避免把算法搜索结果直接称为唯一最优解。

> We search for equipment combinations that trade off cost, availability and preparation time.

**三维前沿要能回到具体点**　源页各点较近，透视遮挡影响比较。重绘时用成本与准备时间作两轴，第三项用有序色阶或分面，给候选点与表格分配同一编号。

> Figure 7. Candidate equipment combinations along the estimated Pareto front, evaluated on all three objectives.

**用表明确离散化后的选择**　图后马上说明整数数量会造成方案重复，再交付精确数值表。若取整改变支配关系，必须回到计算结果复核，不能靠删行修正。

> Equipment counts must be integers. After removing duplicate combinations, we list the remaining alternatives and their objective values in Table 7.

## 13　数据图 · 热图与柱图各回答一个问题
2026_C_O_2602848 · PDF 12　把冲突发生在哪周、集中在哪季、影响多大分成三层读取。

**用一个具体赛季引导查图**　原段直接定位第 12 季。保留峰值位置，避免将这个历史峰值单独解释为某种计票规则造成的因果效应。

> Season 12 contains the most weeks in which the two rules yield different elimination outcomes.

**保持同一观察单位**　左图每个色块表示一个位置，右图汇总频数。建议在两幅图里同步标出第 12 季，空白区分无数据和无冲突。

> Figures 8 and 9. The heatmap locates disagreements by week. The bars count those weeks within each season.

**从位置转向影响规模**　图 10 的两个数分母不同。把全样本周数和每季平均改变的淘汰次数拆成两句，不能合并成一个比例或混写为人数。

> The rules disagree in 75 weeks across the full sample. Under the counterfactual comparison, an average of 2.3 eliminations per season would change.

## 14　数据图 · 二维分面怎样避免误读
2025_C_M_2504496 · PDF 13　上排是改善，下排是下降。两列分别是金牌数与奖牌总数。

**把比较基准从公式中提出来**　先确定 2024 年的观察值和 2028 年的模型预测。区间端点与历史值的差并不自动构成概率，需另查分布假设或指标定义。

> We compare each country’s 2028 projection with its 2024 medal count, separately for gold medals and total medals.

**图前给出阅读顺序**　先告诉读者上下两行分别看什么，再说明列所对应的指标。正文要解释排序标准，不能省略各面板可能选出不同国家这一点。

> The upper panels show projected gains and the lower panels show projected losses. The left column tracks gold medals and the right column tracks all medals.

**四幅图只留一套年份编码**　同一对年份在四格里始终用同色同序。金牌与总数可能需要不同尺度，必须显式标轴；跨格比较只在单位和刻度可比时成立。

> Figure 9. Observed 2024 counts and projected 2028 counts for the five countries highlighted in each comparison.

## 15　数据图 · 用同纬度对照检验概括
2026_E_O_2603456 · PDF 18　原页把两套多面板图夹在数值段落之间。选一对反差最大的对象，比逐城市报数更有效。

**确定什么必须共用尺度**　上排的色条服务热图，下排柱图对照基准与优化。相同比较维度共享图例。若某地跨度太大，可单列，并直接注明独立刻度。

> Figure 6.2 compares baseline and optimized energy demand across cities. Cooling and heating are reported separately.

**用一对城市转折**　马德里与北京纬度接近，降幅却不同。比起笼统地说纬度越高收益越小，这一对照能说明仅凭纬度不足以确定设计参数。

> At roughly 40° N, the model estimates an 18% reduction in cooling demand for Madrid and 6% for Beijing.

**下方三联图承接上段的问题**　原画廊对此页给了地图类标签，但图 6.3 实际是气候曲线。按月份对齐，再让图后段落解释冬季需求差异。不能把峰值单位和上文年单位互换。

> Beijing’s winter heating demand peaks at 80 MWh, compared with 55 MWh in Madrid. Similar latitude therefore masks different winter design requirements.

## 16　数据图 · 同一网络变化前后要可比
2025_D_O_2504188 · PDF 12　如果两图改变了布局和抽样，密度差就不能直接解释为道路损失。

**先交代被删除的对象**　路号用于定位，路段标识才用于删边。保留操作对象有助于读者判断现实事件怎样转成网络干预。

> We identify the bridge segments by their road and segment identifiers, then remove the corresponding edges from the network.

**固定节点坐标与范围**　左图密集、右图稀疏，原页难以确认坐标和节点集是否一致。重绘时固定范围与投影，以同一底图突出被移除的边。不要根据画面疏密推断减少比例。

> Figure 6. Network representations before and after the removal of bridge segments. The arrow identifies the modeled disruption.

**拥堵变化需要另一个证据**　连通性与拥堵是不同指标。下图线条交叠，如果有源数据，可按时段分面并突出受影响的走廊。没有相应数据时只解释模型结构。

> Network connectivity describes which routes remain available. We examine congestion separately using the time-varying estimates in Figure 7.

## 17　决策与交付 · 决策树需要一个共同参照
2026_D_O_2615887 · PDF 18　路径名称贯穿图、正文和公式，读者才能把决策与代价对上。

**先写互斥的选择**　三条路径都回应同一事件。把选项写成同构动词短语，保持图中 A、B、C 与下文顺序一致，避免把假设场景写成真实未来。

> After the injury, management can add a replacement, cut payroll or retain the current roster. We compare both active responses with the unchanged roster.

**树上区分动作与后果**　图分为路径、可能后果和评价指标。箭头只表示依赖。若没有估计每条分支的概率，就不要画等概率的饼形节点。

> Figure 8. Each roster decision leads to a modeled win total and a financial outcome. The unchanged roster provides the baseline.

**用交易代价落回选择**　路径 B 的预期胜场由 44 变为 41，税额差是 95 百万美元。节税并不等于净利润提升，原文随后单列收入损失正是必要的一步。

> Relative to the current roster, Path B gives up three projected wins and saves $95 million in tax. Its net benefit depends on the revenue lost from those wins.

## 18　决策与交付 · 从一个年份转到一条轨迹
2026_F_O_2604045 · PDF 10　静态位置回答谁处在何处，动态轨迹回答什么时候需要调整。

**统一三段的比较坐标**　原稿先把三个职业放到同一年、同一组坐标里，再分别解释差异。把三段首句做成平行结构，避免轮流引进不同维度。

> We first compare software engineers, chefs and actors at the same point in time, using their projected positions in 2030.

**同一职业跨图保持身份**　面板 A 线条多，面板 B 线条少。颜色固定职业，线型固定指标，两幅图的时间刻度对齐。末端直标可减轻读者反复查图例的压力。

> Figure 4. Simulated occupational indicators (A) and educational response intensity (B) over 2023–2035. Each color denotes the same occupation in both panels.

**斜率比水平更有用时就说斜率**　下方关心变化速度和转折区间。保留约数和模拟性质，不要把估计的时间窗润色成政策必须生效的最后期限。

> In the simulations, educational response intensity begins rising more rapidly around 2028–2030 across all three occupations.

## 19　决策与交付 · 时间线上的目标与预测要分开
2021_F_O_2103649 · PDF 21　三张模拟曲线下方接政策时间线。先区分统计量，再安排时间顺序。

**重复试验不能读成群体差异**　上方两图展示多次试验。让图注直接说明每条曲线表示一次重复，正文报告达到阈值的时间，避免让读者以为每条线代表不同国家。

> Across 20 runs, employment reaches the lower bound of the target range after an average of 10 years. Enrollment returns to the target range in about 13 years.

**把预测和目标放在同一句**　中期计划给出 50 年的目标，结果给出 48 年的平均时间。将“成本”换成明确的时间单位，可以直接看出模型与目标的差距。

> The estimated mean time for the net student flow ratio to return to its target range is 48 years, against a 50-year planning horizon.

**给计划节点另一套视觉标记**　下方时间线覆盖更长期的目标。模拟未涵盖的目标要用不同符号或文字注明，避免读者把整条时间轴都看成预测。

> The timeline distinguishes model-based estimates for the first two horizons from the longer-term targets set for institutions.

## 20　决策与交付 · 写给决策者的第一段
2026_B_O_2600475 · PDF 22　与第 5 例对读。模型章讨论能力口径，信函先给可执行的运输组合。

**第一句让收件人能作决定**　称呼和主题行已经交代情境。正文可以先给分阶段方案，压缩礼貌性的分析回顾。把运行顺序说清比重复“混合策略”更有帮助。

> We recommend launching the first infrastructure by rocket and shifting most subsequent freight to the space elevator.

**数字必须挂在同一个方案上**　先说明这组总量、成本和工期属于组合方案，再给单一方案的时间差。用估计语气，避免把超长期模拟写成承诺。

> For 100 million tons of material, the combined plan has an estimated cost of $95.03 trillion and a duration of 150 years, nearly 40 years less than the elevator-only plan.

**从建设切到运营时换段**　建设期与常态运营有不同的预算周期。切换阶段时重申服务人数与年度口径，比在句末继续追加一个大数更清楚。

> Once the colony houses 100,000 residents, annual water demand is projected to reach approximately 159,884 tons. We recommend building reserves during favorable launch windows.

## 21　段落与公式 · 让公式前后各做一件事
2025_E_F_2515324 · PDF 11　看一组方程如何被两段文字夹住。公式前讲机制，公式后读解曲线。

**先限定会变化的参数**　把季节性压到具体的繁殖率和死亡率，让读者在读公式之前就知道要寻找哪种变化。不能将模型假设直接写成田间观测。

> We allow the reproductive and mortality rates of crops and weeds to vary by season. We also vary mortality among primary consumers.

**解释一次共享结构**　五个表达式共用年度周期。紧随其后的符号解释分清基准与周期修正，一次说完共同结构，不将每行公式再译为一整句。

> The baseline rates set the scale of each process. The periodic terms in Equation 9 describe departures from those baselines over a year.

**读出时间顺序再解释**　先说模拟曲线有两个峰，再交代繁殖、消费者数量和季节抑制如何先后出现。图在下一页，保留明确图号，避免用下面这张图代替。

> Figure 6 shows two peaks in simulated weed abundance each year. Growth accelerates in spring and summer, then slows as consumer numbers rise.

## 22　段落与公式 · 把算法名还原成各自的职责
2025_C_O_2500759 · PDF 9　读者首先需要知道每一步的输入和产出，其次才是算法背景。

**把前一节的输出搬到主语位置**　首段说明先前的降维和趋势结果如何进入当前模型。两个预测目标分开说，读者才知道后文为什么出现两组结果。

> The reduced features and estimated trends feed two XGBoost models. One predicts gold medals and the other predicts total medals.

**流程图不能凭标签分类**　该图在模板库归为神经网络类，原页实际是纵向步骤图。区分交叉验证选参数、重复抽样估计不确定性。不要画出不存在的神经层。

> Figure 5. Ten-fold cross-validation guides parameter selection. Bootstrap resampling estimates uncertainty in the fitted medal counts.

**公式只解释本题用到的部分**　正文有较长的算法介绍。可直接交代损失和正则项，再把重采样次数与区间对象放回同一句。不能将拟合值置信区间写成新观测预测区间。

> We use 1,000 bootstrap runs to estimate 95% confidence intervals for each country’s fitted gold and total medal counts.

## 23　段落与公式 · 散点分开就足以证明分类好吗
2023_C_O_2310767 · PDF 18　前一页给投影，这一页给三维关系，再切换到单独的分类评价。

**先标明投影损失**　三维轴是降维后的空间，颜色表达难度。读图前先说明保留了多少方差。核对原稿中因子和主成分的命名是否对应同一次变换。

> The three plotted dimensions retain about 72.8% of the variance. Figure 12 shows how words of different difficulty levels overlap in that space.

**异常点提出解释，不能确认原因**　作者用一个有重复字母的常用词解释为何它可能仍然很难。例子帮助读者理解假说，却无法单独排除其他因素。

> The familiar word “mummy” falls in the difficult group. Its three occurrences of the letter m offer one possible explanation.

**从视觉印象转到量化检查**　下节给出每组数量并引入猜测次数的期望。把评价对象写清，尤其要保留未猜中时如何计分。仅凭散点间距不能判断分类准确率。

> To assess the clusters, we compare their labels with a difficulty measure based on the expected number of guesses, counting an unsolved word as seven guesses.

## 24　段落与公式 · 把模型结论译成教练能用的话
2024_C_F_2406450 · PDF 26　同一篇论文里的受众变了，段落的单位要从算法切换为场景。

**在主题行写决策**　标题和收件人之后不必再科普比赛。向教练交代这份材料能帮他识别哪类节点，比开头先宣布模型创新更合用。

> Use shifts in match momentum to decide when to protect a lead and when to change tactics.

**用情景开头，行动紧随其后**　原稿把技术水平相近与落后两种情况分段。每段只保留一个触发条件，建议用短句，避免把建议写成必胜结论。

> When the players are evenly matched, look for chances to make the opponent cover more ground while limiting your player’s running distance.

**保住建议背后的证据边界**　跑动距离与局势变化有关，不足以证明一个战术会带来翻盘。用可观察的动作结尾，保留信件的称呼和落款。

> When your player falls behind, review how far both players have been running. Use the next break to reassess fatigue and adjust the plan.
