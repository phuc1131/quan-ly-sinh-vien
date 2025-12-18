import pyodbc

class Database:
    def __init__(self):
        self.server = 'LAPTOP-6TRUKDIF\\MSSQLSERVER01'  #tên server của bạn
        self.database = 'QLdiemheDH'        # tên database của bạn
        self.username = 'sa'                      #username SQL Server
        self.password = '123456'               #bằng mật khẩu SQL Server

    def get_connection(self):
        try:
            conn = pyodbc.connect(
                f"DRIVER={{SQL Server}};SERVER={self.server};DATABASE={self.database};UID={self.username};PWD={self.password}"
            )
            return conn
        except Exception as e:
            print("❌ Lỗi kết nối SQL Server:", e)
            return None

    def fetch_one(self, query, params=()):
        """Lấy một dòng dữ liệu"""
        conn = self.get_connection()
        if not conn:
            return None
        try:
            cursor = conn.cursor()
            cursor.execute(query, params)
            return cursor.fetchone()
        except Exception as e:
            print(f"Lỗi SQL: {e}")
            return None
        finally:
            conn.close()

    def fetch_all(self, query, params=()):
        """Lấy tất cả dữ liệu"""
        conn = self.get_connection()
        if not conn:
            return []
        try:
            cursor = conn.cursor()
            cursor.execute(query, params)
            return cursor.fetchall()
        except Exception as e:
            print(f"Lỗi SQL: {e}")
            return []
        finally:
            conn.close()

    def execute_query(self, query, params=()):
        """Thực thi lệnh INSERT, UPDATE, DELETE"""
        conn = self.get_connection()
        if not conn:
            return False
        try:
            cursor = conn.cursor()
            cursor.execute(query, params)
            conn.commit()
            return True
        except Exception as e:
            print(f"Lỗi SQL: {e}")
            return False
        finally:
            conn.close()

# Kiểm tra kết nối
if __name__ == "__main__":
    db = Database()
    connection = db.get_connection()
    if connection:
        print("✅ Kết nối SQL Server thành công!")
        connection.close()
        print("🔒 Đã đóng kết nối SQL Server")
