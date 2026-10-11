import mysql.connector

connection = mysql.connector.connect(
    host="localhost",
    user="root",
    password="150720"
)

if connection.is_connected():
    print("MySQL connected successfully!")

connection.close()