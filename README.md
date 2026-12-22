# NEXORA — Smart Commerce

A customer-facing desktop shopping experience built alongside the original Ecommerce starter. The original `main.py`, `backend/main.py`, `frontend/products.py`, and `database/tables.sql` are preserved. NEXORA runs as an additional FastAPI service on port **8001** and a separate Tkinter desktop app.

## Added features
- Customer registration and login (PBKDF2-HMAC-SHA256 password hashing)
- Product catalogue with category filter and search
- Add items to cart, update quantity, remove items
- Checkout with Cash on Delivery or clearly labelled simulated UPI/Card demo payment
- Order history and order line details
- NEXORA branding and logo

## Important payment note
`UPI_DEMO` and `CARD_DEMO` are simulations only. No card/UPI credentials are collected and no real payment is processed. To accept real payments, integrate a payment provider (for example Razorpay) using its official hosted checkout and server-side payment verification. Never store card numbers, CVV, UPI PINs or banking passwords.

## 1. Keep your existing Oracle configuration
Your root `.env` file is not included in this ZIP for security. Keep your existing `.env` in the project root with:

```env
ORACLE_USER=SYSTEM
ORACLE_PASSWORD=your_actual_password
ORACLE_DSN=localhost:1521/xepdb1
API_BASE_URL=http://127.0.0.1:8000
```

NEXORA also reads optional `NEXORA_API_URL`; default is `http://127.0.0.1:8001`.

## 2. Prepare the database
1. Open SQL Developer and connect to the same service and database account used by Python (your setup: `SYSTEM` on `XEPDB1`).
2. Open `database/nexora_upgrade.sql`.
3. Run it with **F5**. It creates missing customer/cart/order tables and leaves existing tables and products in place.
4. Confirm with:

```sql
SELECT table_name FROM user_tables ORDER BY table_name;
SELECT * FROM products;
```

If the tables already exist, the script safely skips their creation.

## 3. Install dependencies
From PowerShell in the project root:

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## 4. Start NEXORA API
Open terminal 1 in the project root:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.store_api:app --reload --host 127.0.0.1 --port 8001
```

API docs: http://127.0.0.1:8001/docs

## 5. Start NEXORA desktop app
Open terminal 2 in the project root:

```powershell
.\.venv\Scripts\python.exe run_nexora.py
```

Or double-click `start_nexora_api.bat` and `start_nexora_store.bat` in separate windows.

## Original app remains available
Your existing API and product admin screen remain unchanged:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --port 8000
.\.venv\Scripts\python.exe main.py
```

Do not run both Tkinter windows unless you want both the original product admin and the new customer storefront open.

## Checkout behaviour
- COD: creates an order with status `Placed` and payment status shown as pending in the API response.
- UPI_DEMO / CARD_DEMO: marks the order `Paid (Demo)` only to demonstrate the purchase-success flow. It does not charge money.
- Stock is checked and reduced at checkout; cart is cleared after a successful order transaction.

## Security and deployment
This is a local learning/demo project, not production-ready. For production, use a dedicated least-privilege Oracle schema instead of SYSTEM, HTTPS, a persistent signed session/token mechanism, rate limiting, audit logging, CSRF protections where applicable, and a real payment gateway integration. The current in-memory login sessions expire when the API restarts.
