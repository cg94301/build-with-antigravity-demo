# Conference Event Tracker

A robust, modern web application designed for professionals and organizers to track and manage upcoming conference events. Built internally with Python, Flask, and an SQLite database, it operates seamlessly without external frontend frameworks, exclusively utilizing custom Vanilla CSS targeting premium visual design.

## Features

- **Event Dashboard:** A chronologically sorted, responsive grid interface to view all upcoming events at a glance.
- **Add New Events:** A unified, robust form to append new conference opportunities securely.
- **Responsive Aesthetics:** Styled entirely in fast-loading HTML5 and CSS with an emphasis on glassmorphism, dynamic gradients, and elegant hover effects.
- **Strict 1-to-1 Unit Testing:** Comes equipped with a complete `pytest` validation suite ensuring backend logic and request states remain correct. Every module function has a directly mapped `test_` prefixed test (e.g., `init_db` is tested via `test_init_db` and `test_init_db_exception` paths).
- **Security-First:** Analyzed and secured statically with Snyk protecting against debug injections and route vulnerabilities. Debug mode is conditionally loaded via environment variables to prevent hard-coded data exposures.

## Project Structure

```text
conference_tracker/
├── app.py                   # Main Flask application and URL routing
├── database.py              # SQLite configuration and interaction logic
├── requirements.txt         # Project dependencies (Flask, Werkzeug, etc.)
├── test_app.py              # Unit tests covering endpoints and validations
├── test_database.py         # Unit tests covering database schemas safely
├── static/
│   └── css/
│       └── styles.css       # Premium web design logic and styling rules
└── templates/
    ├── base.html            # Core structural template
    ├── index.html           # Event dashboard view
    └── new_event.html       # Dynamic event addition form
```

## Setup & Installation

To run this application locally, you will need `Python 3.11+`.

1. **Activate the Virtual Environment:**
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Initialize the Server:**
   ```bash
   python app.py
   ```
   The backend server will deploy to `http://127.0.0.1:5000` safely without Debug Mode enabled by default. 
   
   To run in debug mode for development:
   ```bash
   FLASK_DEBUG=1 python app.py
   ```

## Verifying Integrity

### Unit Tests
You can execute the entire test logic tree using Pytest inside the virtual environment:
```bash
pip install pytest pytest-flask
pytest -v
```

### Security Scanning
To verify that the workspace remains clear of vulnerabilities (Requires [Snyk](https://snyk.io/)):
```bash
snyk code test --exclude=venv
```
