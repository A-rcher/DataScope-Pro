import sys
import os
from datetime import datetime
from app.services.base_service import BaseService

# Import the BaiduSpider from the dist directory
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))
from dist.baidusearch.search_cli import BaiduSpider

class SpiderService(BaseService):
    def get_all_crawlers(self):
        return self.query('SELECT * FROM crawlers ORDER BY create_time DESC')

    def add_crawler(self, name, spider_type, script_path=None, config=None, description=None):
        self.execute('''
            INSERT INTO crawlers (name, type, script_path, config, description, status) 
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (name, spider_type, script_path, config, description, '可用'))

    def delete_crawler(self, crawler_id):
        self.execute('DELETE FROM crawlers WHERE id = ?', (crawler_id,))

    def run_baidu_spider(self, crawler_id, keyword, limit=10):
        # Update status to running
        self.execute('UPDATE crawlers SET status = ?, last_run = ? WHERE id = ?', 
                    ('运行中', datetime.now(), crawler_id))
        
        try:
            spider = BaiduSpider()
            results = spider.search(keyword, limit=limit)
            
            # Save results to collected_data
            for item in results:
                self.execute('''
                    INSERT INTO collected_data (title, url, description, source)
                    VALUES (?, ?, ?, ?)
                ''', (item['title'], item['url'], item['description'], item['source']))
            
            # Update status back to idle
            self.execute('UPDATE crawlers SET status = ? WHERE id = ?', ('可用', crawler_id))
            
            # Update system stats (increment total data)
            current_stats = self.query('SELECT metric_value FROM system_stats WHERE metric_name = ?', 
                                     ('total_data',), one=True)
            if current_stats:
                try:
                    current_val = int(current_stats['metric_value'].replace(',', ''))
                    new_val = current_val + len(results)
                    formatted_val = "{:,}".format(new_val)
                    self.execute('UPDATE system_stats SET metric_value = ? WHERE metric_name = ?', 
                               (formatted_val, 'total_data'))
                except:
                    pass

            return len(results)
        except Exception as e:
            self.execute('UPDATE crawlers SET status = ? WHERE id = ?', ('异常', crawler_id))
            raise e

    def get_collected_data(self, keyword=None, page=1, per_page=10):
        query_base = """
            FROM collected_data c 
            LEFT JOIN deep_collected_data d ON c.id = d.source_id
        """
        where_clause = ""
        params = []
        
        if keyword:
            where_clause = " WHERE c.title LIKE ? OR c.description LIKE ? OR c.url LIKE ?"
            like_val = f"%{keyword}%"
            params.extend([like_val, like_val, like_val])
            
        # Get total count (manually connection needed for fetchone()[0] pattern or use query one=True and handle dict)
        # BaseService query returns dicts, so we need to adjust
        conn = self._get_connection()
        try:
            count_query = f"SELECT COUNT(*) {query_base} {where_clause}"
            total_count = conn.execute(count_query, params).fetchone()[0]
            
            query = f"SELECT c.*, d.id as deep_data_id {query_base} {where_clause} ORDER BY c.collect_time DESC LIMIT ? OFFSET ?"
            params.extend([per_page, (page - 1) * per_page])
            
            cur = conn.execute(query, params)
            data = [dict(row) for row in cur.fetchall()]
            return data, total_count
        finally:
            conn.close()

    def delete_data(self, data_id):
        self.execute('DELETE FROM collected_data WHERE id = ?', (data_id,))

    def batch_delete_data(self, data_ids):
        if not data_ids:
            return
        placeholders = ','.join(['?'] * len(data_ids))
        self.execute(f'DELETE FROM collected_data WHERE id IN ({placeholders})', data_ids)
