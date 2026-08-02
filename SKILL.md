---
name: sciplot
description: "智绘科研 — 基于OpenClaw的智能科研可视化助手。用户上传科研数据，AI自动分析、推荐最优图型、生成Nature/Science/Cell期刊级图片并附可复现Python代码。"
metadata:
  openclaw:
    requires:
      bins:
        - python3
---

# 智绘科研 SciPlot Skill

## 概述

本技能将OpenClaw转变为专业的科研绘图助手。用户通过自然语言描述需求，技能自动完成：数据分析 → 图型推荐 → 期刊级出图 → 源码输出。

## 使用方式

用户只需在聊天中说出需求，例如：

- "帮我画一组柱状图，数据是这个CSV"
- "分析一下这份数据适合画什么图"
- "画个热力图，用Nature模板"
- "跟上一个图同样的数据，换成Science风格"
- "把画图的源码也给我"

## 数据格式

支持以下格式：

**1. Excel 文件（推荐）** — 直接上传 `.xlsx` 或 `.xls` 文件

**2. CSV 格式** — 逗号分隔，可以直接粘贴文本或上传 `.csv` 文件

示例格式：
```
gene,control,treatment,p_value
GAPDH,1.0,1.2,0.05
TP53,0.5,2.1,0.001
```

## 实现逻辑

### 1. 数据接收与解析
- 用户提供数据（CSV文本或文件路径）
- 技能调用 `parse_csv()` 解析数据
- 自动识别数值列和分类列

### 2. 智能分析
- 调用 `analyze_data()` 分析数据结构
- 根据行列特征推荐最适合的图型
- 向用户展示推荐结果并询问确认

### 3. 图型生成
根据用户确认的图型，调用对应函数：
- `bar_chart()` — 柱状图+误差棒+显著性标注
- `heatmap()` — 热力图+聚类
- `scatter_plot()` — 散点图+线性回归
- `box_plot()` — 箱线图+散点
- `violin_plot()` — 小提琴图
- `volcano_plot()` — 火山图
- `line_plot()` — 折线图+置信区间
- `pca_plot()` — PCA降维散点图
- `umap_plot()` — UMAP降维散点图

### 4. 模板应用
根据用户选择的期刊模板（默认Nature）应用：
- Nature: Arial/#0077BB/单栏89mm
- Science: Arial/#0000FF/单栏55mm  
- Cell: Helvetica/#3182BD/单栏85mm

### 5. 输出与交付
- PNG 300DPI 高清图
- 附带完整Python源代码（可复现）
- 保存至E盘智绘科研文件夹，也可同步至桌面

## 支持图型一览

| 类型 | 函数 | 说明 |
|------|------|------|
| 柱状图 | bar_chart | 分组柱状图+误差棒+显著性标注 |
| 热力图 | heatmap | 支持聚类排序 |
| 散点图 | scatter_plot | 含线性回归线+R值 |
| 箱线图 | box_plot | 含散点叠加 |
| 小提琴图 | violin_plot | 分布+中位数 |
| 折线图 | line_plot | 含置信区间带 |
| 火山图 | volcano_plot | 差异表达分析 |
| 堆叠柱状图 | stacked_bar | 组成占比 |
| 气泡图 | bubble_chart | 三变量散点 |
| PCA降维 | pca_plot | SVD实现 |
| UMAP降维 | umap_plot | 流形学习降维 |
| ROC曲线 | roc_curve | 二分类评估 |
| 韦恩图 | venn_diagram | 2-3组交集 |
| 雷达图 | radar_chart | 多维度对比 |
| 生存曲线 | survival_plot | Kaplan-Meier |

## 可用工具

本技能使用以下工具：
- `exec` — 调用Python绘图引擎（sciplot.py）
- `write` — 保存源码和项目文件

## 限制说明

- 数据必须为 Excel (.xlsx/.xls) 或 CSV 格式
- 不支持图像文件直接上传（需要数据可分析）
- 绘图质量受限于matplotlib引擎
