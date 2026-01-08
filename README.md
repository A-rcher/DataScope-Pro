

# 👁️ AI智能政企瞭望舆情数据采集与分析系统

![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)
![Flask](https://img.shields.io/badge/Flask-Web%20Framework-green.svg)
![Bootstrap](https://img.shields.io/badge/Bootstrap-UI-purple.svg)
![ECharts](https://img.shields.io/badge/ECharts-Visualization-red.svg)
![SQLite](https://img.shields.io/badge/SQLite-Database-lightgrey.svg)

**AI Lookout System** 是一套基于 Python Flask 开发的现代化舆情监测平台。它结合了传统爬虫技术与最新的生成式 AI 能力（DeepSeek/OpenAI），为政企用户提供全自动化的舆情数据采集、实时监控、智能摘要及深度分析服务。

---

## � 目录

- [功能亮点](#-功能亮点)
- [项目结构](#-项目结构)
- [快速开始](#-快速开始)
- [配置说明](#-配置说明)
- [使用指南](#-使用指南)
- [常见问题](#-常见问题)

---

## ✨ 功能亮点

### 📊 实时舆情驾驶舱 (Dashboard)
- **数据可视化**: 集成 **Apache ECharts**，提供直观的动态图表，实时展示舆情走势、来源分布及情感倾向。
- **系统监控**: 实时监测爬虫运行状态、AI 引擎健康度及系统负载情况。

### 🕷️ 全网智能采集
- **多源支持**: 内置针对主流搜索引擎（百度、360等）及特定新闻源的定向爬虫。
- **深度爬取**: 支持递归抓取与正文提取，自动清洗噪声数据。
- **实时日志**: 基于 **WebSocket/SSE** 技术，在前端实时推送爬虫任务进度与抓取日志。

### 🧠 AI 深度分析引擎
- **智能摘要**: 利用大语言模型（LLM）对长篇新闻/报告进行秒级摘要生成。
- **结构化提取**: 自动识别并提取关键实体（如：涉事主体、影响等级、事件分类、发布时间）。
- **模型适配**: 内置对 **DeepSeek** 等高性能模型的深度适配，支持自定义 Prompt 与 API 配置。

---

## 📂 项目结构

```text
AI_Lookout_System/
├── app/                        # 核心应用源码
│   ├── routes/                 # 路由控制器 (视图函数)
│   │   ├── ai_routes.py        # AI 相关接口
│   │   ├── main_routes.py      # 主页面与通用接口
│   │   └── screen_routes.py    # 大屏展示接口
│   ├── services/               # 业务逻辑层
│   │   ├── ai_service.py       # AI 模型调用服务
│   │   ├── spider_service.py   # 爬虫调度服务
│   │   └── deep_crawl_service.py # 深度采集服务
│   ├── static/                 # 静态资源 (CSS, JS, Fonts)
│   ├── templates/              # Jinja2 HTML 模板
│   ├── __init__.py             # Flask 应用工厂
│   └── config.py               # 配置文件
├── init_db.py                  # 数据库初始化脚本
├── run.py                      # 项目启动入口
├── requirements.txt            # 项目依赖清单
└── data.db                     # SQLite 数据库 (首次运行后生成)
```

---

## � 快速开始

### 1. 环境准备
确保您的系统已安装 **Python 3.8** 或更高版本。

### 2. 获取代码与安装依赖
```bash
# 建议创建并激活虚拟环境 (可选但推荐)
python -m venv venv
# Windows
.\venv\Scripts\activate
# Linux/macOS
source venv/bin/activate

# 安装项目依赖
pip install -r requirements.txt
```

### 3. 初始化数据库
首次运行前，需执行初始化脚本以创建数据表并写入默认数据：
```bash
python init_db.py
```
> ✅ **提示**: 初始化完成后，将自动创建一个超级管理员账号。

### 4. 启动系统
```bash
python run.py
```
启动成功后，打开浏览器访问：[http://127.0.0.1:3000](http://127.0.0.1:3000)

---

## ⚙️ 配置说明

项目核心配置位于 `app/config.py`，您可以根据需要修改：

- **SECRET_KEY**: Flask Session 加密密钥（生产环境请务必修改）。
- **DATABASE_PATH**: SQLite 数据库存储路径。

**AI 模型配置**：
系统启动后，请在【AI模型管理】页面配置您的 API Key 和 Base URL。系统默认适配 DeepSeek API，也支持兼容 OpenAI 格式的其他模型。

---

## � 使用指南

### 默认账号
| 角色 | 用户名 | 密码 |
| :--- | :--- | :--- |
| **超级管理员** | `admin` | `admin123` |

### 操作流程建议
1.  **登录系统**: 使用默认账号登录后台。
2.  **配置 AI**: 进入“AI模型管理”，填入有效的 API Key。
3.  **启动采集**: 在“爬虫管理”或“数据源配置”中启动采集任务。
4.  **查看分析**: 等待采集完成后，在列表页查看 AI 生成的摘要与分析结果。

---

## ❓ 常见问题 (FAQ)

**Q: 启动时提示 `ModuleNotFoundError`?**
A: 请检查是否已成功激活虚拟环境并执行了 `pip install -r requirements.txt`。

**Q: 爬虫无法抓取数据?**
A: 请检查网络连接，部分目标网站可能有反爬策略，建议适当调整爬虫间隔或更新 User-Agent。

**Q: AI 分析失败?**
A: 请检查 API Key 是否有效，以及账户余额是否充足。

---

*Developed for 2026 Practical Training Program.*
