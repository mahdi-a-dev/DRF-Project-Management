# DRF Project Management

A RESTful project management API built with Django, Django REST Framework, and PostgreSQL.

## Features

- User registration, profile management, and password change
- JWT authentication (SimpleJWT)
- Workspaces with members and roles
- Projects within workspaces with project members
- Tasks with status, assignee, and due date
- Object-level permissions per resource
- Docker & Docker Compose ready
- Linted with Ruff

## Tech Stack

- Python 3.14
- Django 6.1 + Django REST Framework
- PostgreSQL 17
- SimpleJWT
- Ruff (linting & formatting)

## Getting Started

### With Docker Compose

```bash
cp .env.example .env
# edit .env with your values

docker compose up --build
```

The API runs at `http://localhost:8000`.

### Without Docker

```bash
python -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt

cp .env.example .env
# edit .env with your values

cd app
python manage.py migrate
python manage.py runserver
```

## Environment Variables

See `.env.example` for required variables (`SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, `POSTGRES_*`, etc.).

## Project Structure

```
app/
  accounts/   # auth: register, user detail, change password
  workspaces/ # workspaces and workspace members
  projects/   # projects and project members
  tasks/      # tasks with status and assignee
  core/       # Django settings, urls, wsgi/asgi
  manage.py
```

## License

MIT