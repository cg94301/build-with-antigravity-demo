"""
Database module for the Conference Tracker application.

This module handles the initialization of the SQLite database and provides
functions to interact with the events table.
"""

import sqlite3
import os

DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'conference.db')


def get_db_connection():
    """
    Establish a connection to the SQLite database.

    Returns:
        sqlite3.Connection: The database connection object.
    """
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """
    Initialize the database by creating the events table if it does not exist.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            date TEXT NOT NULL,
            time TEXT NOT NULL,
            location TEXT,
            description TEXT
        )
    ''')
    conn.commit()
    conn.close()


def get_all_events():
    """
    Retrieve all events from the database, ordered by date and time.

    Returns:
        list: A list of sqlite3.Row objects representing the events.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM events ORDER BY date ASC, time ASC')
    events = cursor.fetchall()
    conn.close()
    return events


def add_event(title, date, time, location, description):
    """
    Add a new event to the database.

    Args:
        title (str): The title of the event.
        date (str): The date of the event (ISO format recommended).
        time (str): The time of the event.
        location (str): The location of the event.
        description (str): A description of the event.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO events (title, date, time, location, description)
        VALUES (?, ?, ?, ?, ?)
    ''', (title, date, time, location, description))
    conn.commit()
    conn.close()
