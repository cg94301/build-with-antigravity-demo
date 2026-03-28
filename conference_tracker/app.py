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

from flask import Flask, render_template, request, redirect, url_for, flash
from loguru import logger
from database import init_db, get_upcoming_events, add_event
import os

app = Flask(__name__)
# A secret key is required to use flash messages securely
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev_secret_key_123')

# Initialize the database upon starting the app
logger.info("Initializing the SQLite database schemas via database.py")
init_db()

@app.route('/')
def index():
    """
    Render the home page dashboard showing all upcoming events.
    
    Returns:
        Response: The rendered index.html template with the events list.
    """
    # Fetch all events from the database
    events = get_upcoming_events()
    return render_template('index.html', events=events)

@app.route('/events/new', methods=('GET', 'POST'))
def new_event():
    """
    Handle the creation of a new event. 
    Accepts GET to display the form, and POST to process form submission.
    
    Returns:
        Response: The rendered new_event.html form or a redirect to the index page.
    """
    if request.method == 'POST':
        # Safely extract incoming form data
        title = request.form.get('title', '').strip()
        description = request.form.get('description', '').strip()
        date = request.form.get('date', '').strip()
        location = request.form.get('location', '').strip()

        # Basic validation: ensure required fields are not empty
        if not title or not date or not location:
            logger.warning("Event creation failed: missing required validation fields.")
            flash('Title, Date, and Location are required fields.', 'error')
            # Re-render form with remaining data to prevent data loss
            return render_template('new_event.html', 
                                   title=title, 
                                   description=description, 
                                   date=date, 
                                   location=location)

        # Save the new event to the database
        logger.info(f"Adding new event: {title} on {date}")
        add_event(title, description, date, location)
        logger.success(f"Event '{title}' successfully added to database!")
        flash('Event successfully added!', 'success')
        
        # Redirect to the main dashboard
        return redirect(url_for('index'))

    # If it's a GET request, simply render the form template
    return render_template('new_event.html')

if __name__ == '__main__':
    # Run the Flask development server on all network interfaces securely
    # Loading debug mode from environment to avoid hardcoded security vulnerabilities
    debug_mode = os.environ.get('FLASK_DEBUG', 'False').lower() in ['true', '1', 't']
    app.run(host='0.0.0.0', port=5000, debug=debug_mode)
