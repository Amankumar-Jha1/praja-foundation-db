import sqlite3

connection = sqlite3.connect(

    "contacts.db"

)

cursor = connection.cursor()

cursor.execute("""

CREATE TABLE IF NOT EXISTS contacts(

id INTEGER PRIMARY KEY AUTOINCREMENT,

state TEXT,

city TEXT,

name TEXT,

gender TEXT,

designation TEXT,

ward_name TEXT,

ward_number TEXT,

special_position TEXT,

political_party TEXT,

mode TEXT,

phone TEXT,

email TEXT,

praja_member TEXT,

fellows TEXT,

meeting_day TEXT,

meeting_month TEXT,

meeting_year TEXT,

minutes TEXT

)

""")

connection.commit()

connection.close()

print(

"Database Created Successfully"

)