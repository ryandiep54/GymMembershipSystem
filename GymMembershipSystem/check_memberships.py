from database import get_connection

connection = get_connection()
cursor = connection.cursor()

cursor.execute("SELECT * FROM Memberships")

memberships = cursor.fetchall()

for membership in memberships:
    print(membership)

connection.close()