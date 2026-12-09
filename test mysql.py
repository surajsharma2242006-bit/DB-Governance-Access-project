import mysql.connector

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="22406"
    )

    if conn.is_connected():
        print("SUCCESS! Python is connected to MySQL.")

    conn.close()

except mysql.connector.Error as e:
    print("Connection failed:", e)
