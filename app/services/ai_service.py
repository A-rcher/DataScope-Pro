import sqlite3
import os
from openai import OpenAI
from app.services.base_service import BaseService

class AIService(BaseService):
    def get_all_models(self):
        # 获取模型列表及其累计 Token
        query = '''
            SELECT m.*, 
            IFNULL(SUM(u.total_tokens), 0) as used_tokens
            FROM ai_models m
            LEFT JOIN token_usage u ON m.id = u.model_id
            GROUP BY m.id
            ORDER BY m.create_time DESC
        '''
        return self.query(query)

    def add_model(self, name, api_url, api_key, model_name, system_prompt):
        self.execute('''
            INSERT INTO ai_models (name, api_url, api_key, model_name, system_prompt)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, api_url, api_key, model_name, system_prompt))

    def get_model_by_id(self, model_id):
        return self.query('SELECT * FROM ai_models WHERE id = ?', (model_id,), one=True)

    def log_token_usage(self, model_id, prompt_tokens, completion_tokens, task_type):
        total = prompt_tokens + completion_tokens
        self.execute('''
            INSERT INTO token_usage (model_id, prompt_tokens, completion_tokens, total_tokens, task_type)
            VALUES (?, ?, ?, ?, ?)
        ''', (model_id, prompt_tokens, completion_tokens, total, task_type))

    def chat_test(self, model_id, message):
        # 此方法保留用于非流式测试
        model = self.get_model_by_id(model_id)
        if not model:
            return {"error": "Model not found"}
        try:
            client = OpenAI(api_key=model['api_key'], base_url=model['api_url'])
            response = client.chat.completions.create(
                model=model['model_name'],
                messages=[
                    {"role": "system", "content": model['system_prompt']},
                    {"role": "user", "content": message}
                ],
                temperature=0.7
            )
            content = response.choices[0].message.content
            self.log_token_usage(model_id, response.usage.prompt_tokens, response.usage.completion_tokens, "测试对话")
            return {
                "content": content,
                "usage": {
                    "prompt": response.usage.prompt_tokens,
                    "completion": response.usage.completion_tokens,
                    "total": response.usage.total_tokens
                }
            }
        except Exception as e:
            return {"error": str(e)}

    def chat_stream(self, model_id, message):
        """SSE 流式对话实现"""
        model = self.get_model_by_id(model_id)
        if not model:
            yield "data: {\"error\": \"模型未找到\"}\n\n"
            return

        try:
            client = OpenAI(api_key=model['api_key'], base_url=model['api_url'])
            response = client.chat.completions.create(
                model=model['model_name'],
                messages=[
                    {"role": "system", "content": model['system_prompt']},
                    {"role": "user", "content": message}
                ],
                temperature=0.7,
                stream=True,
                stream_options={"include_usage": True} # 一些 provider 支持在流末尾返回使用量
            )

            full_content = ""
            usage = None
            
            for chunk in response:
                if chunk.choices and len(chunk.choices) > 0:
                    delta = chunk.choices[0].delta
                    if delta.content:
                        content = delta.content
                        full_content += content
                        yield f"data: {content}\n\n"
                
                # 处理流式结尾的 usage
                if hasattr(chunk, 'usage') and chunk.usage:
                    usage = chunk.usage

            # 如果 provider 返回了 usage，则记录入库
            if usage:
                self.log_token_usage(
                    model_id, 
                    usage.prompt_tokens, 
                    usage.completion_tokens, 
                    "流式测试对话"
                )
            else:
                # 如果没有 usage (部分 provider 不支持 stream_options)，则估算或跳过
                # 这里简单处理：如果没有返回 usage，按字符数粗略估算 (仅作兜底展示，不严谨)
                estimated_completion = len(full_content) // 2
                self.log_token_usage(model_id, len(message)//2, estimated_completion, "流式测试对话(估算)")

        except Exception as e:
            yield f"data: {{\"error\": \"{str(e)}\"}}\n\n"

    def update_model(self, model_id, name, api_url, api_key, model_name, system_prompt):
        self.execute('''
            UPDATE ai_models 
            SET name = ?, api_url = ?, api_key = ?, model_name = ?, system_prompt = ?
            WHERE id = ?
        ''', (name, api_url, api_key, model_name, system_prompt, model_id))

    def delete_model(self, model_id):
        self.execute('DELETE FROM ai_models WHERE id = ?', (model_id,))
        self.execute('DELETE FROM token_usage WHERE model_id = ?', (model_id,))

    def _execute_sql(self, sql):
        """执行 SQL 并返回结果列表 (仅限查询)"""
        if not sql.strip().upper().startswith('SELECT'):
             return {"error": "只允许执行 SELECT 查询语句以确保数据安全。"}
        
        try:
            return self.query(sql)
        except Exception as e:
            return {"error": str(e)}

    def chat_analysis_stream(self, model_id, message, conversation_id=None):
        """增强版流式对话：支持工具调用、数据库交互与多会话保存"""
        model = self.get_model_by_id(model_id)
        if not model:
            yield "data: {\"error\": \"模型未找到\"}\n\n"
            return

        # 1. 完善系统提示词，告知数据库 Schema (强制 SQLite 语法)
        db_context = f"""
你是一个专业的数据分析助手（底层数据库由 SQLite 3 驱动）。
你可以访问数据库中的以下两张表：

1. `collected_data` (外层采集表):
   - id: 唯一标识
   - title: 标题
   - url: 链接
   - description: 描述
   - source: 来源 (baidu_news, baidu_search)
   - collect_time: 采集日期(TIMESTAMP)
   - deep_status: 深度采集状态 (0: 未开始, 2: 成功)

2. `deep_collected_data` (深度分析表):
   - id: 唯一标识
   - source_id: 关联的外层ID
   - summary: AI 摘要
   - sentiment: 情感倾向
   - structured_data: JSON 结构的详细数据

请注意：
- 只能通过调用 `execute_sql` 工具来查询数据。
- SQL 语句必须是合法的 SQLite 语法。
- 回答问题时，先查询数据，再根据数据进行分析。
"""
        
        # 2. 定义工具 (Tools)
        tools = [
            {
                "type": "function",
                "function": {
                    "name": "execute_sql",
                    "description": "执行 SQLite 查询语句，获取数据分析所需的数据。",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "sql": {
                                "type": "string",
                                "description": "要执行的 SQL 查询语句 (SELECT only)"
                            }
                        },
                        "required": ["sql"]
                    }
                }
            }
        ]

        messages = [
            {"role": "system", "content": model['system_prompt'] + "\n" + db_context},
            {"role": "user", "content": message}
        ]

        try:
            client = OpenAI(api_key=model['api_key'], base_url=model['api_url'])
            
            # 第一轮对话：模型思考是否需要调用工具
            response = client.chat.completions.create(
                model=model['model_name'],
                messages=messages,
                tools=tools,
                tool_choice="auto",
                stream=True
            )

            tool_calls = []
            current_tool_call = None
            full_content = "" # 记录普通回复

            for chunk in response:
                delta = chunk.choices[0].delta
                
                # 处理普通文本内容
                if delta.content:
                    yield f"data: {delta.content}\n\n"
                    full_content += delta.content

                # 处理工具调用 (Stream 模式下可能分段返回)
                if delta.tool_calls:
                    for tc in delta.tool_calls:
                        if tc.id: # 新的工具调用开始
                            if current_tool_call:
                                tool_calls.append(current_tool_call)
                            current_tool_call = {
                                "id": tc.id,
                                "function": {
                                    "name": tc.function.name,
                                    "arguments": tc.function.arguments or ""
                                },
                                "type": tc.type
                            }
                        else: # 接续之前的参数
                            if current_tool_call:
                                current_tool_call["function"]["arguments"] += (tc.function.arguments or "")
            
            if current_tool_call:
                tool_calls.append(current_tool_call)

            # 如果有工具调用
            if tool_calls:
                # 把第一轮的 assistant 消息（包含 tool_calls）加入历史
                messages.append({
                    "role": "assistant",
                    "content": full_content if full_content else None,
                    "tool_calls": tool_calls
                })

                # 执行工具逻辑
                for tool_call in tool_calls:
                    function_name = tool_call['function']['name']
                    if function_name == 'execute_sql':
                        import json
                        try:
                            args = json.loads(tool_call['function']['arguments'])
                            sql = args.get('sql')
                            yield f"data: \n\n*正在查询数据...*\n\n" # 提示用户
                            
                            # 执行 SQL
                            query_result = self._execute_sql(sql)
                            
                            # 将结果加入消息历史
                            messages.append({
                                "tool_call_id": tool_call['id'],
                                "role": "tool",
                                "name": "execute_sql",
                                "content": json.dumps(query_result, ensure_ascii=False)
                            })
                            
                        except Exception as e:
                            messages.append({
                                "tool_call_id": tool_call['id'],
                                "role": "tool",
                                "name": "execute_sql",
                                "content": json.dumps({"error": str(e)})
                            })

                # 第二轮对话：模型根据工具结果生成最终回答
                final_response = client.chat.completions.create(
                    model=model['model_name'],
                    messages=messages,
                    stream=True
                )

                for chunk in final_response:
                    delta = chunk.choices[0].delta
                    if delta.content:
                        yield f"data: {delta.content}\n\n"

        except Exception as e:
            yield f"data: {{\"error\": \"{str(e)}\"}}\n\n"
