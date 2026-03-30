"""
Main application module for the Conference Tracker.

This module initializes the Flask app, defines routes, and handles
request logic for viewing and adding conference events.
"""

from flask import Flask, render_template, request, redirect, url_for
import database

app = Flask(__name__)

# Initialize the database
database.init_db()


@app.route('/')
def index():
    """
    Home page route. Displays a list of all upcoming events.
    """
    events = database.get_all_events()
    return render_template('index.html', events=events)


@app.route('/add_event', methods=['POST'])
def add_event():
    """
    Route to handle adding a new event.
    """
    title = request.form.get('title')
    date = request.form.get('date')
    time = request.form.get('time')
    location = request.form.get('location')
    description = request.form.get('description')

    if title and date and time:
        database.add_event(title, date, time, location, description)

    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
