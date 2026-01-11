from app.database import get_db_connection

class BaseService:
    def __init__(self, db_path=None):
        """
        BaseService 初始化。
        :param db_path: 可选，兼容旧代码，实际上会使用 app.database 中的逻辑
        """
        self.db_path = db_path

    def _get_connection(self):
        """
        获取数据库连接，兼容旧接口，底层调用 app.database.get_db_connection
        """
        return get_db_connection()

    def query(self, sql, args=(), one=False):
        """
        执行 SELECT 查询
        :param sql: SQL 语句
        :param args: 参数元组
        :param one: 是否只返回一条结果
        :return: 字典列表或单个字典
        """
        conn = self._get_connection()
        try:
            cur = conn.execute(sql, args)
            rv = cur.fetchall()
            
            # 转换为字典
            results = [dict(row) for row in rv]
            
            return (results[0] if results else None) if one else results
        finally:
            conn.close()

    def execute(self, sql, args=()):
        """
        执行 INSERT/UPDATE/DELETE 操作
        :param sql: SQL 语句
        :param args: 参数元组
        :return: lastrowid (对于 INSERT) 或 rowcount
        """
        conn = self._get_connection()
        try:
            cur = conn.execute(sql, args)
            conn.commit()
            return cur.lastrowid if sql.strip().upper().startswith("INSERT") else cur.rowcount
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()
