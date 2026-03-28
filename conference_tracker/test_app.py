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
Unit tests for the Flask application endpoints.
Follows PEP 8 style guide and provides detailed documentation.
"""
import os
import tempfile
import pytest
from app import app
from database import init_db


@pytest.fixture
def client():
    """
    Fixture to set up a test client for the Flask application.
    It configures the application for testing and creates a temporary database.
    """
    # Create a temporary file descriptor and path for the database
    db_fd, db_path = tempfile.mkstemp()
    os.environ['DB_PATH'] = db_path

    # Configure the Flask app for testing mode
    app.config['TESTING'] = True
    
    # Initialize the temporary database schema
    init_db()
    
    with app.test_client() as client:
        # Pass the initialized client to test functions
        yield client
        
    # Clean up the temporary database file
    os.close(db_fd)
    os.unlink(db_path)


def test_index_route(client):
    """
    Test the GET '/' index endpoint.
    It should return a successful HTTP status code (200) and display the empty state.
    """
    response = client.get('/')
    assert response.status_code == 200, "The index route did not return a 200 status code."
    assert b"Upcoming Conferences" in response.data, "Expected header missing from index."
    assert b"No upcoming events" in response.data, "Expected empty state message on clean initialized DB."


def test_new_event_get_route(client):
    """
    Test the GET '/events/new' endpoint.
    It should return a 200 status code and exhibit the event submission form.
    """
    response = client.get('/events/new')
    assert response.status_code == 200, "The new event form route did not return a 200 status code."
    assert b"Add New Conference" in response.data, "Expected form title missing."
    assert b"<form" in response.data, "Form structure is missing."


def test_new_event_post_route_valid(client):
    """
    Test the POST '/events/new' endpoint with valid data.
    It should successfully add an event to the DB and redirect to the index page.
    """
    valid_data = {
        'title': 'Test Conf',
        'date': '2026-09-09',
        'location': 'Seattle, WA',
        'description': 'A high quality tech conference.'
    }
    
    # Send POST request
    response = client.post('/events/new', data=valid_data, follow_redirects=True)
    
    # Ensure redirect works and returns 200 ultimately
    assert response.status_code == 200, "Expected a valid response sequence ending in 200."
    assert b"Event successfully added" in response.data, "Missing success flash message."
    assert b"Test Conf" in response.data, "The dynamically added event is nowhere to be found on index."


def test_new_event_post_route_invalid(client):
    """
    Test the POST '/events/new' endpoint with invalid/missing data.
    It should catch validation errors, not redirect, and display the error message.
    """
    invalid_data = {
        'title': '',  # Title missing (triggers validation)
        'date': '2026-09-09',
        'location': 'Seattle, WA',
        'description': 'Missing required fields.'
    }
    
    # Send POST request
    response = client.post('/events/new', data=invalid_data)
    
    # Since it fails validation, it should return 200 (renders form instead of redirecting)
    assert response.status_code == 200, "Expected 200 response rerendering the form on failure."
    assert b"Title, Date, and Location are required fields" in response.data, "Missing error flash message."
