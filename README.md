# File Sharing App (Django + SQLite + Bootstrap)

A secure file upload and sharing platform with user authentication. Users can upload files, share them with specific users, or generate a time-bound public link. Downloads are served via a protected view to enforce permissions.

## Features
- User registration, login, logout
- Upload files with title/description
- Share files with specific users (by username or email)
- Create/revoke public share links with optional expiry
- Protected downloads (files aren't served directly from MEDIA; access is gated via view)

## Quickstart
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env
python manage.py migrate
python manage.py createsuperuser  # optional, for admin
python manage.py runserver
```

Open http://127.0.0.1:8000

## Tests
```bash
python manage.py test
```