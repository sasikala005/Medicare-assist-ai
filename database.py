import sqlite3
from datetime import date

DB_NAME = "medicare.db"


def get_connection():
    """Create and return a database connection."""
    conn = sqlite3.connect(DB_NAME, check_same_thread=False)
    return conn


def init_db():
    """Create tables if they don't already exist. Call this once at app startup."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            gender TEXT,
            symptoms TEXT,
            severity TEXT,
            date TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS medications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            medicine TEXT NOT NULL,
            dosage TEXT,
            time TEXT,
            frequency TEXT
        )
    """)

    conn.commit()
    conn.close()


# ---------------------- Patient Functions ----------------------

def add_patient(name, age, gender, symptoms, severity):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO patients (name, age, gender, symptoms, severity, date) VALUES (?, ?, ?, ?, ?, ?)",
        (name, age, gender, symptoms, severity, date.today().strftime("%Y-%m-%d"))
    )
    conn.commit()
    conn.close()


def get_all_patients():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, age, gender, symptoms, severity, date FROM patients ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows


def delete_patient(patient_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM patients WHERE id = ?", (patient_id,))
    conn.commit()
    conn.close()


# ---------------------- Medication Functions ----------------------

def add_medication(medicine, dosage, time, frequency):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO medications (medicine, dosage, time, frequency) VALUES (?, ?, ?, ?)",
        (medicine, dosage, time, frequency)
    )
    conn.commit()
    conn.close()


def get_all_medications():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id, medicine, dosage, time, frequency FROM medications ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return rows


def delete_medication(med_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM medications WHERE id = ?", (med_id,))
    conn.commit()
    conn.close()
