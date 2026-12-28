# QRKot — Charity Foundation & Yandex Disk Reports API

<!-- TECH_STACK:START layout="inline" -->
<p>
  <a href="https://github.com/briliov?tab=repositories&topic=fastapi"><img src="https://raw.githubusercontent.com/briliov/gh-readme-hub/master/assets/badges/fastapi.svg" alt="FASTAPI" vspace="4" hspace="3"></a>
  <a href="https://github.com/briliov?tab=repositories&topic=pydantic"><img src="https://raw.githubusercontent.com/briliov/gh-readme-hub/master/assets/badges/pydantic.svg" alt="PYDANTIC" vspace="4" hspace="3"></a>
  <a href="https://github.com/briliov?tab=repositories&topic=httpx"><img src="https://raw.githubusercontent.com/briliov/gh-readme-hub/master/assets/badges/httpx.svg" alt="HTTPX" vspace="4" hspace="3"></a>
  <a href="https://github.com/briliov?tab=repositories&topic=sqlalchemy"><img src="https://raw.githubusercontent.com/briliov/gh-readme-hub/master/assets/badges/sqlalchemy.svg" alt="SQLALCHEMY" vspace="4" hspace="3"></a>
  <a href="https://github.com/briliov?tab=repositories&topic=alembic"><img src="https://raw.githubusercontent.com/briliov/gh-readme-hub/master/assets/badges/alembic.svg" alt="ALEMBIC" vspace="4" hspace="3"></a>
  <a href="https://github.com/briliov?tab=repositories&topic=xlsxwriter"><img src="https://raw.githubusercontent.com/briliov/gh-readme-hub/master/assets/badges/xlsxwriter.svg" alt="XLSXWRITER" vspace="4" hspace="3"></a>
</p>
<!-- TECH_STACK:END -->


## About

QRKot is an asynchronous REST API service for a cat charity foundation. The platform manages targeted fundraising projects, user accounts with JWT-based role permissions, incoming donations with an automated **FIFO (First-In, First-Out)** investment distribution engine, and **automated Excel report generation** uploaded directly to **Yandex Disk**.

Whenever a new charity project is created or a new donation arrives, unallocated funds are automatically distributed across open projects in chronological order within a single atomic database transaction. Superusers can generate formatted `.xlsx` reports of closed projects ranked by fundraising speed and publish them via the Yandex Disk REST API.

### Key Features

* **Charity Projects Management:** Public project listing for all visitors; project creation, partial updates, and deletion restricted to superusers with strict business validation rules.
* **Authentication & Role-Based Access:** JWT Bearer authentication via FastAPI Users (`/auth/jwt`, `/auth/register`, `/users` with user deletion disabled) and automatic first superuser creation on startup via `lifespan`.
* **Donations Processing:** Authenticated donations linked to `user_id` with automatic balance tracking (`full_amount` vs `invested_amount`), reduced user responses on `POST /donation/` and `GET /donation/my`, and full donation details for superusers on `GET /donation/`.
* **FIFO Investment Engine:** Automatically allocates available funds to the oldest open projects and closes entities once their target amount is reached.
* **Yandex Disk Excel Reports (`POST /yandex/`):** Superuser-only endpoint that queries closed projects sorted by completion speed, builds a styled in-memory `.xlsx` workbook via `XlsxWriter`, uploads it to the `QRKot Reports` folder on Yandex Disk using an async `httpx` client, and returns the public download link.
* **Interactive API Docs:** Built-in Swagger UI (`/docs`) and ReDoc (`/redoc`) specifications.

## Author of the project

* **Egor Briliov** | Backend Developer
* **Telegram** | [@briliov](https://t.me/briliov)
* **GitHub:** [briliov](https://github.com/briliov)

## Tech Stack & Architecture

* **Backend:** Python 3.13, FastAPI, FastAPI Users (`fastapi-users[sqlalchemy]`), JWT Bearer auth, Uvicorn (ASGI).
* **ORM & Migrations:** SQLAlchemy (AsyncIO), Alembic.
* **Validation & Settings:** Pydantic v2, Pydantic Settings.
* **Database:** SQLite (`aiosqlite` async driver).
* **Integrations & Reporting:** Async `httpx` client (Yandex Disk REST API), `XlsxWriter`, `pandas`.
* **Code Quality & Testing:** Pytest (`pytest-asyncio`), Postman collection, Flake8 (`flake8-pyproject`), and Ruff adhering strictly to PEP 8 standards.

## How to Install & Run

### Local Development Setup

#### Clone the repository

```bash
git clone git@github.com:briliov/QRkot-spreadsheets.git
cd QRkot-spreadsheets
```

#### Create and activate a virtual environment

```bash
python3.13 -m venv .venv
source .venv/bin/activate
```

#### Install dependencies

```bash
pip install --upgrade pip
pip install -r requirements/base.txt
```

#### Configure environment variables

Copy `.env.example` to `.env` in the root directory and fill in your credentials:

```env
APP_TITLE=QRKot Charity Fund
APP_DESCRIPTION=Service for collecting donations for targeted cat projects
DATABASE_URL=sqlite+aiosqlite:///./fastapi.db
SECRET=your_super_secret_key_here
FIRST_SUPERUSER_EMAIL=admin@example.com
FIRST_SUPERUSER_PASSWORD=admin_password

YANDEX_DISK_TOKEN=your_yandex_disk_oauth_token_here
REPORT_FORMAT=%Y.%m.%d_%H-%M-%S
```

#### Apply database migrations

```bash
alembic upgrade head
```

#### Launch the development server

```bash
uvicorn app.main:app --reload
```

#### Verify execution

Once running, the API and interactive documentation are available at:

* **Swagger UI:** `http://127.0.0.1:8000/docs`
* **ReDoc:** `http://127.0.0.1:8000/redoc`

## Testing & Code Quality

### Automated Test Suite

Install test dependencies and run unit and integration tests using Pytest:

```bash
pip install -r requirements/tests.txt
pytest
```

### Linter Check

Install the linters and verify PEP 8 compliance with Flake8 and Ruff:

```bash
pip install -r requirements/linters.txt
flake8
ruff check .
```

### API Functional Testing

Import the ready-to-use collection [`QRKot.postman_collection.json`](./postman_collection/QRKot.postman_collection.json) into **Postman** to run end-to-end endpoint checks. Detailed setup and execution instructions are available in the [Postman Collection Guide](./postman_collection/README.md).
