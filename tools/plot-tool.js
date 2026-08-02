/**
 * 智绘科研 — OpenClaw工具接口
 * SciPlot Tool for OpenClaw
 * 
 * 本工具提供科研绘图核心能力：
 * 1. analyze — 分析数据并推荐图型
 * 2. plot — 生成指定图型
 * 3. batch — 批量生成多种图型
 * 4. template — 切换期刊模板
 */

const { exec } = require('@openclaw/sdk');
const path = require('path');
const fs = require('fs');

const BACKEND_DIR = path.join(__dirname, '..', 'backend');
const ENGINE_PATH = path.join(BACKEND_DIR, 'sciplot.py');
const E_DRIVE = process.env.SCIPLOT_OUTPUT_DIR || '/mnt/e/智绘科研';
const DESKTOP_PATH = '/mnt/c/Users/Administrator.DESKTOP-NF1BVPN/Desktop';

// 确保输出目录存在
if (!fs.existsSync(E_DRIVE)) {
  fs.mkdirSync(E_DRIVE, { recursive: true });
}

/**
 * 分析数据并推荐图型
 * @param {Object} params
 * @param {string} params.data - CSV文本或Excel文件路径
 * @returns {Promise<Object>} 分析结果和推荐
 */
async function analyze(params) {
  const { data } = params;
  if (!data || typeof data !== 'string') {
    throw new Error('需要提供CSV格式的文本数据');
  }

  const csvPath = path.join(E_DRIVE, '_temp_input.csv');
  fs.writeFileSync(csvPath, data, 'utf-8');

  const script = `
import sys
sys.path.insert(0, '${BACKEND_DIR.replace(/'/g, "\\'")}')
from sciplot import analyze_data
result = analyze_data('${csvPath.replace(/'/g, "\\'")}')
import json
# 确保可序列化
recommendations = [(t, d) for t, d in result.get('recommendations', [])]
print(json.dumps({
    'rows': result.get('rows', 0),
    'columns': result.get('columns', []),
    'numeric_cols': result.get('numeric_cols', []),
    'cat_cols': result.get('cat_cols', []),
    'recommendations': recommendations
}, ensure_ascii=False))
`;

  const { stdout } = await exec('python3', ['-c', script]);
  const analysis = JSON.parse(stdout.trim());
  
  // 清理临时文件
  try { fs.unlinkSync(csvPath); } catch(e) {}
  
  return analysis;
}

/**
 * 生成科研图片
 * @param {Object} params
 * @param {string} params.data - CSV数据或Excel文件路径
 * @param {string} params.chartType - 图型类型
 * @param {string} [params.template] - 期刊模板 (nature/science/cell)
 * @param {string} [params.title] - 图标题
 * @param {string} [params.xlabel] - X轴标签
 * @param {string} [params.ylabel] - Y轴标签
 * @param {string} [params.output] - 输出路径（可选，默认存E盘）
 * @param {boolean} [params.saveToDesktop] - 是否同步到桌面（可选）
 * @returns {Promise<Object>} 图片路径和相关信息
 */
async function plot(params) {
  const { data, chartType, template = 'nature', title = '', 
          xlabel = '', ylabel = '', output, saveToDesktop } = params;
  
  if (!data || !chartType) {
    throw new Error('需要提供数据和图型类型');
  }

  const csvPath = path.join(E_DRIVE, '_temp_plot.csv');
  fs.writeFileSync(csvPath, data, 'utf-8');

  // 构建Python脚本
  const chartMap = {
    bar: 'bar_chart', heatmap: 'heatmap', scatter: 'scatter_plot',
    box: 'box_plot', violin: 'violin_plot', volcano: 'volcano_plot',
    line: 'line_plot', pca: 'pca_plot', umap: 'umap_plot',
  };

  const funcName = chartMap[chartType];
  if (!funcName) {
    throw new Error(`不支持的图型: ${chartType}。支持: ${Object.keys(chartMap).join(', ')}`);
  }

  const additionalArgs = [];
  if (title) additionalArgs.push(`title='${title.replace(/'/g, "\\'")}'`);
  if (xlabel) additionalArgs.push(`xlabel='${xlabel.replace(/'/g, "\\'")}'`);
  if (ylabel) additionalArgs.push(`ylabel='${ylabel.replace(/'/g, "\\'")}'`);
  if (output) additionalArgs.push(`output='${output.replace(/'/g, "\\'")}'`);
  additionalArgs.push(`template='${template}'`);

  const script = `
import sys
sys.path.insert(0, '${BACKEND_DIR.replace(/'/g, "\\'")}')
from sciplot import ${funcName}
data_path = '${csvPath.replace(/'/g, "\\'")}'
result = ${funcName}(data_path${additionalArgs.length ? ', ' + additionalArgs.join(', ') : ''})
print(f"OUTPUT:{result}")
`;

  const { stdout, stderr } = await exec('python3', ['-c', script]);
  const outputLine = stdout.trim().split('\n').find(l => l.startsWith('OUTPUT:'));
  
  if (!outputLine) {
    throw new Error(`绘图失败: ${stderr || stdout}`);
  }

  const outputPath = outputLine.replace('OUTPUT:', '').trim();
  
  // 同步到桌面
  let desktopPath = null;
  if (saveToDesktop) {
    const filename = path.basename(outputPath);
    desktopPath = path.join(DESKTOP_PATH, filename);
    fs.copyFileSync(outputPath, desktopPath);
  }

  // 清理
  try { fs.unlinkSync(csvPath); } catch(e) {}

  return {
    imagePath: outputPath,
    desktopPath: desktopPath,
    chartType: chartType,
    template: template,
    size: fs.statSync(outputPath).size,
  };
}

/**
 * 批量生成多图
 * @param {Object} params
 * @param {string} params.data - CSV数据
 * @param {string} [params.template] - 期刊模板
 * @returns {Promise<Object>} 多张图片路径
 */
async function batch(params) {
  const { data, template = 'nature' } = params;
  
  // 先分析，后批量生成
  const analysis = await analyze({ data });
  if (!analysis.recommendations || analysis.recommendations.length === 0) {
    throw new Error('无法从数据中推断合适的图型');
  }

  const results = [];
  const topPlots = analysis.recommendations.slice(0, 3);
  
  for (const [chartType, desc] of topPlots) {
    try {
      const result = await plot({ 
        data, chartType, template,
        title: desc,
      });
      results.push({ chartType, description: desc, ...result });
    } catch (e) {
      results.push({ chartType, description: desc, error: e.message });
    }
  }

  return {
    analysis: {
      rows: analysis.rows,
      columns: analysis.columns,
      numericCols: analysis.numeric_cols,
      catCols: analysis.cat_cols,
    },
    generated: results,
  };
}

/**
 * 切换或预览期刊模板信息
 * @param {Object} params
 * @param {'nature'|'science'|'cell'} params.template - 模板名称
 * @returns {Object} 模板信息
 */
function template(params) {
  const { template: tpl = 'nature' } = params;
  
  const templates = {
    nature: {
      name: 'Nature', font: 'Arial', color: '#0077BB',
      width: '单栏89mm / 双栏183mm', dpi: 300,
      description: '简洁严肃，生物医学类首选',
    },
    science: {
      name: 'Science', font: 'Arial', color: '#0000FF',
      width: '单栏55mm / 全页178mm', dpi: 300,
      description: '紧凑清晰，理科综合类首选',
    },
    cell: {
      name: 'Cell', font: 'Helvetica', color: '#3182BD',
      width: '单栏85mm', dpi: 300,
      description: '数据密集，生命科学类首选',
    },
  };

  const info = templates[tpl];
  if (!info) {
    throw new Error(`不支持的模板: ${tpl}。支持: nature, science, cell`);
  }

  return info;
}

module.exports = { analyze, plot, batch, template };
