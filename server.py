from flask import Flask, request
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)

DB_CONFIG = { #cấu hình database 
    'host': 'localhost',
    'user': 'root',
    'password': 'MatKhauMoi123',
    'database': 'iot_sensor_db',
    'port': 3306
}
def insert_sensor_data(lux, status, recorded_at):
    connection = None
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        if connection.is_connected(): 
            cursor = connection.cursor()
            query = "INSERT IGNORE INTO light_logs (lux, status, recorded_at) VALUES (%s, %s, %s)"      #hàm ghi lux với status vào bảng light_logs trong workbench
            cursor.execute(query, (lux, status, recorded_at))        
            connection.commit()
            if cursor.rowcount > 0:
                print(f">>> [DB] Da luu vao MySQL: lux={lux}, status={status}, recorded_at={recorded_at}")
            else:
                print(f">>> [DB] Du lieu da ton tai trong MySQL: lux={lux}, status={status}, recorded_at={recorded_at}")    
            cursor.close()
    except Error as e:
        print(f">>> [DB Lỗi] Khong the ghi vao MySQL: {e}")
    finally:
        if connection is not None and connection.is_connected():
            connection.close()

@app.route('/api/sensor', methods=['POST','GET'])

def receive_data():
    if request.method == 'GET':
        return "Server đang hoạt động bình thường!", 200
    
    content = request.get_json()            #đón gói tin
    print(">>> Nhan duoc du lieu tu ESP32:", content)
    # kiểm tra có dữ liệu, có trường 'status' và có trường 'lux'
    if content and 'status' in content and 'lux' in content:
        insert_sensor_data(content['lux'], content['status'], content.get('timestamp'))  # Ghi dữ liệu vào MySQL
        return '', 200
    else:
        return '', 400


if __name__ == '__main__':#kiểm tra xem server đã được khởi động chưa, * gõ python server.py trên terminal để khởi động
   
    app.run(host='0.0.0.0', port=5000)