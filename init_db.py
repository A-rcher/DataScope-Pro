import sqlite3
import os

def init_db():
    db_path = 'data.db'
    
    # 连接数据库 (如果不存在则创建)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("正在初始化数据库...")

    # 1. 用户表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL
    )
    ''')

    # 2. 采集数据表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS collected_data (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        url TEXT,
        description TEXT,
        source TEXT,
        collect_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        deep_status INTEGER DEFAULT 0
    )
    ''')

    # 3. 深度采集详情表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS deep_collected_data (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_id INTEGER,
        title TEXT,
        content TEXT,
        summary TEXT,
        collect_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        structured_data TEXT,
        FOREIGN KEY (source_id) REFERENCES collected_data (id) ON DELETE CASCADE
    )
    ''')

    # 4. 爬虫配置表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS crawlers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        type TEXT NOT NULL,
        script_path TEXT,
        config TEXT,
        description TEXT,
        status TEXT DEFAULT '可用',
        last_run TIMESTAMP,
        create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # 5. 系统统计表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS system_stats (
        metric_name TEXT PRIMARY KEY,
        metric_value TEXT
    )
    ''')

    # 6. AI 模型配置表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS ai_models (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        api_url TEXT NOT NULL,
        api_key TEXT NOT NULL,
        model_name TEXT NOT NULL,
        system_prompt TEXT,
        is_active BOOLEAN DEFAULT 1,
        create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # 7. Token 使用记录表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS token_usage (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        model_id INTEGER,
        prompt_tokens INTEGER,
        completion_tokens INTEGER,
        total_tokens INTEGER,
        task_type TEXT,
        create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (model_id) REFERENCES ai_models (id) ON DELETE CASCADE
    )
    ''')

    # 8. 分析会话表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS analysis_conversations (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT,
        model_id INTEGER,
        create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    ''')

    # 9. 分析消息表
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS analysis_messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        conversation_id INTEGER,
        role TEXT,
        content TEXT,
        raw_content TEXT,
        create_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (conversation_id) REFERENCES analysis_conversations (id) ON DELETE CASCADE
    )
    ''')

    # --- 插入默认数据 ---

    # 默认管理员
    try:
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", ('admin', 'admin123'))
        print("已创建默认管理员: admin / admin123")
    except sqlite3.IntegrityError:
        print("管理员账号已存在，跳过。")

    # 默认统计数据
    cursor.execute("INSERT OR IGNORE INTO system_stats (metric_name, metric_value) VALUES (?, ?)", ('total_data', '0'))

    # 默认爬虫配置 (示例)
    cursor.execute('''
        INSERT INTO crawlers (name, type, description, status) 
        SELECT '百度全网爬虫', 'baidu_search', '采集百度搜索全网资讯', '可用'
        WHERE NOT EXISTS (SELECT 1 FROM crawlers WHERE name = '百度全网爬虫')
    ''')
    
    cursor.execute('''
        INSERT INTO crawlers (name, type, description, status) 
        SELECT '百度新闻爬虫', 'baidu_news', '采集百度新闻源时效性数据', '可用'
        WHERE NOT EXISTS (SELECT 1 FROM crawlers WHERE name = '百度新闻爬虫')
    ''')

    conn.commit()
    conn.close()
    print("数据库初始化完成！文件位于: " + os.path.abspath(db_path))

if __name__ == '__main__':
    init_db()
