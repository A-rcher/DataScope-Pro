import sqlite3
import json
import os
import requests
from bs4 import BeautifulSoup
from datetime import datetime
from openai import OpenAI
from app.services.base_service import BaseService

class DeepCrawlService(BaseService):
    def get_ai_model(self, model_id=None):
        if model_id:
            return self.query('SELECT * FROM ai_models WHERE id = ?', (model_id,), one=True)
        else:
            return self.query('SELECT * FROM ai_models WHERE is_active = 1 LIMIT 1', one=True)

    def get_deep_data(self, keyword=None, page=1, per_page=10):
        where_clause = ""
        params = []
        if keyword:
            where_clause = " WHERE d.title LIKE ? OR d.content LIKE ? OR d.url LIKE ?"
            like_val = f"%{keyword}%"
            params.extend([like_val, like_val, like_val])
        
        # Manually connection for count fetchone()[0] pattern
        conn = self._get_connection()
        try:
            count_query = f"SELECT COUNT(*) FROM deep_collected_data d {where_clause}"
            total = conn.execute(count_query, params).fetchone()[0]
            
            query = f"""
                SELECT d.*, c.title as source_title 
                FROM deep_collected_data d 
                LEFT JOIN collected_data c ON d.source_id = c.id 
                {where_clause}
                ORDER BY d.collect_time DESC LIMIT ? OFFSET ?
            """
            params.extend([per_page, (page - 1) * per_page])
            
            cur = conn.execute(query, params)
            rows = [dict(row) for row in cur.fetchall()]
            return rows, total
        finally:
            conn.close()

    def delete_deep_data(self, data_id):
        row = self.query('SELECT source_id FROM deep_collected_data WHERE id = ?', (data_id,), one=True)
        if row:
            source_id = row['source_id']
            # Transaction handled by BaseService execute is per statement, 
            # but here we need atomic. 
            # Since BaseService.execute closes conn, we use _get_connection for transaction.
            conn = self._get_connection()
            try:
                conn.execute('DELETE FROM deep_collected_data WHERE id = ?', (data_id,))
                conn.execute('UPDATE collected_data SET deep_status = 0 WHERE id = ?', (source_id,))
                conn.commit()
            except:
                conn.rollback()
                raise
            finally:
                conn.close()
        else:
            # Just delete if not found (though logic implies it should be found)
            self.execute('DELETE FROM deep_collected_data WHERE id = ?', (data_id,))

    def batch_delete_deep_data(self, ids):
        if not ids: return
        
        conn = self._get_connection()
        try:
            placeholders = ','.join(['?'] * len(ids))
            cur = conn.execute(f'SELECT source_id FROM deep_collected_data WHERE id IN ({placeholders})', ids)
            rows = [dict(row) for row in cur.fetchall()]
            source_ids = [row['source_id'] for row in rows if row['source_id']]
            
            conn.execute(f'DELETE FROM deep_collected_data WHERE id IN ({placeholders})', ids)
            
            if source_ids:
                s_placeholders = ','.join(['?'] * len(source_ids))
                conn.execute(f'UPDATE collected_data SET deep_status = 0 WHERE id IN ({s_placeholders})', source_ids)
            
            conn.commit()
        except:
            conn.rollback()
            raise
        finally:
            conn.close()

    def update_deep_data(self, data_id, title, content, summary, structured_data):
        self.execute('''
            UPDATE deep_collected_data 
            SET title = ?, content = ?, summary = ?, structured_data = ?
            WHERE id = ?
        ''', (title, content, summary, structured_data, data_id))

    def run_deep_crawl_task(self, source_ids, model_id):
        """生成器，用于 SSE 输出进度"""
        model = self.get_ai_model(model_id)
        if not model:
            yield f"data: {json.dumps({'error': '未找到可用的 AI 模型'})}\n\n"
            return

        total = len(source_ids)

        # Iterate and use manual connection management for complex logic inside loop
        # But here we yield, so we should keep connections short-lived per iteration
        
        for i, sid in enumerate(source_ids):
            # 获取源数据
            source = self.query('SELECT * FROM collected_data WHERE id = ?', (sid,), one=True)
            if not source:
                continue
            
            url = source['url']
            progress = int((i / total) * 100)
            
            yield f"data: {json.dumps({'status': 'processing', 'current': i+1, 'total': total, 'progress': progress, 'title': source['title']})}\n\n"
            
            # 更新状态为“正在采集”
            self.execute('UPDATE collected_data SET deep_status = 1 WHERE id = ?', (sid,))

            try:
                # 深度采集阶段 1: 网页爬取
                headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
                req_resp = requests.get(url, headers=headers, timeout=15)
                req_resp.encoding = req_resp.apparent_encoding
                soup = BeautifulSoup(req_resp.text, 'html.parser')
                
                # 简单清洗
                for s in soup(['script', 'style']): s.decompose()
                main_text = soup.get_text(separator='\n', strip=True)
                clean_text = main_text[:4000] 

                # 深度采集阶段 2: AI 智能解析与提炼
                client = OpenAI(api_key=model['api_key'], base_url=model['api_url'])
                ai_prompt = f"""
                你是一个资深的数据分析专家。请根据以下网页内容，提取核心信息。
                要求输出 JSON 格式，包含以下字段：
                - title: 文章标题
                - summary: 50字以内的核心摘要
                - key_points: 列表，包含3-5个关键点
                - category: 信息分类（如：政策、新闻、招标、公告等）
                - sentiment: 情感倾向（正面/中性/负面）
                
                网页内容：
                {clean_text}
                """
                
                ai_resp = client.chat.completions.create(
                    model=model['model_name'],
                    messages=[
                        {"role": "system", "content": "你是一个专业的数据处理助手，只输出 JSON。"},
                        {"role": "user", "content": ai_prompt}
                    ],
                    response_format={"type": "json_object"} if "DeepSeek" in model['model_name'] or "gpt-4" in model['model_name'] else None
                )
                
                analysis_str = ai_resp.choices[0].message.content
                
                # 清洗 AI 返回的内容
                if '```json' in analysis_str:
                    analysis_str = analysis_str.replace('```json', '').replace('```', '')
                elif '```' in analysis_str:
                    analysis_str = analysis_str.replace('```', '')
                
                analysis_str = analysis_str.strip()
                
                try:
                    analysis = json.loads(analysis_str)
                except json.JSONDecodeError:
                    import re
                    match = re.search(r'\{.*\}', analysis_str, re.DOTALL)
                    if match:
                        analysis = json.loads(match.group())
                    else:
                         raise Exception("AI 返回内容格式错误")

                # 保存到深度采集表
                self.execute('''
                    INSERT INTO deep_collected_data (source_id, url, title, content, summary, structured_data)
                    VALUES (?, ?, ?, ?, ?, ?)
                    ON CONFLICT(source_id) DO UPDATE SET
                    title=excluded.title,
                    content=excluded.content,
                    summary=excluded.summary,
                    structured_data=excluded.structured_data,
                    collect_time=CURRENT_TIMESTAMP
                ''', (
                    sid, url, 
                    analysis.get('title', source['title']), 
                    clean_text[:2000],  # 保持内容精简
                    analysis.get('summary', ''),
                    json.dumps(analysis, ensure_ascii=False)
                ))
                
                # 更新状态为“成功”
                self.execute('UPDATE collected_data SET deep_status = 2 WHERE id = ?', (sid,))
                
            except Exception as e:
                # 失败
                self.execute('UPDATE collected_data SET deep_status = 3 WHERE id = ?', (sid,))
                yield f"data: {json.dumps({'error': str(e)})}\n\n"
