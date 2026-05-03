#!/usr/bin/env python3
"""
每日工作汇报系统 - 后端服务
依赖：pip install flask flask-cors
启动：python server.py
"""

import json
import sqlite3
import os
from datetime import datetime
from pathlib import Path
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

app = Flask(__name__, static_folder='../frontend/public', static_url_path='')
CORS(app)

# ── Database ─────────────────────────────────────────────────
DB_PATH = Path(__file__).parent / 'reports.db'

def get_db():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as db:
        db.execute('''
            CREATE TABLE IF NOT EXISTS daily_reports (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                date        TEXT    NOT NULL UNIQUE,
                work_hours  REAL    NOT NULL DEFAULT 0,
                revenue     REAL    NOT NULL DEFAULT 0,
                summary     TEXT    NOT NULL DEFAULT "",
                tasks       TEXT    NOT NULL DEFAULT "[]",
                notes       TEXT    NOT NULL DEFAULT "",
                created_at  TEXT    NOT NULL DEFAULT "",
                updated_at  TEXT    NOT NULL DEFAULT ""
            )
        ''')

def row_to_dict(row):
    if row is None:
        return None
    d = dict(row)
    try:
        d['tasks'] = json.loads(d.get('tasks', '[]'))
    except Exception:
        d['tasks'] = []
    return d

# ── API Routes ────────────────────────────────────────────────

@app.route('/api/reports', methods=['GET'])
def get_reports():
    year  = request.args.get('year')
    month = request.args.get('month')
    with get_db() as db:
        if year and month:
            prefix = f"{year}-{month.zfill(2)}"
            rows = db.execute(
                'SELECT * FROM daily_reports WHERE date LIKE ? ORDER BY date DESC',
                (f'{prefix}%',)
            ).fetchall()
        else:
            rows = db.execute(
                'SELECT * FROM daily_reports ORDER BY date DESC'
            ).fetchall()
    return jsonify([row_to_dict(r) for r in rows])

@app.route('/api/reports/<date>', methods=['GET'])
def get_report(date):
    with get_db() as db:
        row = db.execute(
            'SELECT * FROM daily_reports WHERE date = ?', (date,)
        ).fetchone()
    if not row:
        return jsonify({'error': '未找到该日期的报告'}), 404
    return jsonify(row_to_dict(row))

@app.route('/api/reports', methods=['POST'])
def upsert_report():
    data = request.get_json()
    if not data or not data.get('date'):
        return jsonify({'error': '日期不能为空'}), 400

    date      = data['date']
    hours     = float(data.get('work_hours', 0))
    revenue   = float(data.get('revenue', 0))
    summary   = data.get('summary', '')
    tasks     = json.dumps(data.get('tasks', []), ensure_ascii=False)
    notes     = data.get('notes', '')
    now       = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    with get_db() as db:
        existing = db.execute(
            'SELECT id FROM daily_reports WHERE date = ?', (date,)
        ).fetchone()

        if existing:
            db.execute('''
                UPDATE daily_reports
                SET work_hours=?, revenue=?, summary=?, tasks=?, notes=?, updated_at=?
                WHERE date=?
            ''', (hours, revenue, summary, tasks, notes, now, date))
            return jsonify({'message': '报告已更新', 'date': date})
        else:
            db.execute('''
                INSERT INTO daily_reports (date, work_hours, revenue, summary, tasks, notes)
                VALUES (?,?,?,?,?,?)
            ''', (date, hours, revenue, summary, tasks, notes))
            return jsonify({'message': '报告已创建', 'date': date}), 201

@app.route('/api/reports/<date>', methods=['DELETE'])
def delete_report(date):
    with get_db() as db:
        db.execute('DELETE FROM daily_reports WHERE date = ?', (date,))
    return jsonify({'message': '已删除'})

@app.route('/api/stats', methods=['GET'])
def get_stats():
    year = request.args.get('year', str(datetime.now().year))
    with get_db() as db:
        monthly = db.execute('''
            SELECT
                strftime("%m", date) as month,
                SUM(work_hours) as total_hours,
                SUM(revenue) as total_revenue,
                COUNT(*) as work_days
            FROM daily_reports
            WHERE date LIKE ?
            GROUP BY month
            ORDER BY month
        ''', (f'{year}%',)).fetchall()

        overall = db.execute('''
            SELECT
                SUM(work_hours) as total_hours,
                SUM(revenue) as total_revenue,
                COUNT(*) as total_days,
                AVG(work_hours) as avg_hours,
                AVG(revenue) as avg_revenue,
                MAX(revenue) as max_revenue
            FROM daily_reports
            WHERE date LIKE ?
        ''', (f'{year}%',)).fetchone()

    return jsonify({
        'monthly': [dict(r) for r in monthly],
        'overall': dict(overall) if overall else {},
        'year': year
    })

@app.route('/api/recent', methods=['GET'])
def get_recent():
    with get_db() as db:
        rows = db.execute(
            'SELECT * FROM daily_reports ORDER BY date DESC LIMIT 7'
        ).fetchall()
    return jsonify([row_to_dict(r) for r in rows])

# ── Static Frontend ───────────────────────────────────────────
@app.route('/', defaults={'path': ''})
@app.route('/<path:path>')
def serve_frontend(path):
    static_dir = Path(__file__).parent.parent / 'frontend' / 'public'
    if path and (static_dir / path).exists():
        return send_from_directory(str(static_dir), path)
    return send_from_directory(str(static_dir), 'index.html')

# ── Start ─────────────────────────────────────────────────────
if __name__ == '__main__':
    init_db()
    port = int(os.environ.get('PORT', 3001))
    print(f"\n✅ 每日汇报系统已启动")
    print(f"   前端界面 : http://localhost:{port}")
    print(f"   后端 API : http://localhost:{port}/api\n")
    app.run(host='0.0.0.0', port=port, debug=False)
