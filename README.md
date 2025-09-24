# Library Management System (Flask + SQLite)

A modular Flask web application implementing a Library Management System with authentication, admin/user panels, book management, borrow/return tracking, and reports.

## Tech Stack
- Backend: Flask (Python)
- Database: SQLite
- ORM: SQLAlchemy (Flask SQLAlchemy)
- Auth: Flask-Login
- Frontend: HTML, Bootstrap 5

## Features
- Admin: manage books and users; view issued/returned/overdue.
- Users: register/login, search books, borrow and return.
- Borrow/Return tracking with due dates and availability checks.
- Responsive UI with role-based navigation.

## Project Structure
```
app/
  __init__.py
  models.py
  forms.py
  seed.py
  utils.py
  routes/
    __init__.py
    auth.py
    books.py
    admin.py
    user.py
    reports.py
  templates/
    base.html
    index.html
    auth/
      login.html
      register.html
    books/
      list.html
      add.html
      edit.html
    dashboard/
      admin.html
      user.html
    reports.html
  static/
    css/
      styles.css
config.py
run.py
requirements.txt
README.md
```

## Setup (Windows PowerShell)
1. Create virtual environment
```
python -m venv .venv
```

2. Install dependencies (no need to activate; we call venv python directly)
```
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

3. Initialize database and seed sample data
```
.\.venv\Scripts\python.exe -c "from app import create_app; from app.seed import seed_all; app=create_app();
from app import db; 
ctx=app.app_context(); ctx.push(); seed_all(); print('Seeded successfully')"
```

4. Run the server (option A: using Flask CLI)
```
$env:FLASK_APP = "run.py"
$env:FLASK_ENV = "development"
.\.venv\Scripts\flask.exe run
```

Option B: run via Python
```
.\.venv\Scripts\python.exe run.py
```

- Visit `/` for the homepage
- Admin credentials (seeded): admin@example.com / Admin@123
- User credentials (seeded): user@example.com / User@123

## Notes on Data Model
This implementation follows common library entities:
- Users (Admin, Member)
- Books (title, author, category, isbn, copies)
- Loans (issue/return with due dates)

If your Excel requires additional fields or entities (e.g., Publishers, Categories as separate table, Fine Payments), update `app/models.py`, forms, and routes accordingly.

## Dev Tools (optional)
```
.\.venv\Scripts\python.exe -m pip install black flake8
.\.venv\Scripts\black --check .
.\.venv\Scripts\flake8
```

## License
MIT
