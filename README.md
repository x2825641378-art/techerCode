# EduEnv-AI · 污水处理厂运行台账智能分析平台（教师/管理端）

「AI 赋能学生全面成长」竞赛专项赛参赛作品（教师端工程）。

## 项目简介

面向污水处理厂（示例厂）日常运营中动辄数百万行的时序运行台账，提供**本地化部署**的智能分析平台：上传 Excel/CSV 台账后，系统自动完成数据解析、KPI 监控大屏渲染、工艺指标关系图谱挖掘，并接入 DeepSeek 大模型实现自然语言问答——AI 生成的分析代码在**本地安全沙箱**中执行、图表本地化输出，全程数据不出本机。

## 功能特性

- **登录注册**（`auth_bp`）：工艺员账号体系
- **台账上传**：支持中文 GBK / UTF-8 双编码自适应的 CSV / Excel 台账解析
- **KPI 监控大屏**（`dashboard.html`）：处理量、进水 COD 负荷、出水达标率、全流程脱氮率等核心指标，冲击负荷橙红色预警
- **关系图谱数据挖掘**：进水/出水指标复杂网络特征分析
- **AI 问答**：DeepSeek 流式输出科研问题解析（`core/deepseek_agent.py`）
- **本地安全沙箱**（`core/code_sandbox.py`）：AI 生成的 Python 代码在受限命名空间执行，统计图表静默输出到 `static/outputs/`
- **历史记录 / 数据挖掘 / 分析页**：`mining.html`、`analysis.py`、`history.html`

## 技术栈

- Flask + Flask-SQLAlchemy + Flask-Login（SQLite）
- pandas / numpy 数据处理
- DeepSeek 大模型（OpenAI SDK 兼容接口）
- ECharts 大屏可视化

## 目录结构

```
main/
├── app.py                 # Flask 入口 + API 路由
├── models.py              # User / History 数据模型
├── blueprints/            # main_bp（工作台）/ auth_bp（登录注册）
├── core/                  # deepseek_agent（大模型调用）+ code_sandbox（沙箱）
├── templates/             # 前端页面（工作台/大屏/挖掘/历史等）
├── static/outputs/        # 沙箱生成的图表（运行时产物，不入库）
├── data/                  # 示例数据集
├── 污水厂排放与进水数据.csv/.xlsx  # 示例运行台账（已脱敏）
└── 总体简介.md / 数据流.md / 方案.md   # 设计文档
```

## 快速开始

```bash
# 1. 创建虚拟环境并安装依赖
python -m venv venv
venv\Scripts\activate
pip install flask flask-sqlalchemy flask-login pandas numpy openai python-dotenv

# 2. 配置 API Key
copy .env.example .env
#    编辑 .env，填入你的 DeepSeek API Key（https://platform.deepseek.com/）

# 3. 启动
python app.py
```

浏览器访问 `http://127.0.0.1:5000/`，注册账号后上传 `污水厂排放与进水数据.csv` 即可体验完整流程。

## 说明

- `.env` 存放 API Key，已在 `.gitignore` 中排除；仓库只提供 `.env.example` 模板
- `instance/`（SQLite 数据库）、`static/outputs/`（生成的图表）、`venv/` 均为运行时产物，不入库
- 台账数据中的厂名等敏感信息已替换为示例名称
