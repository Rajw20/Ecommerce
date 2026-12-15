"""NEXORA customer storefront API. Runs separately from the original product admin API."""
from __future__ import annotations
import hashlib, hmac, secrets
from typing import Optional
from fastapi import FastAPI, HTTPException, Header, Depends
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from database.connection import get_connection

app = FastAPI(title="NEXORA Store API", version="1.0.0", description="Customer shopping, cart, checkout and order APIs")
_sessions: dict[str, int] = {}

class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=100)
    password: str = Field(min_length=8, max_length=128)
    phone: str = Field(default="", max_length=15)
    address: str = Field(default="", max_length=255)
class LoginIn(BaseModel):
    email: str
    password: str
class CartIn(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(default=1, ge=1, le=99)
class QuantityIn(BaseModel):
    quantity: int = Field(ge=1, le=99)
class CheckoutIn(BaseModel):
    payment_method: str = Field(pattern="^(COD|UPI_DEMO|CARD_DEMO)$")
    address: str = Field(min_length=5, max_length=255)

def _hash_password(password: str, salt: Optional[bytes] = None) -> str:
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 240000)
    return salt.hex() + "$" + digest.hex()
def _verify_password(password: str, stored: str) -> bool:
    try:
        salt_hex, digest_hex = stored.split("$", 1)
        actual = _hash_password(password, bytes.fromhex(salt_hex)).split("$", 1)[1]
        return hmac.compare_digest(actual, digest_hex)
    except Exception:
        return False

def _customer_id(authorization: Optional[str] = Header(default=None)) -> int:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(401, "Please log in to continue")
    token = authorization.split(" ", 1)[1].strip()
    customer_id = _sessions.get(token)
    if not customer_id:
        raise HTTPException(401, "Session expired. Please log in again")
    return customer_id

def _fetch_products(cursor):
    cursor.execute("SELECT product_id, product_name, category, price, stock, description FROM products ORDER BY product_id")
    return [dict(product_id=r[0], product_name=r[1], category=r[2] or "General", price=float(r[3]), stock=int(r[4] or 0), description=r[5] or "") for r in cursor.fetchall()]

@app.get("/", include_in_schema=False)
def home():
    return FileResponse(Path(__file__).resolve().parent.parent / "frontend" / "web" / "index.html")
@app.get("/health")
def health(): return {"status":"ok"}
@app.post("/auth/register", status_code=201)
def register(data: RegisterIn):
    email=data.email.strip().lower()
    if "@" not in email: raise HTTPException(400,"Enter a valid email address")
    con=get_connection()
    try:
        cur=con.cursor()
        cur.execute("SELECT customer_id FROM customers WHERE LOWER(email)=:email", {"email":email})
        if cur.fetchone(): raise HTTPException(409,"An account with this email already exists")
        cur.execute("INSERT INTO customers (name,email,password,phone,address) VALUES (:name,:email,:password,:phone,:address) RETURNING customer_id INTO :new_id", {"name":data.name.strip(),"email":email,"password":_hash_password(data.password),"phone":data.phone.strip(),"address":data.address.strip(),"new_id":cur.var(int)})
        cid=cur.bindvars["new_id"].getvalue()[0]; con.commit()
        token=secrets.token_urlsafe(32); _sessions[token]=cid
        return {"message":"Account created", "token":token,"customer":{"customer_id":cid,"name":data.name.strip(),"email":email}}
    except HTTPException: con.rollback(); raise
    except Exception as exc: con.rollback(); raise HTTPException(503,f"Registration failed: {exc}")
    finally: con.close()
@app.post("/auth/login")
def login(data: LoginIn):
    con=get_connection()
    try:
        cur=con.cursor(); cur.execute("SELECT customer_id,name,email,password FROM customers WHERE LOWER(email)=:email",{"email":data.email.strip().lower()}); row=cur.fetchone()
        if not row or not _verify_password(data.password,row[3]): raise HTTPException(401,"Incorrect email or password")
        token=secrets.token_urlsafe(32); _sessions[token]=int(row[0])
        return {"message":"Login successful","token":token,"customer":{"customer_id":row[0],"name":row[1],"email":row[2]}}
    except HTTPException: raise
    except Exception as exc: raise HTTPException(503,f"Login failed: {exc}")
    finally: con.close()
@app.post("/auth/logout")
def logout(cid: int=Depends(_customer_id), authorization: Optional[str]=Header(default=None)):
    if authorization: _sessions.pop(authorization.split(" ",1)[1].strip(),None)
    return {"message":"Logged out"}
@app.get("/products")
def products():
    con=get_connection()
    try:
        with con.cursor() as cur: return _fetch_products(cur)
    except Exception as exc: raise HTTPException(503,f"Could not load products: {exc}")
    finally: con.close()
@app.get("/cart")
def get_cart(cid:int=Depends(_customer_id)):
    con=get_connection()
    try:
        cur=con.cursor(); cur.execute("SELECT c.cart_id,c.product_id,p.product_name,p.category,p.price,p.stock,c.quantity FROM cart c JOIN products p ON p.product_id=c.product_id WHERE c.customer_id=:cid ORDER BY c.cart_id",{"cid":cid})
        items=[dict(cart_id=r[0],product_id=r[1],product_name=r[2],category=r[3],price=float(r[4]),stock=int(r[5] or 0),quantity=int(r[6]),subtotal=float(r[4])*int(r[6])) for r in cur.fetchall()]
        return {"items":items,"total":round(sum(x['subtotal'] for x in items),2),"count":sum(x['quantity'] for x in items)}
    except Exception as exc: raise HTTPException(503,f"Could not load cart: {exc}")
    finally: con.close()
@app.post("/cart",status_code=201)
def add_cart(data:CartIn,cid:int=Depends(_customer_id)):
    con=get_connection()
    try:
        cur=con.cursor(); cur.execute("SELECT stock FROM products WHERE product_id=:pid",{"pid":data.product_id}); row=cur.fetchone()
        if not row: raise HTTPException(404,"Product not found")
        if int(row[0] or 0)<data.quantity: raise HTTPException(400,"Not enough stock available")
        cur.execute("SELECT cart_id,quantity FROM cart WHERE customer_id=:cid AND product_id=:pid",{"cid":cid,"pid":data.product_id}); existing=cur.fetchone()
        if existing: cur.execute("UPDATE cart SET quantity=:qty WHERE cart_id=:id",{"qty":int(existing[1])+data.quantity,"id":existing[0]})
        else: cur.execute("INSERT INTO cart(customer_id,product_id,quantity) VALUES(:cid,:pid,:qty)",{"cid":cid,"pid":data.product_id,"qty":data.quantity})
        con.commit(); return {"message":"Added to cart"}
    except HTTPException: con.rollback(); raise
    except Exception as exc: con.rollback(); raise HTTPException(503,f"Could not update cart: {exc}")
    finally: con.close()
@app.put("/cart/{cart_id}")
def update_cart(cart_id:int,data:QuantityIn,cid:int=Depends(_customer_id)):
    con=get_connection()
    try:
        cur=con.cursor(); cur.execute("SELECT c.product_id,p.stock FROM cart c JOIN products p ON p.product_id=c.product_id WHERE c.cart_id=:id AND c.customer_id=:cid",{"id":cart_id,"cid":cid}); row=cur.fetchone()
        if not row: raise HTTPException(404,"Cart item not found")
        if data.quantity>int(row[1] or 0): raise HTTPException(400,"Quantity exceeds available stock")
        cur.execute("UPDATE cart SET quantity=:qty WHERE cart_id=:id",{"qty":data.quantity,"id":cart_id}); con.commit(); return {"message":"Cart updated"}
    except HTTPException: con.rollback(); raise
    except Exception as exc: con.rollback(); raise HTTPException(503,str(exc))
    finally: con.close()
@app.delete("/cart/{cart_id}")
def remove_cart(cart_id:int,cid:int=Depends(_customer_id)):
    con=get_connection()
    try:
        cur=con.cursor(); cur.execute("DELETE FROM cart WHERE cart_id=:id AND customer_id=:cid",{"id":cart_id,"cid":cid})
        if cur.rowcount==0: raise HTTPException(404,"Cart item not found")
        con.commit(); return {"message":"Item removed"}
    except HTTPException: con.rollback(); raise
    except Exception as exc: con.rollback(); raise HTTPException(503,str(exc))
    finally: con.close()
@app.post("/checkout",status_code=201)
def checkout(data:CheckoutIn,cid:int=Depends(_customer_id)):
    con=get_connection()
    try:
        cur=con.cursor(); cur.execute("SELECT c.product_id,c.quantity,p.price,p.stock,p.product_name FROM cart c JOIN products p ON p.product_id=c.product_id WHERE c.customer_id=:cid",{"cid":cid}); rows=cur.fetchall()
        if not rows: raise HTTPException(400,"Your cart is empty")
        total=0
        for pid,qty,price,stock,name in rows:
            if int(qty)>int(stock or 0): raise HTTPException(400,f"Insufficient stock for {name}")
            total += float(price)*int(qty)
        payment_status="PENDING" if data.payment_method=="COD" else "DEMO_PAID"
        order_status="Placed" if data.payment_method=="COD" else "Paid (Demo)"
        cur.execute("INSERT INTO orders(customer_id,total_amount,status) VALUES(:cid,:total,:status) RETURNING order_id INTO :oid",{"cid":cid,"total":total,"status":order_status,"oid":cur.var(int)})
        oid=cur.bindvars["oid"].getvalue()[0]
        for pid,qty,price,stock,name in rows:
            cur.execute("INSERT INTO order_details(order_id,product_id,quantity,price) VALUES(:oid,:pid,:qty,:price)",{"oid":oid,"pid":pid,"qty":qty,"price":price})
            cur.execute("UPDATE products SET stock=stock-:qty WHERE product_id=:pid",{"qty":qty,"pid":pid})
        cur.execute("DELETE FROM cart WHERE customer_id=:cid",{"cid":cid})
        con.commit()
        return {"message":"Purchase successful" if payment_status=="DEMO_PAID" else "Order placed successfully","order_id":int(oid),"total":round(total,2),"payment_method":data.payment_method,"payment_status":payment_status,"note":"Demo payment only. No real money was charged." if payment_status=="DEMO_PAID" else "Pay on delivery."}
    except HTTPException: con.rollback(); raise
    except Exception as exc: con.rollback(); raise HTTPException(503,f"Checkout failed: {exc}")
    finally: con.close()
@app.get("/orders")
def orders(cid:int=Depends(_customer_id)):
    con=get_connection()
    try:
        cur=con.cursor(); cur.execute("SELECT order_id,order_date,total_amount,status FROM orders WHERE customer_id=:cid ORDER BY order_date DESC,order_id DESC",{"cid":cid}); result=[]
        for oid,dt,total,status in cur.fetchall():
            cur.execute("SELECT od.product_id,p.product_name,od.quantity,od.price FROM order_details od JOIN products p ON p.product_id=od.product_id WHERE od.order_id=:oid",{"oid":oid})
            lines=[dict(product_id=r[0],product_name=r[1],quantity=r[2],price=float(r[3])) for r in cur.fetchall()]
            result.append(dict(order_id=oid,order_date=dt.isoformat() if dt else None,total=float(total or 0),status=status,items=lines))
        return result
    except Exception as exc: raise HTTPException(503,f"Could not load orders: {exc}")
    finally: con.close()

# Serve the responsive NEXORA storefront assets from the same origin as the API.
_WEB_ASSETS = Path(__file__).resolve().parent.parent / "frontend" / "web" / "assets"
app.mount("/assets", StaticFiles(directory=str(_WEB_ASSETS)), name="web-assets")
