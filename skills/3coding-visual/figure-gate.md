# figures4papers 统一绘图

所有数据图、附录图、插图和含图形编码的表格通过同一入口。普通三线表沿用论文灰底表头。先读 [scientific-figure-making](../scientific-figure-making/STAGE.md)，再按图型选读 [API](../scientific-figure-making/references/api.md)、[教程](../scientific-figure-making/references/tutorials.md)、[设计](../scientific-figure-making/references/design-theory.md)、[布局](../scientific-figure-making/references/common-patterns.md) 或 [示例](../scientific-figure-making/references/demos.md)。记录所用示例及对本题的调整。保留[上游署名、版本和许可](../scientific-figure-making/NOTICE.md)。上游主要覆盖 Matplotlib 论文图。地图、三维、交互工具等超出上游适用范围时，优先用能保留证据的二维静态表示。确实需要其他工具时标出缺口，不私换入口。

1. **明确读图任务。** 在项目根写 figure-plan.json，每图一个英文文件主干。写清问题、比较对象、数据行、单位、分母、面板分工及误读风险。data 指向 data/ 或 results/ 下一个真实主文件，其他输入列入结果报告。chart 用具体图型描述。无图稿说明理由即可。
   - **照片和海报。** 先查[背景素材](visual-reference.md#背景素材)。data 填 data/ 下已核实的图像路径，chart 写素材类型，claim 写要辨认的对象，panels 写原图排法，risk 写易误认的版本或范围。免填无关的统计口径。用 imshow 等比展示、关闭坐标轴，在图像外留一行可读且可编辑的真实署名或来源，图注仍要引用。只对版面和署名做统一输出，位图本身不转矢量。禁止加虚假数据、隐形文字、装饰框或箭头来通过校验。
   - **[Memo 页脚](../5writing/task-pages.md#备忘录主题背景)。** 选择背景时同样登记 memo_art，data 指向 data/ 中留存的原图。按纸张尺寸新建白色画布，用 imshow 等比放入底部空白，图外保留可编辑来源行。声明它仅作场景提示，记录原图来源、使用依据和误认风险。插图本身无编号，用可见来源行承载署名。正文和页眉交给 LaTeX。
2. **编写并审查 code/plots.py。** 研究程序可用其他语言，绘图只用 Python + Matplotlib。先选 Agg，再载入 pyplot。用环境变量 FIGURE_OUT 指定空输出目录。校验形状、缺失值、分组和汇总口径。先按[主图与数据图指南](visual-reference.md)定版。白底、无框图例、去上右轴。按最终印刷宽度调整模板字号和轴线。优先执行已确认的项目字体和颜色，记录与上游示例的差异。跨图同一对象尽量同色，补点型、线型、位置或直标。柱图起点和边线清晰，区间说明来源。按内容选择图型，避免把所有问题都做成柱图。
3. **统一出图。** 每幅图从同一个 Figure 对象导出单页 PDF、可编辑 SVG 和白底 PNG 校样。设置 pdf.fonttype=42、svg.fonttype='none'，保留 Matplotlib 默认 SVG 元数据。本流程要求校样至少 300 dpi，密集图可用 600 dpi。只写入指定目录。禁用复制旧图、行内 TeX 绘图、写回数据和自行安装。先把无关旧图存到项目外，再执行下式。

~~~bash
python3 -B "$FLOW/scripts/workflow.py" "$P" figures --script code/plots.py
~~~

4. **对照实页。** .mcm/figures.json 记录技能版本、规则文件、计划、脚本、输入与输出指纹。论文只从 ../figures/ 引用登记的 PDF。preview 比对实编译清单，变更后重绘并重新预览。程序检查三种格式、PNG 分辨率、SVG 文本与 Matplotlib 标识、PDF 文本和 Type 3 字体等。它无法证明读过技能或图意正确。逐张查看彩色实页及灰度缩印，核实数字、图注、间距、裁切、标注碰撞、对照辨识度与不确定性。把读数与缺口写入 reports/PAGE_REVIEW.json，未识别的图补在 pages。DNA 冻结后需改图时先 rework。旧版项目要从干净副本重建，不沿用历史计划或回执。

~~~json
{
  "skill": "scientific-figure-making",
  "backend": "python",
  "export": "Full text width, PDF, editable SVG and 300 dpi PNG",
  "figures": {
    "comparison": {
      "chart": "Paired interval plot",
      "data": "results/comparison.csv",
      "claim": "Compare the proposed estimate with its baseline in each region.",
      "panels": "One row per region with the same units and a common zero.",
      "risk": "Check the paired sample counts and the interval definition."
    }
  }
}
~~~
