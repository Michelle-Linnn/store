const express = require('express');
const cors = require('cors');
const path = require('path');
const Database = require('better-sqlite3');

const app = express();
const PORT = process.env.PORT || 3001;

// ── Middleware ──────────────────────────────────────────────
app.use(cors());
app.use(express.json({ limit: '10mb' }));
app.use(express.static(path.join(__dirname, '../frontend/public')));

// ── Database Setup ──────────────────────────────────────────
const db = new Database(path.join(__dirname, 'reports.db'));

db.exec(`
  CREATE TABLE IF NOT EXISTS daily_reports (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    date        TEXT    NOT NULL UNIQUE,
    work_hours  REAL    NOT NULL DEFAULT 0,
    revenue     REAL    NOT NULL DEFAULT 0,
    summary     TEXT    NOT NULL DEFAULT '',
    tasks       TEXT    NOT NULL DEFAULT '[]',
    notes       TEXT    NOT NULL DEFAULT '',
    created_at  TEXT    NOT NULL DEFAULT (datetime('now','localtime')),
    updated_at  TEXT    NOT NULL DEFAULT (datetime('now','localtime'))
  )
`);

// ── Helper ──────────────────────────────────────────────────
function parseReport(row) {
  if (!row) return null;
  return { ...row, tasks: JSON.parse(row.tasks || '[]') };
}

// ── Routes ─────────────────────────────────────────────────

// GET /api/reports — 所有报告（日历用）
app.get('/api/reports', (req, res) => {
  const { year, month } = req.query;
  let stmt;
  if (year && month) {
    const prefix = `${year}-${String(month).padStart(2, '0')}`;
    stmt = db.prepare(`SELECT * FROM daily_reports WHERE date LIKE ? ORDER BY date DESC`);
    const rows = stmt.all(`${prefix}%`);
    res.json(rows.map(parseReport));
  } else {
    const rows = db.prepare(`SELECT * FROM daily_reports ORDER BY date DESC`).all();
    res.json(rows.map(parseReport));
  }
});

// GET /api/reports/:date — 单日报告
app.get('/api/reports/:date', (req, res) => {
  const row = db.prepare(`SELECT * FROM daily_reports WHERE date = ?`).get(req.params.date);
  if (!row) return res.status(404).json({ error: '未找到该日期的报告' });
  res.json(parseReport(row));
});

// POST /api/reports — 新建或更新报告
app.post('/api/reports', (req, res) => {
  const { date, work_hours, revenue, summary, tasks, notes } = req.body;
  if (!date) return res.status(400).json({ error: '日期不能为空' });

  const existing = db.prepare(`SELECT id FROM daily_reports WHERE date = ?`).get(date);

  if (existing) {
    db.prepare(`
      UPDATE daily_reports
      SET work_hours = ?, revenue = ?, summary = ?, tasks = ?, notes = ?,
          updated_at = datetime('now','localtime')
      WHERE date = ?
    `).run(
      work_hours || 0,
      revenue || 0,
      summary || '',
      JSON.stringify(tasks || []),
      notes || '',
      date
    );
    res.json({ message: '报告已更新', date });
  } else {
    db.prepare(`
      INSERT INTO daily_reports (date, work_hours, revenue, summary, tasks, notes)
      VALUES (?, ?, ?, ?, ?, ?)
    `).run(
      date,
      work_hours || 0,
      revenue || 0,
      summary || '',
      JSON.stringify(tasks || []),
      notes || ''
    );
    res.status(201).json({ message: '报告已创建', date });
  }
});

// DELETE /api/reports/:date
app.delete('/api/reports/:date', (req, res) => {
  db.prepare(`DELETE FROM daily_reports WHERE date = ?`).run(req.params.date);
  res.json({ message: '已删除' });
});

// GET /api/stats — 统计数据（月/年汇总）
app.get('/api/stats', (req, res) => {
  const { year } = req.query;
  const prefix = year || new Date().getFullYear();

  const monthly = db.prepare(`
    SELECT
      strftime('%m', date) as month,
      SUM(work_hours) as total_hours,
      SUM(revenue) as total_revenue,
      COUNT(*) as work_days
    FROM daily_reports
    WHERE date LIKE ?
    GROUP BY month
    ORDER BY month
  `).all(`${prefix}%`);

  const overall = db.prepare(`
    SELECT
      SUM(work_hours) as total_hours,
      SUM(revenue) as total_revenue,
      COUNT(*) as total_days,
      AVG(work_hours) as avg_hours,
      AVG(revenue) as avg_revenue,
      MAX(revenue) as max_revenue
    FROM daily_reports
    WHERE date LIKE ?
  `).get(`${prefix}%`);

  res.json({ monthly, overall, year: prefix });
});

// GET /api/recent — 最近7天
app.get('/api/recent', (req, res) => {
  const rows = db.prepare(`
    SELECT * FROM daily_reports ORDER BY date DESC LIMIT 7
  `).all();
  res.json(rows.map(parseReport));
});

// Fallback → serve frontend
app.get('*', (req, res) => {
  res.sendFile(path.join(__dirname, '../frontend/public/index.html'));
});

// ── Start ───────────────────────────────────────────────────
app.listen(PORT, () => {
  console.log(`\n✅ 每日汇报系统已启动`);
  console.log(`   后端 API : http://localhost:${PORT}/api`);
  console.log(`   前端界面 : http://localhost:${PORT}\n`);
});
