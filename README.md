# 智绘科研 SciPlot

基于 OpenClaw 的智能科研可视化助手。上传数据 → AI 分析 → 推荐图型 → 期刊级出图，全程自动化。

## 功能

- 支持 15 种科研图型：柱状图、热力图、散点图、箱线图、小提琴图、火山图、折线图、PCA/UMAP 降维、韦恩图、生存曲线、富集分析气泡图等
- 内置 Nature / Science / Cell 三套期刊模板（配色、字体、尺寸均按期刊标准）
- 输出 300DPI 高清 PNG + 可复现 Python 源码
- 智能数据探针：自动识别数值列/分类列、p值/倍数变化，推荐最优图型

## 安装

```bash
pip install matplotlib numpy pandas openpyxl scikit-learn umap-learn scipy
```

## 使用

在 OpenClaw 中对话即可：

- 「帮我画一组柱状图，数据是这个 CSV」
- 「分析这份数据适合画什么图」
- 「画个热力图，用 Nature 模板」

## 项目结构

```
sciplot/
├── SKILL.md              # 技能定义
├── openclaw.skill.json   # 包元数据
├── backend/
│   └── sciplot.py        # Python 绘图引擎
└── tools/
    └── plot-tool.js      # OpenClaw 工具接口
```

## 作者

赵英杰 — 郑州大学 人工智能专业

## 协议

MIT
