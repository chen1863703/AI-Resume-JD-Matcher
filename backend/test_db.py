

from backend.db import test_connection
if __name__=="__main__":
    current_time = test_connection()
    print("SQL Server 连接成功", current_time)