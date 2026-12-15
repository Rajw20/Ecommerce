# E-Commerce Management System

Starter desktop e-commerce project using **Python + Tkinter + FastAPI + Oracle Database**.

## Features included
- Tkinter desktop product catalogue
- FastAPI REST API
- Oracle Database connection using `oracledb`
- List and add products
- SQL setup script with sample products
- Environment-based database configuration

> This is a starter project. Customer authentication, cart, checkout, orders, payment integration and admin roles are planned extensions, not yet implemented. Payment is not connected.

## Requirements
- Python 3.10+
- Oracle Database (for example Oracle XE) and a schema/user
- Windows, macOS or Linux

## 1. Create and activate a virtual environment (Windows PowerShell)
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```
If `py` is unavailable, use `python`.

## 2. Configure Oracle
Create a dedicated schema/user in Oracle (do not use SYSTEM for the application). Run `database/tables.sql` while connected as that application user.

Copy `.env.example` to `.env` and update the connection settings:
```env
ORACLE_USER=ecommerce
ORACLE_PASSWORD=your_password
ORACLE_DSN=localhost:1521/XEPDB1
```
The DSN must match your Oracle service name. `XEPDB1` is common in some XE installations, but check your installation.

## 3. Start the API
Run from the project root:
```powershell
python -m uvicorn backend.main:app --reload
```
API: http://127.0.0.1:8000  
Interactive API docs: http://127.0.0.1:8000/docs

## 4. Start the desktop app
Keep the API running. Open a second terminal in the project root:
```powershell
python main.py
```

## 5. Quick test
- Open `/docs` and try `GET /products`.
- Use `POST /products` to add a product, or use the Tkinter form.
- Click **Refresh** in the desktop app to reload the catalogue.

## Project structure
```text
Ecommerce_Project/
├── backend/
│   ├── __init__.py
│   └── main.py
├── database/
│   ├── __init__.py
│   ├── connection.py
│   └── tables.sql
├── frontend/
│   ├── __init__.py
│   └── products.py
├── .env.example
├── .gitignore
├── main.py
└── requirements.txt
```

## Notes
- Keep `.env` private; never commit credentials.
- The API currently has no authentication. Do not expose it publicly or use it for real customer data until authentication, authorization, validation, logging and security review are added.
- Oracle's Thin mode is used by default; a separate Oracle Client installation is generally not needed.

## NEXORA customer storefront (added)
See `README_NEXORA.md` for setup instructions for the separate NEXORA customer app. It runs on API port 8001 and does not replace the original product admin API or Tkinter screen.
