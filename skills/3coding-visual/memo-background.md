# Memo 整页画布

仅在[选用主题信纸](../5writing/task-pages.md#备忘录主题背景)时使用。以下函数放入项目现有的 code/plots.py，同其他图一起通过 [figures4papers](figure-gate.md) 输出。沿用已设置 Agg 的 matplotlib.pyplot 别名 plt。不要使用裁掉纸张边缘的 tight 导出。

先核对实际 PDF MediaBox。paper 为纸张宽、高的英寸数，默认 Letter。credit_xy 是以左下角为原点的相对位置，必须按本稿可用空白实测。credit 填实际来源。示例容许半个百分点的画幅舍入差，画幅明显不匹配时重新构图。检查原图像素与实印尺寸，300 dpi 校样不能补回原图细节。

~~~python
def memo_background(image_path, out, credit, credit_xy, paper=(8.5, 11)):
    """Full sheet, in inches. Place a live source line in verified quiet space."""
    art = plt.imread(image_path)
    h, w = art.shape[:2]
    if abs((w / h) / (paper[0] / paper[1]) - 1) > 0.005:
        raise ValueError("Match the image to the paper aspect ratio first")
    with plt.rc_context({"pdf.fonttype": 42, "svg.fonttype": "none",
                         "savefig.bbox": None, "figure.autolayout": False}):
        fig = plt.figure(figsize=paper, facecolor="white", layout="none")
        ax = fig.add_axes([0, 0, 1, 1])
        ax.imshow(art, aspect="auto", interpolation="none")
        ax.set_axis_off()
        fig.text(*credit_xy, credit, fontsize=9, color="#483628",
                 fontfamily="DejaVu Sans", ha="left", va="center")
        for ext in ("pdf", "svg", "png"):
            fig.savefig(out / f"memo_art.{ext}", dpi=300, facecolor="white")
        plt.close(fig)

# 在绘图入口内调用，out 是 FIGURE_OUT 对应的 Path
# memo_background(image_path, out, credit, credit_xy, paper)
~~~

按[单页挂载方法](../5writing/task-pages.md#备忘录主题背景)编译全稿。核对最终 PDF 中的背景边缘、文字可选性、相邻页、彩色与灰度效果。来源行只承担署名，仍需记录生成或取材过程并核对引用与披露。
