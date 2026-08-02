# 智绘科研 — Python绘图引擎
# SciPlot Engine v0.1
# Nature/Science/Cell 模板 + 多图型支持

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib as mpl
import numpy as np
import csv, os, json, io
from io import StringIO
from datetime import datetime
from collections import OrderedDict

try:
    import pandas as pd
    HAS_PANDAS = True
except ImportError:
    HAS_PANDAS = False

try:
    import openpyxl
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

# ========== 全局设置 ==========

import platform

# 自动检测操作系统，设置正确的路径和字体
IS_WINDOWS = platform.system() == 'Windows'

if IS_WINDOWS:
    E_DRIVE = "E:\\智绘科研"
    _FONTS = ['Microsoft YaHei', 'SimHei', 'Arial', 'DejaVu Sans']
else:
    E_DRIVE = "/mnt/e/智绘科研"
    _FONTS = ['DejaVu Sans', 'Arial', 'Helvetica', 'WenQuanYi Micro Hei']

os.makedirs(E_DRIVE, exist_ok=True)

plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = _FONTS
plt.rcParams['axes.unicode_minus'] = False

# ========== 期刊模板 ==========

TEMPLATES = {
    'nature': {
        'name': 'Nature',
        'page_width': 183,  # mm
        'col_width': 89,
        'font_family': 'Arial, Helvetica, sans-serif',
        'font_size': 7,
        'title_size': 8,
        'label_size': 7,
        'tick_size': 6,
        'legend_size': 6,
        'line_width': 0.5,
        'bar_line_width': 0.5,
        'dpi': 300,
        'colors': {
            'blue': '#0077BB',
            'orange': '#DD5228', 
            'green': '#3CB44A',
            'red': '#B23B3B',
            'purple': '#B34B8A',
            'cyan': '#55AADD',
            'yellow': '#EECC33',
            'gray': '#888888',
        },
        'colormap': 'RdBu_r',
        'axes_color': '#333333',
    },
    'science': {
        'name': 'Science',
        'page_width': 178,
        'col_width': 55,
        'font_family': 'Arial, sans-serif',
        'font_size': 7,
        'title_size': 8,
        'label_size': 7,
        'tick_size': 6,
        'legend_size': 6,
        'line_width': 0.75,
        'bar_line_width': 0.5,
        'dpi': 300,
        'colors': {
            'blue': '#0000FF',
            'orange': '#FF8C00',
            'green': '#008000',
            'red': '#CC0000',
            'purple': '#800080',
            'cyan': '#00CED1',
            'yellow': '#FFD700',
            'gray': '#808080',
        },
        'colormap': 'coolwarm',
        'axes_color': '#000000',
    },
    'cell': {
        'name': 'Cell',
        'page_width': 178,
        'col_width': 85,
        'font_family': 'Helvetica, Arial, sans-serif',
        'font_size': 7,
        'title_size': 8,
        'label_size': 7,
        'tick_size': 6,
        'legend_size': 6,
        'line_width': 0.5,
        'bar_line_width': 0.5,
        'dpi': 300,
        'colors': {
            'blue': '#3182BD',
            'orange': '#E6550D',
            'green': '#31A354',
            'red': '#DE2D26',
            'purple': '#756BB1',
            'cyan': '#74A9CF',
            'yellow': '#FEB24C',
            'gray': '#969696',
        },
        'colormap': 'YlOrRd',
        'axes_color': '#333333',
    }
}

# ========== 数据解析 ==========

def parse_csv(csv_text):
    """解析CSV文本或Excel文件路径为结构化数据"""
    # Excel文件自动转CSV
    if os.path.exists(csv_text):
        ext = os.path.splitext(csv_text)[1].lower()
        if ext in ('.xlsx', '.xls'):
            if not HAS_PANDAS:
                raise ImportError("请安装 pandas 和 openpyxl: pip3 install pandas openpyxl")
            df = pd.read_excel(csv_text, engine='openpyxl' if ext == '.xlsx' else 'xlrd')
            csv_text = df.to_csv(index=False)
        else:
            with open(csv_text, 'r') as f:
                csv_text = f.read()
    reader = csv.DictReader(StringIO(csv_text))
    data = list(reader)
    if not data:
        return None, []
    columns = list(data[0].keys())
    # 自动识别数值列和分类列
    numeric_cols = []
    cat_cols = []
    for col in columns:
        try:
            float(data[0][col])
            numeric_cols.append(col)
        except (ValueError, TypeError):
            cat_cols.append(col)
    return data, columns

def data_to_array(data, col):
    """提取某一列的数值"""
    return np.array([float(row[col]) for row in data])

def data_to_groups(data, cat_col, val_col):
    """按分类列分组"""
    groups = OrderedDict()
    for row in data:
        key = row[cat_col]
        if key not in groups:
            groups[key] = []
        groups[key].append(float(row[val_col]))
    return groups

# ========== 绘图函数 ==========

def _apply_template(ax, template_name='nature'):
    """应用期刊模板样式到坐标轴"""
    t = TEMPLATES.get(template_name, TEMPLATES['nature'])
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    ax.spines['bottom'].set_linewidth(t['line_width'])
    ax.spines['left'].set_linewidth(t['line_width'])
    ax.spines['bottom'].set_color(t['axes_color'])
    ax.spines['left'].set_color(t['axes_color'])
    ax.tick_params(axis='both', labelsize=t['tick_size'], colors=t['axes_color'])
    ax.xaxis.label.set_size(t['label_size'])
    ax.yaxis.label.set_size(t['label_size'])
    ax.xaxis.label.set_color(t['axes_color'])
    ax.yaxis.label.set_color(t['axes_color'])
    if ax.title:
        ax.title.set_size(t['title_size'])
    if ax.get_legend():
        for text in ax.get_legend().get_texts():
            text.set_fontsize(t['legend_size'])

def get_colors(n, template_name='nature'):
    """获取模板配色"""
    t = TEMPLATES.get(template_name, TEMPLATES['nature'])
    cols = list(t['colors'].values())
    return (cols * ((n // len(cols)) + 2))[:n]

# ---- 柱状图 ----

def bar_chart(csv_data, cat_col, val_col, group_col=None, 
              template='nature', title='', xlabel='', ylabel='',
              significance=None, output=None):
    """生成柱状图"""
    data, cols = parse_csv(csv_data)
    t = TEMPLATES.get(template, TEMPLATES['nature'])
    
    if group_col and group_col in cols:
        # 分组柱状图
        groups = OrderedDict()
        for row in data:
            g = row[group_col]
            if g not in groups:
                groups[g] = OrderedDict()
            c = row[cat_col]
            groups[g][c] = float(row[val_col])
        
        categories = list(list(groups.values())[0].keys())
        n_groups = len(groups)
        n_cats = len(categories)
        
        fig, ax = plt.subplots(figsize=(3.5, 3), dpi=t['dpi'])
        x = np.arange(n_cats)
        w = 0.8 / n_groups
        colors = get_colors(n_groups, template)
        
        for i, (gname, gdata) in enumerate(groups.items()):
            vals = [gdata.get(c, 0) for c in categories]
            ax.bar(x + i*w - 0.4 + w/2, vals, w, label=gname, 
                   color=colors[i], edgecolor='white', linewidth=0.5)
        
        ax.set_xticks(x)
        ax.set_xticklabels(categories, fontsize=t['tick_size'], rotation=30, ha='right')
        ax.set_ylabel(ylabel or val_col, fontsize=t['label_size'])
        ax.legend(fontsize=t['legend_size'], frameon=False)
    else:
        # 简单柱状图
        groups = data_to_groups(data, cat_col, val_col)
        categories = list(groups.keys())
        means = [np.mean(groups[c]) for c in categories]
        stds = [np.std(groups[c]) for c in categories]
        n = len(categories)
        
        fig, ax = plt.subplots(figsize=(3.5, 3), dpi=t['dpi'])
        colors = get_colors(n, template)
        bars = ax.bar(range(n), means, yerr=stds, capsize=3, 
                       color=colors, edgecolor='black', linewidth=0.3)
        ax.set_xticks(range(n))
        ax.set_xticklabels(categories, fontsize=t['tick_size'], rotation=20, ha='right')
        ax.set_ylabel(ylabel or val_col, fontsize=t['label_size'])
        
        # 显著性标注
        if significance:
            for i, p in enumerate(significance):
                if p < 0.001:
                    ax.text(i, means[i] + stds[i] + max(stds)*0.15, '***', ha='center', fontsize=8)
                elif p < 0.01:
                    ax.text(i, means[i] + stds[i] + max(stds)*0.15, '**', ha='center', fontsize=8)
                elif p < 0.05:
                    ax.text(i, means[i] + stds[i] + max(stds)*0.15, '*', ha='center', fontsize=8)
    
    if title:
        ax.set_title(title, fontsize=t['title_size'], pad=8)
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=t['label_size'])
    
    _apply_template(ax, template)
    plt.tight_layout()
    
    return _save_fig(fig, 'bar_chart', output)

# ---- 热力图 ----

def heatmap(csv_data, row_col, col_col, val_col,
            template='nature', title='', cluster=True, output=None):
    """生成热力图"""
    data, cols = parse_csv(csv_data)
    t = TEMPLATES.get(template, TEMPLATES['nature'])
    
    # 构建矩阵
    rows = list(OrderedDict.fromkeys([r[row_col] for r in data]))
    cols_h = list(OrderedDict.fromkeys([r[col_col] for r in data]))
    matrix = np.zeros((len(rows), len(cols_h)))
    lookup = {(r[row_col], r[col_col]): float(r[val_col]) for r in data}
    for i, r in enumerate(rows):
        for j, c in enumerate(cols_h):
            matrix[i, j] = lookup.get((r, c), 0)
    
    # 简单聚类（按行均值排序）
    if cluster:
        row_order = np.argsort(np.mean(matrix, axis=1))[::-1]
        matrix = matrix[row_order]
        rows = [rows[i] for i in row_order]
    
    # 图尺寸根据模板列宽等比缩放
    fig_w = max(2.5, t['col_width'] / 25.4)  # mm转inch，最小2.5
    fig_h = fig_w * 0.8
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), dpi=t['dpi'])
    cmap = t['colormap']
    im = ax.imshow(matrix, cmap=cmap, aspect='auto', interpolation='nearest')
    
    # Colorbar
    cbar = plt.colorbar(im, ax=ax, shrink=0.8, pad=0.02)
    cbar.ax.tick_params(labelsize=t['tick_size'])
    
    # Labels
    ax.set_xticks(range(len(cols_h)))
    ax.set_xticklabels(cols_h, fontsize=t['tick_size'], rotation=45, ha='right')
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(rows, fontsize=t['tick_size'])
    
    # 添加数值
    for i in range(len(rows)):
        for j in range(len(cols_h)):
            val = matrix[i, j]
            color = 'white' if abs(val) > np.max(np.abs(matrix))*0.6 else 'black'
            ax.text(j, i, f'{val:.1f}', ha='center', va='center', 
                    fontsize=5, color=color)
    
    if title:
        ax.set_title(title, fontsize=t['title_size'], pad=8)
    
    _apply_template(ax, template)
    plt.tight_layout()
    
    return _save_fig(fig, 'heatmap', output)

# ---- 散点图 ----

def scatter_plot(csv_data, x_col, y_col, group_col=None,
                 template='nature', title='', regression=True, output=None):
    """生成散点图"""
    data, cols = parse_csv(csv_data)
    t = TEMPLATES.get(template, TEMPLATES['nature'])
    
    fig, ax = plt.subplots(figsize=(3.5, 3), dpi=t['dpi'])
    
    if group_col and group_col in cols:
        groups = data_to_groups(data, group_col, x_col)
        colors = get_colors(len(groups), template)
        for i, (gname, _) in enumerate(groups.items()):
            mask = [r[group_col] == gname for r in data]
            x = np.array([float(data[j][x_col]) for j in range(len(data)) if mask[j]])
            y = np.array([float(data[j][y_col]) for j in range(len(data)) if mask[j]])
            ax.scatter(x, y, s=15, c=colors[i], label=gname, alpha=0.7, edgecolors='black', linewidth=0.3)
        ax.legend(fontsize=t['legend_size'], frameon=False)
    else:
        x = data_to_array(data, x_col)
        y = data_to_array(data, y_col)
        ax.scatter(x, y, s=15, c=t['colors']['blue'], alpha=0.7, edgecolors='black', linewidth=0.3)
        
        if regression:
            z = np.polyfit(x, y, 1)
            p = np.poly1d(z)
            x_line = np.linspace(min(x), max(x), 100)
            ax.plot(x_line, p(x_line), color=t['colors']['orange'], linewidth=1.5)
            r_val = np.corrcoef(x, y)[0, 1]
            ax.text(0.05, 0.95, f'R = {r_val:.3f}', transform=ax.transAxes, 
                    fontsize=t['legend_size'], va='top', fontstyle='italic')
    
    ax.set_xlabel(x_col, fontsize=t['label_size'])
    ax.set_ylabel(y_col, fontsize=t['label_size'])
    
    if title:
        ax.set_title(title, fontsize=t['title_size'], pad=8)
    
    _apply_template(ax, template)
    plt.tight_layout()
    
    return _save_fig(fig, 'scatter', output)

# ---- 箱线图 ----

def box_plot(csv_data, cat_col, val_col, show_points=True,
             template='nature', title='', output=None):
    """生成箱线图"""
    data, cols = parse_csv(csv_data)
    t = TEMPLATES.get(template, TEMPLATES['nature'])
    groups = data_to_groups(data, cat_col, val_col)
    categories = list(groups.keys())
    values = [groups[c] for c in categories]
    
    fig, ax = plt.subplots(figsize=(4, 3), dpi=t['dpi'])
    colors = get_colors(len(categories), template)
    
    bp = ax.boxplot(values, patch_artist=True, widths=0.5,
                     medianprops={'color': t['colors']['red'], 'linewidth': 1.5},
                     whiskerprops={'linewidth': t['line_width']},
                     capprops={'linewidth': t['line_width']})
    
    for patch, color in zip(bp['boxes'], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)
        patch.set_edgecolor('black')
        patch.set_linewidth(0.5)
    
    if show_points:
        for i, vals in enumerate(values):
            x = np.random.normal(i+1, 0.04, size=len(vals))
            ax.scatter(x, vals, s=12, c=colors[i], alpha=0.6, edgecolors='black', linewidth=0.2, zorder=5)
    
    ax.set_xticklabels(categories, fontsize=t['tick_size'], rotation=20, ha='right')
    ax.set_ylabel(val_col, fontsize=t['label_size'])
    
    if title:
        ax.set_title(title, fontsize=t['title_size'], pad=8)
    
    _apply_template(ax, template)
    plt.tight_layout()
    
    return _save_fig(fig, 'boxplot', output)

# ---- 折线图 ----

def line_plot(csv_data, x_col, y_col, group_col=None,
              template='nature', title='', confidence=True, output=None):
    """生成折线图"""
    data, cols = parse_csv(csv_data)
    t = TEMPLATES.get(template, TEMPLATES['nature'])
    
    fig, ax = plt.subplots(figsize=(3.5, 3), dpi=t['dpi'])
    
    if group_col and group_col in cols:
        groups = data_to_groups(data, group_col, y_col)
        colors = get_colors(len(groups), template)
        x_vals = data_to_array(data, x_col)
        
        for i, (gname, yvals) in enumerate(groups.items()):
            # Get unique x values and mean y for this group
            x_unique = sorted(set(x_vals))
            y_mean = []
            y_std = []
            for xv in x_unique:
                mask = [float(data[j][x_col]) == xv and data[j][group_col] == gname 
                       for j in range(len(data))]
                pts = [float(data[j][y_col]) for j in range(len(data)) if mask[j]]
                if pts:
                    y_mean.append(np.mean(pts))
                    y_std.append(np.std(pts))
            
            y_mean = np.array(y_mean)
            y_std = np.array(y_std)
            x_unique = np.array(x_unique[:len(y_mean)])
            
            if confidence and len(y_std) > 0:
                ax.fill_between(x_unique, y_mean-y_std, y_mean+y_std, 
                               color=colors[i], alpha=0.15)
            ax.plot(x_unique, y_mean, color=colors[i], linewidth=1.5, label=gname,
                    marker='o', markersize=4)
        
        ax.legend(fontsize=t['legend_size'], frameon=False)
    else:
        x = data_to_array(data, x_col)
        y = data_to_array(data, y_col)
        # Sort by x
        order = np.argsort(x)
        x, y = x[order], y[order]
        ax.plot(x, y, color=t['colors']['blue'], linewidth=1.5,
                marker='o', markersize=4)
    
    ax.set_xlabel(x_col, fontsize=t['label_size'])
    ax.set_ylabel(y_col, fontsize=t['label_size'])
    
    if title:
        ax.set_title(title, fontsize=t['title_size'], pad=8)
    
    _apply_template(ax, template)
    plt.tight_layout()
    
    return _save_fig(fig, 'lineplot', output)

# ---- 火山图 ----

def volcano_plot(csv_data, gene_col, log2fc_col, pval_col,
                 template='nature', title='', 
                 fc_threshold=1.0, p_threshold=0.05, output=None):
    """生成火山图"""
    data, cols = parse_csv(csv_data)
    t = TEMPLATES.get(template, TEMPLATES['nature'])
    
    log2fc = data_to_array(data, log2fc_col)
    pvals = data_to_array(data, pval_col)
    neg_log10p = -np.log10(pvals)
    genes = [row[gene_col] for row in data]
    
    fig, ax = plt.subplots(figsize=(4, 3.5), dpi=t['dpi'])
    
    # 分类着色
    colors_v = []
    for i in range(len(data)):
        if pvals[i] < p_threshold and abs(log2fc[i]) > fc_threshold:
            if log2fc[i] > 0:
                colors_v.append(t['colors']['red'])
            else:
                colors_v.append(t['colors']['blue'])
        else:
            colors_v.append('#CCCCCC')
    
    ax.scatter(log2fc, neg_log10p, c=colors_v, s=15, alpha=0.6, 
               edgecolors='black', linewidth=0.2)
    
    # 阈值线
    ax.axhline(-np.log10(p_threshold), color='gray', linestyle='--', linewidth=0.5, alpha=0.5)
    ax.axvline(fc_threshold, color='gray', linestyle='--', linewidth=0.5, alpha=0.5)
    ax.axvline(-fc_threshold, color='gray', linestyle='--', linewidth=0.5, alpha=0.5)
    
    # 标注显著基因
    for i, g in enumerate(genes):
        if pvals[i] < p_threshold * 0.01 and abs(log2fc[i]) > fc_threshold * 2:
            ax.annotate(g, (log2fc[i], neg_log10p[i]), fontsize=5, ha='center', va='bottom')
    
    ax.set_xlabel(f'Log₂ Fold Change', fontsize=t['label_size'])
    ax.set_ylabel('-Log₁₀(p-value)', fontsize=t['label_size'])
    
    if title:
        ax.set_title(title, fontsize=t['title_size'], pad=8)
    
    _apply_template(ax, template)
    plt.tight_layout()
    
    return _save_fig(fig, 'volcano', output)

# ---- 小提琴图 ----

def violin_plot(csv_data, cat_col, val_col, template='nature', title='', output=None):
    """生成小提琴图"""
    data, cols = parse_csv(csv_data)
    t = TEMPLATES.get(template, TEMPLATES['nature'])
    groups = data_to_groups(data, cat_col, val_col)
    categories = list(groups.keys())
    values = [groups[c] for c in categories]
    
    fig, ax = plt.subplots(figsize=(4, 3), dpi=t['dpi'])
    colors = get_colors(len(categories), template)
    
    parts = ax.violinplot(values, showmedians=False, showextrema=False)
    for i, pc in enumerate(parts['bodies']):
        pc.set_facecolor(colors[i % len(colors)])
        pc.set_alpha(0.7)
        pc.set_edgecolor('black')
        pc.set_linewidth(0.5)
    
    # 添加箱线图元素
    for i, vals in enumerate(values):
        pos = i + 1
        stats = {'q1': np.percentile(vals, 25), 'median': np.median(vals), 'q3': np.percentile(vals, 75)}
        ax.plot([pos-0.2, pos+0.2], [stats['median'], stats['median']], 
                color=t['colors']['red'], linewidth=2)
        ax.plot([pos-0.1, pos+0.1], [stats['q1'], stats['q1']], 
                color='black', linewidth=0.8)
        ax.plot([pos-0.1, pos+0.1], [stats['q3'], stats['q3']], 
                color='black', linewidth=0.8)
    
    ax.set_xticks(range(1, len(categories)+1))
    ax.set_xticklabels(categories, fontsize=t['tick_size'], rotation=20, ha='right')
    ax.set_ylabel(val_col, fontsize=t['label_size'])
    
    if title:
        ax.set_title(title, fontsize=t['title_size'], pad=8)
    
    _apply_template(ax, template)
    plt.tight_layout()
    
    return _save_fig(fig, 'violin', output)

# ========== 保存与输出 ==========

def _save_fig(fig, name, output=None):
    """保存图片并生成报告"""
    if output:
        outpath = output
    else:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        outpath = os.path.join(E_DRIVE, f'{name}_{timestamp}.png')
    
    fig.savefig(outpath, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    
    # 同时保存源码
    # (源码由调用方提供)
    
    return outpath

def save_source_code(code, name):
    """保存可复现的Python代码"""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    outpath = os.path.join(E_DRIVE, f'{name}_{timestamp}.py')
    with open(outpath, 'w') as f:
        f.write(code)
    return outpath

# ========== 数据探针 ==========

def analyze_data(csv_text):
    """自动分析数据特征并推荐图型（v2.0 - 智能引擎）"""
    data, cols = parse_csv(csv_text)
    if not data:
        return {"error": "数据为空"}
    
    numeric_cols = []
    cat_cols = []
    for col in cols:
        try:
            float(data[0][col])
            numeric_cols.append(col)
        except:
            cat_cols.append(col)
    
    n_rows = len(data)
    n_num = len(numeric_cols)
    n_cat = len(cat_cols)
    
    unique_counts = {}
    for c in cols:
        unique_counts[c] = len(set(row[c] for row in data))
    
    has_pvalue = any('p' in c.lower() for c in numeric_cols)
    has_fc = any('fc' in c.lower() or 'fold' in c.lower() or 'log2' in c.lower() for c in numeric_cols)
    
    recommendations = []
    
    if has_pvalue and has_fc and n_num >= 2:
        fc_col = next(c for c in numeric_cols if 'fc' in c.lower() or 'fold' in c.lower() or 'log2' in c.lower())
        p_col = next(c for c in numeric_cols if 'p' in c.lower())
        recommendations.append({
            'type': 'volcano', 'priority': 1,
            'name': '火山图 (Volcano Plot)',
            'desc': '展示log2FC与p-value的差异表达分布',
            'reason': '检测到log2FC和p-value列，火山图是最经典的差异表达可视化方式',
            'cols': {'gene_col': cat_cols[0] if cat_cols else cols[0], 'log2fc_col': fc_col, 'pval_col': p_col}
        })
    
    if n_cat >= 2 and n_num >= 1:
        recommendations.append({
            'type': 'heatmap', 'priority': 2,
            'name': '热力图 (Heatmap)',
            'desc': f'展示{cat_cols[0]}x{cat_cols[1]}的{numeric_cols[0]}模式',
            'reason': '两个分类维度加一个数值列，热力图能直观展示交叉模式',
            'cols': {'row_col': cat_cols[0], 'col_col': cat_cols[1], 'val_col': numeric_cols[0]}
        })
    
    if n_num >= 1 and n_cat >= 1:
        n_cats = unique_counts.get(cat_cols[0], 0)
        if 2 <= n_cats <= 20:
            recommendations.append({
                'type': 'box_plot', 'priority': 4,
                'name': '箱线图+散点 (Box Plot)',
                'desc': f'展示{cat_cols[0]}各组的{numeric_cols[0]}分布',
                'reason': f'{cat_cols[0]}有{n_cats}个组，箱线图能清晰展示各组分布',
                'cols': {'cat_col': cat_cols[0], 'val_col': numeric_cols[0]}
            })
        if n_cats <= 15:
            recommendations.append({
                'type': 'bar_chart', 'priority': 3,
                'name': '柱状图+误差棒 (Bar Chart)',
                'desc': f'{cat_cols[0]}各组的{numeric_cols[0]}均值对比',
                'reason': '单数值列加分类变量，柱状图是最直接的对比方式',
                'cols': {'cat_col': cat_cols[0], 'val_col': numeric_cols[0]}
            })
    
    if n_num >= 2:
        recommendations.append({
            'type': 'scatter', 'priority': 6,
            'name': '散点图+回归线 (Scatter Plot)',
            'desc': f'{numeric_cols[0]}与{numeric_cols[1]}的相关性',
            'reason': '两个连续变量适合用散点图观察相关性',
            'cols': {'x_col': numeric_cols[0], 'y_col': numeric_cols[1]}
        })
    
    # 多数值列时推荐降维图（PCA/UMAP）
    if n_num >= 4 and n_rows >= 5:
        recommendations.append({
            'type': 'pca', 'priority': 5,
            'name': 'PCA降维 (Principal Component Analysis)',
            'desc': f'{n_num}个变量的PCA降维可视化',
            'reason': f'检测到{n_num}个数值变量，PCA能揭示样本间的潜在结构',
            'cols': {'group_col': cat_cols[0] if cat_cols else None}
        })
        if n_rows >= 15:
            recommendations.append({
                'type': 'umap', 'priority': 5,
                'name': 'UMAP降维 (Uniform Manifold Approximation)',
                'desc': f'{n_num}个变量的UMAP流形降维',
                'reason': '样本数充足，UMAP能更清晰地揭示非线性聚类结构',
                'cols': {'group_col': cat_cols[0] if cat_cols else None}
            })
    
    recommendations.sort(key=lambda x: x['priority']) 

    
    summary_parts = []
    summary_parts.append(f'数据集共{n_rows}行，{n_num}个数值列，{n_cat}个分类列')
    if has_pvalue:
        summary_parts.append('检测到p值列')
    if has_fc:
        summary_parts.append('检测到倍数变化列')
    
    return {
        "rows": n_rows,
        "columns": cols,
        "numeric_cols": numeric_cols,
        "cat_cols": cat_cols,
        "data_summary": '，'.join(summary_parts),
        "top_recommendation": recommendations[0] if recommendations else None,
        "recommendations": recommendations
    }

# ========== 批量生成 ==========

def explain_recommendation(recommendation):
    """将推荐结果转成自然语言描述"""
    if not recommendation:
        return "无法从数据中推断合适的图型，请描述你希望展示什么。"
    
    t = recommendation['type']
    lines = []
    lines.append(f"📊 **{recommendation['name']}**")
    lines.append(f"{recommendation['desc']}")
    lines.append(f"🎯 推荐理由：{recommendation['reason']}")
    
    tips = {
        'volcano': '💡 横轴log2FC表示变化幅度，纵轴-log10(p)表示显著性，右上角=显著上调基因',
        'heatmap': '💡 颜色越深表示值越高，行和列会自动聚类便于发现模式',
        'bar_chart': '💡 柱高表示均值，误差棒表示标准差，支持自动标注显著性星号',
        'scatter': '💡 附带线性回归线和R值，可用于评估两个变量的相关性强度',
        'box_plot': '💡 箱体表示四分位距，中位线用红色标注，散点为每个数据点',
        'bubble': '💡 气泡大小表示第三维度，适合展示三维数据',
        'radar': '💡 每个维度一个轴，面积越大表示综合表现越好',
        'stacked_bar': '💡 每种颜色代表一个组份，柱高总和为100%',
        'violin': '💡 宽度表示密度，比箱线图包含更多分布信息',
    }
    if t in tips:
        lines.append(tips[t])
    
    return '\\n'.join(lines)


def batch_generate(csv_text, template='nature'):
    """根据数据自动生成最优图型"""
    analysis = analyze_data(csv_text)
    if "error" in analysis:
        return analysis
    
    results = {}
    for rec in analysis['recommendations'][:3]:
        chart_type = rec['type']
        cols = rec.get('cols', {})
        try:
            if chart_type == 'bar_chart':
                out = bar_chart(csv_text, cols['cat_col'], cols['val_col'], template=template)
            elif chart_type == 'box_plot':
                out = box_plot(csv_text, cols['cat_col'], cols['val_col'], template=template)
            elif chart_type == 'violin':
                out = violin_plot(csv_text, cols['cat_col'], cols['val_col'], template=template)
            elif chart_type == 'scatter':
                out = scatter_plot(csv_text, cols['x_col'], cols['y_col'], template=template)
            elif chart_type == 'heatmap':
                out = heatmap(csv_text, cols['row_col'], cols['col_col'], cols['val_col'], template=template)
            elif chart_type == 'volcano':
                out = volcano_plot(csv_text, cols['gene_col'], cols['log2fc_col'], cols['pval_col'], template=template)
            elif chart_type == 'bubble':
                out = bubble_chart(csv_text, cols['x_col'], cols['y_col'], cols['size_col'], color_col=cols.get('color_col'), template=template)
            elif chart_type == 'radar':
                out = radar_chart(csv_text, cols['group_col'], cols['var_col'], cols['val_col'], template=template)
            elif chart_type == 'stacked_bar':
                out = stacked_bar(csv_text, cols['cat_col'], cols['val_col'], cols['stack_col'], template=template)
            results[chart_type] = out
        except Exception as e:
            results[chart_type] = f"Error: {str(e)}"
    
    return {"analysis": analysis, "figures": results}

# ---- ROC曲线 ----

def roc_curve(csv_data, score_col, label_col, template='nature', title='', output=None):
    """生成ROC曲线"""
    data, cols = parse_csv(csv_data)
    from sklearn.metrics import roc_curve as sk_roc, auc
    t = TEMPLATES.get(template, TEMPLATES['nature'])
    
    scores = data_to_array(data, score_col)
    labels = data_to_array(data, label_col)
    
    fpr, tpr, _ = sk_roc(labels, scores)
    roc_auc = auc(fpr, tpr)
    
    fig, ax = plt.subplots(figsize=(3.5, 3.5), dpi=t['dpi'])
    ax.plot(fpr, tpr, color=t['colors']['blue'], linewidth=1.5, 
            label=f'AUC = {roc_auc:.3f}')
    ax.plot([0, 1], [0, 1], 'k--', linewidth=0.5, alpha=0.5)
    ax.set_xlabel('False Positive Rate', fontsize=t['label_size'])
    ax.set_ylabel('True Positive Rate', fontsize=t['label_size'])
    ax.legend(fontsize=t['legend_size'], frameon=False, loc='lower right')
    ax.set_xlim([-0.02, 1.02])
    ax.set_ylim([-0.02, 1.02])
    
    if title:
        ax.set_title(title, fontsize=t['title_size'], pad=8)
    
    _apply_template(ax, template)
    plt.tight_layout()
    return _save_fig(fig, 'roc', output)


# ---- 堆叠柱状图 ----

def stacked_bar(csv_data, cat_col, val_col, stack_col, template='nature', title='', output=None):
    """生成堆叠柱状图"""
    data, cols = parse_csv(csv_data)
    t = TEMPLATES.get(template, TEMPLATES['nature'])
    
    categories = list(OrderedDict.fromkeys([r[cat_col] for r in data]))
    stacks = list(OrderedDict.fromkeys([r[stack_col] for r in data]))
    
    # Build stacked values
    values = np.zeros((len(categories), len(stacks)))
    for i, cat in enumerate(categories):
        for j, st in enumerate(stacks):
            vals = [float(r[val_col]) for r in data if r[cat_col]==cat and r[stack_col]==st]
            values[i, j] = sum(vals) if vals else 0
    
    # Normalize to percentages
    totals = values.sum(axis=1)
    pcts = values / totals[:, np.newaxis] * 100
    
    fig, ax = plt.subplots(figsize=(4, 3.5), dpi=t['dpi'])
    colors = get_colors(len(stacks), template)
    bottom = np.zeros(len(categories))
    
    for j in range(len(stacks)):
        ax.bar(categories, pcts[:, j], bottom=bottom, label=stacks[j],
               color=colors[j], edgecolor='white', linewidth=0.3)
        bottom += pcts[:, j]
    
    ax.set_ylabel('Percentage (%)', fontsize=t['label_size'])
    ax.legend(fontsize=t['legend_size'], frameon=False, loc='upper right')
    
    if title:
        ax.set_title(title, fontsize=t['title_size'], pad=8)
    
    _apply_template(ax, template)
    plt.tight_layout()
    return _save_fig(fig, 'stacked_bar', output)


# ---- 气泡图 ----

def bubble_chart(csv_data, x_col, y_col, size_col, color_col=None,
                 template='nature', title='', output=None):
    """生成气泡图"""
    data, cols = parse_csv(csv_data)
    t = TEMPLATES.get(template, TEMPLATES['nature'])
    
    x = data_to_array(data, x_col)
    y = data_to_array(data, y_col)
    sizes = data_to_array(data, size_col)
    
    fig, ax = plt.subplots(figsize=(4, 3.5), dpi=t['dpi'])
    
    if color_col and color_col in cols:
        groups = data_to_groups(data, color_col, x_col)
        colors = get_colors(len(groups), template)
        for i, (gname, _) in enumerate(groups.items()):
            mask = [r[color_col] == gname for r in data]
            xg = np.array([float(data[j][x_col]) for j in range(len(data)) if mask[j]])
            yg = np.array([float(data[j][y_col]) for j in range(len(data)) if mask[j]])
            sg = np.array([float(data[j][size_col]) for j in range(len(data)) if mask[j]])
            ax.scatter(xg, yg, s=sg*5, c=colors[i], alpha=0.6, label=gname,
                      edgecolors='black', linewidth=0.3)
        ax.legend(fontsize=t['legend_size'], frameon=False)
    else:
        ax.scatter(x, y, s=sizes*5, c=t['colors']['blue'], alpha=0.6,
                  edgecolors='black', linewidth=0.3)
    
    ax.set_xlabel(x_col, fontsize=t['label_size'])
    ax.set_ylabel(y_col, fontsize=t['label_size'])
    
    if title:
        ax.set_title(title, fontsize=t['title_size'], pad=8)
    
    _apply_template(ax, template)
    plt.tight_layout()
    return _save_fig(fig, 'bubble', output)


# ---- 雷达图 ----

def radar_chart(csv_data, group_col, var_col, val_col, template='nature', title='', output=None):
    """生成雷达图"""
    data, cols = parse_csv(csv_data)
    t = TEMPLATES.get(template, TEMPLATES['nature'])
    
    groups = list(OrderedDict.fromkeys([r[group_col] for r in data]))
    variables = list(OrderedDict.fromkeys([r[var_col] for r in data]))
    n_vars = len(variables)
    
    fig, ax = plt.subplots(figsize=(4, 4), dpi=t['dpi'], subplot_kw=dict(polar=True))
    colors = get_colors(len(groups), template)
    angles = np.linspace(0, 2*np.pi, n_vars, endpoint=False).tolist()
    angles += angles[:1]
    
    for i, gname in enumerate(groups):
        vals = []
        for var in variables:
            matching = [float(r[val_col]) for r in data if r[group_col]==gname and r[var_col]==var]
            vals.append(matching[0] if matching else 0)
        vals += vals[:1]
        ax.plot(angles, vals, 'o-', linewidth=1.5, label=gname, color=colors[i])
        ax.fill(angles, vals, alpha=0.1, color=colors[i])
    
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(variables, fontsize=7)
    ax.legend(fontsize=t['legend_size'], loc='upper right', bbox_to_anchor=(1.3, 1.0))
    
    if title:
        ax.set_title(title, fontsize=t['title_size'], pad=15)
    
    plt.tight_layout()
    return _save_fig(fig, 'radar', output)


# ---- 山脊图（Ridge Plot） ----

def ridge_plot(csv_data, cat_col, val_col, template='nature', title='', output=None):
    """生成山脊图"""
    data, cols = parse_csv(csv_data)
    t = TEMPLATES.get(template, TEMPLATES['nature'])
    groups = data_to_groups(data, cat_col, val_col)
    categories = list(groups.keys())
    n = len(categories)
    
    fig_w = max(2.5, t['col_width'] / 25.4)
    fig, ax = plt.subplots(figsize=(fig_w, fig_w * 0.9), dpi=t['dpi'])
    colors = get_colors(n, template)
    
    for i, cat in enumerate(categories):
        vals = np.array(groups[cat])
        if len(vals) < 2:
            continue
        kde_x = np.linspace(min(vals)-0.5, max(vals)+0.5, 100)
        from scipy.stats import gaussian_kde
        try:
            kde = gaussian_kde(vals)
            kde_y = kde(kde_x)
            kde_y = kde_y / max(kde_y) * 0.8
            ax.fill_between(kde_x, i, i + kde_y, color=colors[i], alpha=0.6)
            ax.plot(kde_x, i + kde_y, color=colors[i], linewidth=1)
        except:
            pass
    
    ax.set_yticks(range(n))
    ax.set_yticklabels(categories, fontsize=t['tick_size'])
    ax.set_ylabel(cat_col, fontsize=t['label_size'])
    
    if title:
        ax.set_title(title, fontsize=t['title_size'], pad=8)
    
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    plt.tight_layout()
    return _save_fig(fig, 'ridge', output)


# ---- PCA降维图 ----

def pca_plot(csv_data, *val_cols, group_col=None, template='nature', title='', output=None):
    """生成PCA降维图（不依赖scikit-learn，使用numpy实现SVD）"""
    data, cols = parse_csv(csv_data)
    t = TEMPLATES.get(template, TEMPLATES['nature'])
    
    # 如果没指定数值列，用所有数值列
    all_numeric = [c for c in cols if c != group_col]
    try:
        [float(data[0][c]) for c in all_numeric]
    except:
        all_numeric = [c for c in all_numeric if c not in ['sample','id','label']]
    
    val_cols_used = list(val_cols) if val_cols else all_numeric[:min(10, len(all_numeric))]
    
    # 构建矩阵
    X = np.array([[float(row[c]) for c in val_cols_used] for row in data])
    
    # 标准化
    X_mean = np.mean(X, axis=0)
    X_std = np.std(X, axis=0)
    X_std[X_std == 0] = 1
    X_norm = (X - X_mean) / X_std
    
    # SVD实现PCA
    U, S, Vt = np.linalg.svd(X_norm, full_matrices=False)
    
    # 只取前2个主成分
    pc1 = U[:, 0] * S[0]
    pc2 = U[:, 1] * S[1]
    
    # 计算方差解释比例
    var_explained = S**2 / sum(S**2)
    
    fig, ax = plt.subplots(figsize=(4, 3.5), dpi=t['dpi'])
    
    if group_col and group_col in cols:
        groups = list(set(row[group_col] for row in data))
        colors = get_colors(len(groups), template)
        for i, gname in enumerate(groups):
            mask = [row[group_col] == gname for row in data]
            idx = [j for j, m in enumerate(mask) if m]
            ax.scatter(pc1[idx], pc2[idx], s=30, c=colors[i], label=gname,
                      alpha=0.7, edgecolors='black', linewidth=0.3)
            # 标注中心
            cx, cy = np.mean(pc1[idx]), np.mean(pc2[idx])
            ax.annotate(gname, (cx, cy), fontsize=7, ha='center', va='bottom',
                       fontweight='bold')
        ax.legend(fontsize=t['legend_size'], frameon=False)
    else:
        ax.scatter(pc1, pc2, s=30, c=t['colors']['blue'], alpha=0.7,
                  edgecolors='black', linewidth=0.3)
        # 标注样本名
        for i, row in enumerate(data):
            label = row.get(cols[0], str(i))
            ax.annotate(label, (pc1[i], pc2[i]), fontsize=5, ha='center', va='bottom')
    
    ax.set_xlabel(f'PC1 ({var_explained[0]*100:.1f}%)', fontsize=t['label_size'])
    ax.set_ylabel(f'PC2 ({var_explained[1]*100:.1f}%)', fontsize=t['label_size'])
    
    if title:
        ax.set_title(title, fontsize=t['title_size'], pad=8)
    
    _apply_template(ax, template)
    plt.tight_layout()
    return _save_fig(fig, 'pca', output)


# ---- UMAP降维图 ----

def umap_plot(csv_data, *val_cols, group_col=None, template='nature', title='',
              n_neighbors=15, min_dist=0.1, seed=42, output=None):
    """生成UMAP降维图"""
    try:
        import umap
    except ImportError:
        raise ImportError("请安装 umap-learn: pip3 install umap-learn")
    
    data, cols = parse_csv(csv_data)
    t = TEMPLATES.get(template, TEMPLATES['nature'])
    
    # 自动选择数值列
    all_numeric = [c for c in cols if c != group_col]
    try:
        [float(data[0][c]) for c in all_numeric]
    except:
        all_numeric = [c for c in all_numeric if c not in ('sample','id','label')]
    
    val_cols_used = list(val_cols) if val_cols else all_numeric[:min(20, len(all_numeric))]
    
    # 构建矩阵
    X = np.array([[float(row[c]) for c in val_cols_used] for row in data])
    
    # 小数据集保护：n_neighbors不能超过样本数-1
    n_samples = X.shape[0]
    effective_neighbors = min(n_neighbors, max(2, n_samples - 1))
    
    # UMAP降维
    reducer = umap.UMAP(n_neighbors=effective_neighbors, min_dist=min_dist,
                        random_state=seed, n_components=2, verbose=False)
    embedding = reducer.fit_transform(X)
    
    fig, ax = plt.subplots(figsize=(4.5, 3.5), dpi=t['dpi'])
    
    if group_col and group_col in cols:
        groups = list(set(row[group_col] for row in data))
        color_list = get_colors(len(groups), template)
        for i, gname in enumerate(groups):
            mask = [row[group_col] == gname for row in data]
            idx = [j for j, m in enumerate(mask) if m]
            ax.scatter(embedding[idx, 0], embedding[idx, 1], s=25, 
                      c=color_list[i], label=gname,
                      alpha=0.7, edgecolors='black', linewidth=0.3)
            # 标注组中心
            cx, cy = np.mean(embedding[idx, 0]), np.mean(embedding[idx, 1])
            ax.annotate(gname, (cx, cy), fontsize=7, ha='center', va='bottom',
                       fontweight='bold')
        ax.legend(fontsize=t['legend_size'], frameon=False, markerscale=1.5)
    else:
        ax.scatter(embedding[:, 0], embedding[:, 1], s=25, 
                  c=t['colors']['blue'], alpha=0.7,
                  edgecolors='black', linewidth=0.3)
        for i, row in enumerate(data):
            label = row.get(cols[0], str(i))
            ax.annotate(label, (embedding[i, 0], embedding[i, 1]), 
                       fontsize=5, ha='center', va='bottom')
    
    ax.set_xlabel('UMAP1', fontsize=t['label_size'])
    ax.set_ylabel('UMAP2', fontsize=t['label_size'])
    
    if title:
        ax.set_title(title, fontsize=t['title_size'], pad=8)
    
    _apply_template(ax, template)
    plt.tight_layout()
    return _save_fig(fig, 'umap', output)


# ---- 韦恩图 ----

def venn_diagram(csv_data, set_col, item_col, template='nature', title='', output=None):
    """生成韦恩图（支持2-3组）"""
    data, cols = parse_csv(csv_data)
    t = TEMPLATES.get(template, TEMPLATES['nature'])
    
    groups = {}
    for row in data:
        key = row[set_col]
        item = row[item_col]
        if key not in groups:
            groups[key] = set()
        groups[key].add(item)
    
    group_names = list(groups.keys())
    n_sets = len(group_names)
    
    if n_sets < 2:
        return None
    
    fig, ax = plt.subplots(figsize=(4, 4), dpi=t['dpi'])
    colors = get_colors(n_sets, template)
    
    # 手动绘制2-3组韦恩图
    if n_sets >= 2:
        set_a = groups[group_names[0]]
        set_b = groups[group_names[1]]
        
        if n_sets == 2:
            # 两个圆
            from matplotlib.patches import Circle
            c1 = Circle((-0.2, 0), 0.6, facecolor=colors[0], alpha=0.4, edgecolor=colors[0], linewidth=1.5)
            c2 = Circle((0.2, 0), 0.6, facecolor=colors[1], alpha=0.4, edgecolor=colors[1], linewidth=1.5)
            ax.add_patch(c1)
            ax.add_patch(c2)
            
            # 标签
            a_only = set_a - set_b
            both = set_a & set_b
            b_only = set_b - set_a
            
            ax.text(-0.55, 0.55, group_names[0] + '\n(n=' + str(len(set_a)) + ')', fontsize=7, ha='center')
            ax.text(0.55, 0.55, group_names[1] + '\n(n=' + str(len(set_b)) + ')', fontsize=7, ha='center')
            ax.text(-0.2, 0, str(len(both)), fontsize=9, ha='center', fontweight='bold') if both else None
            ax.text(-0.45, -0.1, str(len(a_only)), fontsize=8, ha='center') if a_only else None
            ax.text(0.45, -0.1, str(len(b_only)), fontsize=8, ha='center') if b_only else None
    
    ax.set_xlim(-1.2, 1.2)
    ax.set_ylim(-1, 1)
    ax.set_aspect('equal')
    ax.axis('off')
    
    if title:
        ax.set_title(title, fontsize=t['title_size'], pad=15)
    
    plt.tight_layout()
    return _save_fig(fig, 'venn', output)


# ---- 生存曲线 (Kaplan-Meier) ----

def survival_curve(csv_data, time_col, event_col, group_col=None,
                   template='nature', title='', output=None):
    """生成Kaplan-Meier生存曲线（不依赖第三方库，手动计算）"""
    data, cols = parse_csv(csv_data)
    t = TEMPLATES.get(template, TEMPLATES['nature'])
    
    times = data_to_array(data, time_col)
    events = data_to_array(data, event_col)
    
    fig, ax = plt.subplots(figsize=(4, 3.5), dpi=t['dpi'])
    
    if group_col and group_col in cols:
        groups = list(set(row[group_col] for row in data))
        colors = get_colors(len(groups), template)
        
        for i, gname in enumerate(groups):
            mask = [row[group_col] == gname for row in data]
            idx = [j for j, m in enumerate(mask) if m]
            g_times = np.array([times[j] for j in idx])
            g_events = np.array([events[j] for j in idx])
            
            # 简单KM估计
            order = np.argsort(g_times)
            g_times = g_times[order]
            g_events = g_events[order]
            
            n_at_risk = len(g_times)
            survival = [1.0]
            t_plot = [0]
            
            for j in range(len(g_times)):
                if g_times[j] > t_plot[-1]:
                    if survival[-1] > 0:
                        n_event = sum(g_events[k] for k in range(j, len(g_times)) if g_times[k] == g_times[j])
                        n_at_risk_j = sum(1 for k in range(j, len(g_times)))
                        if n_at_risk_j > 0:
                            surv_new = survival[-1] * (1 - n_event / n_at_risk_j)
                        else:
                            surv_new = survival[-1]
                        t_plot.append(g_times[j])
                        survival.append(max(0, surv_new))
            
            ax.step(t_plot, survival, where='post', color=colors[i], linewidth=1.5, label=gname)
        
        ax.legend(fontsize=t['legend_size'], frameon=False)
    else:
        # 单组
        order = np.argsort(times)
        times = times[order]
        events = events[order]
        n = len(times)
        survival = [1.0]
        t_plot = [0]
        for j in range(n):
            if times[j] > t_plot[-1]:
                if survival[-1] > 0:
                    n_event = sum(events[k] for k in range(j, n) if times[k] == times[j])
                    n_risk = n - j
                    surv_new = survival[-1] * (1 - n_event / n_risk) if n_risk > 0 else survival[-1]
                    t_plot.append(times[j])
                    survival.append(max(0, surv_new))
        ax.step(t_plot, survival, where='post', color=t['colors']['blue'], linewidth=1.5)
    
    ax.set_xlabel(time_col, fontsize=t['label_size'])
    ax.set_ylabel('Survival Probability', fontsize=t['label_size'])
    ax.set_ylim(0, 1.05)
    ax.set_xlim(0, max(times) * 1.1)
    
    if title:
        ax.set_title(title, fontsize=t['title_size'], pad=8)
    
    _apply_template(ax, template)
    plt.tight_layout()
    return _save_fig(fig, 'survival', output)


# ---- GO/KEGG富集分析气泡图 ----

def enrichment_plot(csv_data, term_col, count_col, pval_col, ratio_col=None,
                    template='nature', title='', n_top=20, output=None):
    """生成GO/KEGG富集分析气泡图（点图）
    经典格式：Y轴=通路名, X轴=GeneRatio/Count, 颜色=p值, 大小=基因数
    """
    data, cols = parse_csv(csv_data)
    t = TEMPLATES.get(template, TEMPLATES['nature'])
    
    # 取前N个最显著的通路
    sorted_data = sorted(data, key=lambda r: float(r[pval_col]))[:n_top]
    sorted_data.reverse()  # 最显著的放上面
    
    terms = [r[term_col] for r in sorted_data]
    counts = np.array([float(r[count_col]) for r in sorted_data])
    pvals = np.array([float(r[pval_col]) for r in sorted_data])
    neg_log10p = -np.log10(np.maximum(pvals, 1e-50))
    
    # GeneRatio 或 手动构建
    if ratio_col and ratio_col in cols:
        ratios = np.array([float(r[ratio_col].split('/')[0]) / float(r[ratio_col].split('/')[1])
                          if '/' in r[ratio_col] else float(r[ratio_col]) for r in sorted_data])
    else:
        # 用Count标准化作为ratio
        ratios = counts / np.max(counts) * 0.5
    
    n = len(terms)
    
    # 根据模板列宽计算图尺寸
    fig_w = max(2.5, t['col_width'] / 25.4)
    row_h = 0.35  # 每行高度
    fig_h = max(2, n * row_h + 1)
    
    fig, ax = plt.subplots(figsize=(max(fig_w, 4), fig_h), dpi=t['dpi'])
    
    # 配色：p值越小颜色越红
    cmap = plt.cm.get_cmap('Reds_r')
    colors_dot = cmap(neg_log10p / max(neg_log10p))
    
    y_pos = np.arange(n)
    scatter = ax.scatter(ratios, y_pos, s=counts*8, c=neg_log10p, 
                         cmap='Reds_r', edgecolors='gray', linewidth=0.5, alpha=0.85,
                         zorder=3)
    
    ax.set_yticks(y_pos)
    ax.set_yticklabels(terms, fontsize=t['tick_size'])
    ax.set_xlabel('Gene Ratio', fontsize=t['label_size'])
    ax.set_ylabel('')
    
    # Colorbar = -log10(p)
    cbar = plt.colorbar(scatter, ax=ax, shrink=0.6, pad=0.02)
    cbar.set_label('-log10(p-value)', fontsize=t['label_size'])
    cbar.ax.tick_params(labelsize=t['tick_size'])
    
    if title:
        ax.set_title(title, fontsize=t['title_size'], pad=8)
    
    _apply_template(ax, template)
    # GO图不隐藏上右边框，保持完整
    ax.spines['top'].set_visible(True)
    ax.spines['right'].set_visible(True)
    ax.spines['top'].set_linewidth(t['line_width'])
    ax.spines['right'].set_linewidth(t['line_width'])
    ax.spines['top'].set_color(t['axes_color'])
    ax.spines['right'].set_color(t['axes_color'])
    
    plt.tight_layout()
    return _save_fig(fig, 'enrichment', output)


if __name__ == '__main__':
    print("SciPlot Engine v0.1 loaded.")
    print(f"E drive: {E_DRIVE}")
    print(f"Templates: {', '.join(TEMPLATES.keys())}")
    print("Ready.")
