import tomllib
import mysql.connector

with open(".streamlit/secrets.toml", "rb") as file:
    config = tomllib.load(file)["mysql"]

connection = mysql.connector.connect(**config)

cursor = connection.cursor()

cursor.execute("SELECT DATABASE()")
print("Connected database:", cursor.fetchone()[0])

cursor.execute("SHOW TABLES")
print("\nExisting tables:")

for table in cursor.fetchall():
    print("-", table[0])

cursor.close()
connection.close()

print("\nMySQL connection successful!")