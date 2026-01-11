import sqlite3
from flask import current_app, g

def get_db_connection():
    """
    获取数据库连接。
    优先从 current_app.config 获取路径，如果不在应用上下文中（如脚本测试），
    则回退到默认路径计算。
    """
    try:
        db_path = current_app.config['DATABASE_PATH']
    except RuntimeError:
        # Fallback for script execution without Flask app context
        import os
        db_path = os.path.join(os.path.abspath(os.path.dirname(__file__)), '..', 'data.db')
    
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

def close_db(e=None):
    """
    关闭数据库连接（如果使用 g 对象存储了连接）。
    目前主要用于 teardown_appcontext。
    """
    db = g.pop('db', None)

    if db is not None:
        db.close()
