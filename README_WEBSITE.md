# NEXORA — Responsive E-Commerce Website

This update adds a responsive, scrollable, NEXORA-branded shopping website using HTML, CSS and JavaScript, while retaining the Python + FastAPI + Oracle backend and the existing Tkinter/admin files.

## Features
- Responsive desktop/tablet/mobile layout, sticky blue header, category rail, promotional hero, product cards, footer and smooth scrolling.
- Product search, category filtering, in-stock filter and sorting.
- Customer registration/login with PBKDF2 password hashing (existing API).
- Cart add/update/remove, cart count, checkout and order confirmation.
- Order history and wishlist (wishlist stored in the browser for this demo).
- Cash on Delivery and clearly labelled simulated UPI/Card checkout. No real payment is processed.
- Existing product/admin files are retained. The storefront is served by the same FastAPI service on port 8001.

## Windows setup
1. Extract the ZIP to a new folder, for example `C:\Python\Project\NEXORA`.
2. Copy your existing `.env` file into the extracted project root. Do not share this file; it contains your Oracle password.
3. Make sure `.env` has the same Oracle details already used successfully by your project:

```env
ORACLE_USER=SYSTEM
ORACLE_PASSWORD=your_actual_password
ORACLE_DSN=localhost:1521/xepdb1
```

4. Open PowerShell in the project root and install requirements:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

If you already have a working `.venv`, you can keep using it and skip the first command.

5. In SQL Developer, connect to the same Oracle account and service used by Python (`SYSTEM` / `XEPDB1`). Run `database/nexora_upgrade.sql` with F5 only if the customer/cart/order tables have not yet been created. It is designed to leave existing tables and products in place.
6. Start the website API:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.store_api:app --reload --host 127.0.0.1 --port 8001
```

Or double-click `start_nexora_website.bat`.
7. Open **http://127.0.0.1:8001**. API docs remain at **http://127.0.0.1:8001/docs**.

## Existing application
The original admin/API entry points remain in the project:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --port 8000
.\.venv\Scripts\python.exe main.py
```

## Payment and production notes
- UPI_DEMO and CARD_DEMO are demonstrations only. They do not collect payment credentials or charge money. Real payments need a payment gateway integration and server-side verification.
- The existing API uses in-memory sessions; restarting the server logs users out. Wishlist is browser-local in this showcase version.
- This is a learning/portfolio project, not production-hardened. Before public deployment, use a least-privilege Oracle user instead of SYSTEM, HTTPS, persistent signed sessions, rate limiting, CSRF protections where applicable, security review, and a real payment provider.
