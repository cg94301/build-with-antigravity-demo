# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

import sqlite3
import os
from datetime import datetime
from loguru import logger

def get_db_connection() -> sqlite3.Connection:
    """
    Establish and return a connection to the SQLite database.
    
    Returns:
        sqlite3.Connection: A database connection object with row factory set.
    """
    # Dynamically fetch DB_PATH for test isolation
    db_path = os.environ.get('DB_PATH', 'conference.db')
    conn = sqlite3.connect(db_path)
    # Configure the connection to return rows that act like dicts, enabling column access by name
    conn.row_factory = sqlite3.Row
    return conn

def init_db() -> None:
    """
    Initialize the database by creating the events table if it doesn't exist.
    """
    conn = get_db_connection()
    try:
        logger.debug("Executing schema creation query if not exists.")
        conn.execute('''
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                date TEXT NOT NULL,
                location TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        conn.commit()
        logger.success("Database schema successfully generated or verified.")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise
    finally:
        conn.close()

def get_upcoming_events() -> list:
    """
    Retrieve all upcoming events from the database, sorted chronologically by date.
    
    Returns:
        list: A list of sqlite3.Row objects representing the events.
    """
    conn = get_db_connection()
    try:
        # Fetch events ordered by date ascending
        events = conn.execute('SELECT * FROM events ORDER BY date ASC').fetchall()
        return events
    finally:
        conn.close()

def add_event(title: str, description: str, date: str, location: str) -> None:
    """
    Add a new event to the database.
    
    Args:
        title (str): The title of the conference event.
        description (str): A detailed description of the event.
        date (str): The date of the event in YYYY-MM-DD format.
        location (str): The location or venue of the event.
    """
    conn = get_db_connection()
    try:
        conn.execute(
            'INSERT INTO events (title, description, date, location) VALUES (?, ?, ?, ?)',
            (title, description, date, location)
        )
        conn.commit()
    finally:
        conn.close()
