<div align="center">

# 👁️ DataScope Pro
### 全域洞察智能平台

[![Python 3.8+](https://img.shields.io/badge/Python-3.8%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-2.0%2B-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![DeepSeek AI](https://img.shields.io/badge/AI-DeepSeek-blue?style=for-the-badge)](https://www.deepseek.com/)
[![ECharts](https://img.shields.io/badge/Visualization-ECharts-AA344D?style=for-the-badge&logo=apache-echarts&logoColor=white)](https://echarts.apache.org/)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)

<p align="center">
  <strong>新一代舆情监测与智能分析解决方案</strong>
</p>

</div>

---

## 📖 项目简介

**DataScope Pro (全域洞察智能平台)** 是一款融合了 **传统爬虫技术** 与 **生成式 AI (LLM)** 的现代化舆情监测系统。专为政企用户设计，提供从数据采集、清洗、存储到智能分析、可视化展示的全链路解决方案。

系统内置对 **DeepSeek** 等高性能大模型的深度适配，能够自动识别关键实体、生成摘要并研判舆情风险，帮助决策者实时掌握态势。

## ✨ 核心功能

| 功能模块 | 描述 |
| :--- | :--- |
| **📊 驾驶舱 (Dashboard)** | 集成 **Apache ECharts**，提供 3D 地球、热力图等可视化组件，实时展示舆情态势与系统健康度。 |
| **🕷️ 全网智能采集** | 内置百度、新闻源等多种定向爬虫，支持 **WebSocket/SSE** 实时日志推送与任务调度。 |
| **🧠 AI 深度分析** | 基于 LLM 实现长文本秒级摘要、情感倾向分析及关键实体（人名、地名、机构）的结构化提取。 |
| **🛡️ 风险研判** | 自动评估事件影响力等级，识别潜在风险并生成决策建议。 |

## 🛠️ 技术栈

- **后端**: Python 3, Flask, SQLite
- **前端**: HTML5, TailwindCSS (部分), Bootstrap, Apache ECharts
- **AI 引擎**: OpenAI SDK (适配 DeepSeek, GPT-4 等)
- **爬虫**: Requests, BeautifulSoup4, Lxml
- **工具**: Jieba (分词), Psutil (系统监控)

## 📂 项目结构

```text
AI_Lookout_System/
├── app/                        # 核心应用源码
│   ├── routes/                 # 路由控制器
│   │   ├── ai_routes.py        # AI 分析接口
│   │   ├── main_routes.py      # 系统主接口
│   │   └── screen_routes.py    # 可视化大屏接口
│   ├── services/               # 业务服务层
│   │   ├── base_service.py     # 服务基类
│   │   ├── ai_service.py       # AI 模型对接
│   │   ├── spider_service.py   # 爬虫调度器
│   │   └── deep_crawl_service.py # 深度采集服务
│   ├── static/                 # 静态资源
│   ├── templates/              # 前端模板
│   ├── config.py               # 全局配置
│   └── database.py             # 数据库管理
├── dist/                       # 爬虫核心组件
├── data.db                     # SQLite 数据库
├── init_db.py                  # 初始化脚本
├── run.py                      # 启动入口
└── requirements.txt            # 依赖清单
```

## 🚀 快速开始

### 1. 环境准备
确保您的环境已安装 **Python 3.8+**。

### 2. 安装依赖
```bash
# 创建虚拟环境 (推荐)
python -m venv venv

# 激活环境
# Windows: .\venv\Scripts\activate
# Linux/Mac: source venv/bin/activate

# 安装依赖
pip install -r requirements.txt
```

### 3. 初始化系统
```bash
python init_db.py
```
> 系统将自动创建数据库并生成默认超级管理员账号。

### 4. 启动服务
```bash
python run.py
```
访问地址: [http://127.0.0.1:3000](http://127.0.0.1:3000)

## 🔐 默认账号

| 角色 | 用户名 | 密码 |
| :--- | :--- | :--- |
| **超级管理员** | `admin` | `admin` |

## ⚙️ 配置说明

- **AI 模型**: 登录后在【AI模型管理】页面配置 API Key (推荐使用 DeepSeek)。
- **系统配置**: 修改 `app/config.py` 中的 `SECRET_KEY` 以确保生产环境安全。

## ❓ 常见问题

<details>
<summary><strong>Q: 启动时提示 ModuleNotFoundError?</strong></summary>
A: 请确保您已激活虚拟环境并成功执行了 <code>pip install -r requirements.txt</code>。
</details>

<details>
<summary><strong>Q: 爬虫没有数据?</strong></summary>
A: 检查网络连接，部分网站可能有反爬限制。尝试增加请求间隔或更换网络环境。
</details>

---

<div align="center">
  <p>Developed for 2026 Practical Training Program</p>
  <p>© 2026 DataScope Pro Team</p>
</div>
