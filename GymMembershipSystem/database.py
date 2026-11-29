import sqlite3
from pathlib import Path

# Store the database in the main project folder
DB_PATH = Path(__file__).resolve().parent / "gym.db"


def get_connection():
    connection = sqlite3.connect(DB_PATH)

    # Enable foreign key relationships
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


def create_database():

    connection = get_connection()
    cursor = connection.cursor()

    # TABLE 1: MEMBERS
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Members (
            member_id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # TABLE 2: MEMBERSHIPS
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Memberships (
            membership_id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER NOT NULL,
            plan_type TEXT NOT NULL,
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            status TEXT NOT NULL
                CHECK(status IN ('Active', 'Expired', 'Cancelled')),

            FOREIGN KEY (member_id)
                REFERENCES Members(member_id)
        )
    """)

    # TABLE 3: TRAINERS
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Trainers (
            trainer_id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL,
            last_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)

    # TABLE 4: TRAINER AVAILABILITY
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Availability (
            availability_id INTEGER PRIMARY KEY AUTOINCREMENT,
            trainer_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            start_time TEXT NOT NULL,
            end_time TEXT NOT NULL,
            status TEXT DEFAULT 'Available'
                CHECK(status IN ('Available', 'Unavailable')),

            CHECK(start_time < end_time),

            FOREIGN KEY (trainer_id)
                REFERENCES Trainers(trainer_id),

            UNIQUE(trainer_id, date, start_time, end_time)
        )
    """)

    # TABLE 5: BOOKINGS
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Bookings (
            booking_id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER NOT NULL,
            availability_id INTEGER NOT NULL,
            status TEXT DEFAULT 'Confirmed'
                CHECK(status IN ('Confirmed', 'Cancelled')),
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY (member_id)
                REFERENCES Members(member_id),

            FOREIGN KEY (availability_id)
                REFERENCES Availability(availability_id)
        )
    """)

    # Prevent two confirmed bookings for the same time slot
    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS
        unique_confirmed_booking
        ON Bookings(availability_id)
        WHERE status = 'Confirmed'
    """)

    connection.commit()
    connection.close()

    print("Gym database created successfully!")


if __name__ == "__main__":
    create_database()
