# 📊 每日工作汇报系统

本地部署的工作汇报网站，支持日历视图、数据可视化、工时与营收统计。

---

## 🚀 快速启动（推荐：Python）

### 第一步：安装依赖

```bash
pip install flask flask-cors
```

### 第二步：启动服务器

```bash
cd backend
python server.py
```

### 第三步：打开浏览器

访问 → **http://localhost:3001**

---

## 🚀 备选方案（Node.js）

```bash
cd backend
npm install
node server.js
```

---

## 📁 项目结构

```
daily-report/
├── backend/
│   ├── server.py       ← Python后端（推荐）
│   ├── server.js       ← Node.js后端（备选）
│   ├── package.json
│   └── reports.db      ← 数据库（自动创建）
├── frontend/
│   └── public/
│       └── index.html  ← 前端页面
└── README.md
```

---

## 📖 功能说明

| 页面 | 功能 |
|------|------|
| 🏠 总览仪表盘 | 本月工时/营收统计、每日图表、年度趋势、最近记录 |
| 📅 日历视图 | 按月浏览，点击任意天查看详情 |
| 📝 上传日报 | 填写工时/营收/任务清单/备注，一键提交 |
| 📋 历史记录 | 查看、编辑、删除所有历史日报 |

---

## 🔌 API 接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | /api/reports | 获取所有/当月报告 |
| GET | /api/reports/2024-01-15 | 获取单日报告 |
| POST | /api/reports | 新建或更新报告 |
| DELETE | /api/reports/2024-01-15 | 删除报告 |
| GET | /api/stats?year=2024 | 年度月度统计 |
| GET | /api/recent | 最近7天 |

---

## 🔧 让老板远程访问

**局域网**：老板与你在同一WiFi下访问 `http://你的IP:3001`

**公网**：使用 ngrok

```bash
ngrok http 3001
```

---

## 📦 依赖环境

- Python 3.7+ 或 Node.js 16+
