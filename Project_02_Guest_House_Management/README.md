# Guest House Management Application

Admin and User panels for kitchen cleaning, washing machine usage, beds, location and issue reporting.

## Technologies
Python, Django 6.0, SQLite, HTML, CSS, a little JavaScript, Pillow (image uploads).
Uses the Poppins and Pinyon Script fonts from Google Fonts (system fonts are used without internet).

## Setup and run
Requires Python 3.12 or later.

    python -m venv .venv
    .venv\Scripts\activate          (Linux/macOS: source .venv/bin/activate)
    pip install -r requirements.txt
    python manage.py migrate
    python manage.py seed_demo
    python manage.py runserver

Open http://127.0.0.1:8000.

## Demo logins (sample data only)
| Role | Username | Password |
|---|---|---|
| Admin | admin | Admin@12345 |
| User | arun | User@12345 |
| User | priya | User@12345 |
| User | irfan | User@12345 |
| User | divya | User@12345 |

## Features
**User:** dashboard; weekly cleaning schedule; request an earlier date; start cleaning and submit a photo;
start and release the washing machine; bed availability; location with map link; raise issues and track status.

**Admin:** dashboard counts; add, view, edit, activate and deactivate users; create and reschedule cleaning;
approve change requests; verify cleaning photos; washing machine status and history; add, assign and vacate beds;
update issues, forward to HR, record the response.

## Trying the shared washing machine
Log in as `arun` in one browser and `priya` in a private window. Start the machine as one user, then refresh
the other: it shows who is using it. A database constraint allows only one active session.

## Folder structure
    config/                  settings and main URLs
    guesthouse/models.py     database tables
    guesthouse/forms.py      input validation
    guesthouse/views/        page logic, one file per module
    guesthouse/urls.py       addresses
    guesthouse/templates/    HTML pages
    guesthouse/static/       CSS and JavaScript
    guesthouse/tests.py      automated tests (python manage.py test)

## Simulations and limitations
- HR email is not delivered. It is printed in the server terminal and previewed on the issue page.
- Guest house address, contact and data are samples.
- One washing machine and one guest house. The washing machine page reloads every 15 seconds; other pages update when opened or refreshed.
- This is a development setup (DEBUG on, built-in server, development secret key), not a production deployment.

## Design

The look is inspired by the "Chinese Ink Wash" film style described in Lemo-Opuscar by Lemomo (LemoLab), https://github.com/lemomo-ai/lemo-opuscar. The CSS and artwork here were written for this project; no files from that repository are included.
