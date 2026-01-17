# Library Management System

## Overview
A comprehensive LMS built with Python (Flask) and SQLite.
Strictly adheres to OOP Design Patterns:
- **Singleton**: ConfigurationManager, SessionManager
- **Factory**: UserFactory, ExportFactory
- **Strategy**: SearchStrategy, FineStrategy, CirculationPolicy
- **Facade**: LendingFacade
- **State**: ItemState
- **Adapter**: EmailAdapter
- **Observer**: NotificationService

## Setup

1. **Install Dependencies**
   ```bash
   pip install Flask SQLAlchemy alembic PyYAML bcrypt requests
   ```

2. **Initialize Database**
   The application uses SQLite. Tables are created automatically on first run/test.

## Running the Application

To start the API server:
```bash
python main.py
```
Access at: `http://localhost:5000`

## Running Tests

Verification scripts are available for each phase:

- **Phase 1 (Infra)**: `python -m unittest tests/verify_phase_1.py`
- **Phase 2 (Auth)**: `python -m unittest tests/verify_phase_2.py`
- **Phase 3 (Catalog)**: `python -m unittest tests/verify_phase_3.py`
- **Phase 4 (Circulation)**: `python -m unittest tests/verify_phase_4.py`
- **Phase 5 (Notification)**: `python -m unittest tests/verify_phase_5.py`
- **Phase 6 (Offline)**: `python -m unittest tests/verify_phase_6.py`
- **Phase 7 (Report)**: `python -m unittest tests/verify_phase_7.py`
- **Full E2E Test**: `python -m unittest tests/e2e_test.py`

## Directory Structure
- `app/models`: Entities and DAOs
- `app/services`: Business Logic
- `app/controllers`: Flask Blueprints
- `app/infrastructure`: Technical services (Config, Log, Facades)
- `tests`: Verification scripts
- `.agent_docs/phases`: Detailed documentation for each implementation phase.
