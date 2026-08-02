# 智绘科研 SciPlot

> 科研绘图 | 数据可视化 | Nature/Science/Cell 期刊模板 | 零代码 | AI 驱动

基于 OpenClaw 的智能科研可视化助手。上传数据 → AI 分析 → 推荐图型 → 期刊级出图，全程自动化，无需编写代码。

![Demo Heatmap](images/demo_heatmap.png)

## 功能

- 🎨 **15 种科研图型**：柱状图（+误差棒+显著性标注）、热力图（+聚类）、散点图（+回归线）、箱线图、小提琴图、火山图、折线图、PCA/UMAP 降维、堆叠柱状图、气泡图、ROC 曲线、韦恩图、雷达图、生存曲线
- 📖 **三套期刊模板**：内置 Nature、Science、Cell 官方配色与版式规范，输出 300DPI 高清 PNG
- 🧠 **智能数据探针**：自动识别数值列/分类列/p 值列，智能推荐最优图型
- 📝 **可复现源码**：每张图附带完整 Python 绘图代码，方便修改与复用

## 快速开始

### 安装依赖

```bash
pip install matplotlib numpy pandas openpyxl scikit-learn umap-learn scipy
```

### 使用示例

在 OpenClaw 中直接对话：

```
帮我画一组柱状图，数据是：
gene,control,treatment
TP53,1.0,2.1
BRCA1,1.2,3.5
EGFR,0.8,1.9
MYC,2.1,4.2
KRAS,1.5,2.8
```

或者上传 Excel/CSV 文件，AI 自动分析并推荐最佳图型。

## 支持图型

| 图型 | 应用场景 |
|------|---------|
| 柱状图 | 分组比较 + 误差棒 + 显著性标注 |
| 热力图 | 基因表达矩阵 / 相关性矩阵 |
| 散点图 | 两变量关系 + 线性回归 |
| 箱线图 | 数据分布 + 离群值检测 |
| 小提琴图 | 分布形态 + 中位数 |
| 火山图 | 差异表达分析 |
| 折线图 | 时间序列 + 置信区间 |
| PCA/UMAP | 高维数据降维可视化 |
| 韦恩图 | 集合交集关系 |
| 生存曲线 | Kaplan-Meier 分析 |
| ROC 曲线 | 二分类模型评估 |
| 雷达图 | 多维指标对比 |
| 气泡图 | 三变量关系展示 |
| 堆叠柱状图 | 组成占比对比 |

## 项目结构

```
sciplot/
├── SKILL.md              # 技能定义
├── openclaw.skill.json   # 包元数据
├── backend/
│   └── sciplot.py        # Python 绘图引擎（1100+ 行）
├── tools/
│   └── plot-tool.js      # OpenClaw 工具接口
└── images/
    └── demo_heatmap.png  # 示例图
```

## 作者

**赵英杰** — 郑州大学 人工智能专业

B站 / 小红书 / 微信公众号：持续分享 AI 科研工具与教程

## 协议

MIT License — 欢迎 Star ⭐、Fork、PR
