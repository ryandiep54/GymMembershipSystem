from database import get_connection

connection = get_connection()
cursor = connection.cursor()

cursor.execute("""
    SELECT member_id, first_name, last_name, email
    FROM Members
""")

members = cursor.fetchall()

for member in members:
    print(member)

connection.close()