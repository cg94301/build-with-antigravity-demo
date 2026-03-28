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

"""
Unit tests for the database module.
Follows PEP 8 style guide and provides detailed documentation.
"""
import os
import sqlite3
import tempfile
from unittest.mock import patch
import pytest

from database import get_db_connection, init_db, get_upcoming_events, add_event


@pytest.fixture
def temp_db():
    """
    Fixture to create a temporary SQLite database for testing.
    Sets the DB_PATH environment variable before yielding,
    then cleans up the temporary file afterward.
    """
    # Create a temporary file descriptor and path
    db_fd, db_path = tempfile.mkstemp()
    os.environ['DB_PATH'] = db_path
    
    # Initialize the database schema
    init_db()
    
    yield db_path
    
    # Clean up the temporary database file
    os.close(db_fd)
    os.unlink(db_path)


def test_get_db_connection(temp_db):
    """
    Test that get_db_connection returns a valid sqlite3.Connection object
    and correctly configures the row factory.
    """
    conn = get_db_connection()
    assert isinstance(conn, sqlite3.Connection), "Returned object is not a valid SQLite connection."
    assert conn.row_factory == sqlite3.Row, "The row factory is not properly configured to sqlite3.Row."
    conn.close()


def test_init_db(temp_db):
    """
    Test that init_db correctly creates the 'events' table.
    """
    # Since the temp_db fixture calls init_db(), we simply verify the table exists
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='events'")
    table_exists = cursor.fetchone()
    conn.close()
    
    assert table_exists is not None, "The 'events' table was not created during database initialization."


@patch("database.logger")
def test_init_db_exception(mock_logger, temp_db):
    """
    Test that init_db handles and logs exceptions correctly.
    """
    with patch("database.get_db_connection") as mock_conn:
        mock_conn.return_value.execute.side_effect = Exception("Test Exception")
        
        with pytest.raises(Exception, match="Test Exception"):
            init_db()
            
        mock_logger.error.assert_called()


def test_get_upcoming_events(temp_db):
    """
    Test that get_upcoming_events retrieves the events sorted chronologically by date ascending.
    """
    # Insert events manually to bypass add_event
    conn = get_db_connection()
    conn.execute('INSERT INTO events (title, description, date, location) VALUES (?, ?, ?, ?)', ("Late Event", "", "2026-12-01", "City B"))
    conn.execute('INSERT INTO events (title, description, date, location) VALUES (?, ?, ?, ?)', ("Early Event", "", "2026-05-15", "City A"))
    conn.execute('INSERT INTO events (title, description, date, location) VALUES (?, ?, ?, ?)', ("Middle Event", "", "2026-08-10", "City C"))
    conn.commit()
    conn.close()

    # Fetch events
    events = get_upcoming_events()

    # Verify they are correctly sorted ascending by date
    assert len(events) == 3
    assert events[0]['title'] == "Early Event", "The earliest event should be returned first."
    assert events[1]['title'] == "Middle Event", "The middle event should be returned second."
    assert events[2]['title'] == "Late Event", "The latest event should be returned third."


def test_add_event(temp_db):
    """
    Test that add_event properly inserts a new event into the database.
    """
    # Initially the database should have no events
    conn = get_db_connection()
    events_before = conn.execute("SELECT * FROM events").fetchall()
    assert len(events_before) == 0, "The newly initialized database should be empty."

    # Add a mock event
    add_event(
        title="PyTest Conference",
        description="A conference about testing in Python.",
        date="2026-11-20",
        location="Virtual"
    )

    # Verify contents using raw query
    events_after = conn.execute("SELECT * FROM events").fetchall()
    conn.close()
    assert len(events_after) == 1, "There should be exactly one newly added event."
    
    first_event = events_after[0]
    assert first_event['title'] == "PyTest Conference", "Event title does not match."
    assert first_event['description'] == "A conference about testing in Python.", "Event description does not match."
    assert first_event['date'] == "2026-11-20", "Event date does not match."
    assert first_event['location'] == "Virtual", "Event location does not match."
