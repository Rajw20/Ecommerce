"""NEXORA - polished Tkinter customer storefront."""
import os, tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from pathlib import Path
import requests
from dotenv import load_dotenv

ROOT_DIR=Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR/'.env')
API=os.getenv('NEXORA_API_URL','http://127.0.0.1:8001').rstrip('/')
NAVY='#142B4A'; BLUE='#2463A5'; ORANGE='#FF9D24'; BG='#F3F6FB'; WHITE='#FFFFFF'; TEXT='#172B4D'; MUTED='#66758A'

class NexoraApp:
    def __init__(self, root):
        self.root=root; self.root.title('NEXORA | Smart Commerce'); self.root.geometry('1180x760'); self.root.minsize(960,650); self.root.configure(bg=BG)
        self.token=None; self.customer=None; self.products=[]; self.search=tk.StringVar(); self.category=tk.StringVar(value='All')
        self.logo_image=tk.PhotoImage(file=str(ROOT_DIR/'frontend'/'nexora_logo.png')).subsample(10,10)
        self.style=ttk.Style(); self.style.theme_use('clam'); self.style.configure('Treeview',rowheight=30,font=('Segoe UI',10)); self.style.configure('Treeview.Heading',font=('Segoe UI',10,'bold'))
        self.show_auth()
    def request(self, method, path, **kwargs):
        headers=kwargs.pop('headers',{})
        if self.token: headers['Authorization']='Bearer '+self.token
        try:
            r=requests.request(method,API+path,headers=headers,timeout=12,**kwargs)
            if r.status_code>=400:
                try: detail=r.json().get('detail',r.text)
                except Exception: detail=r.text
                raise RuntimeError(str(detail))
            return r.json() if r.content else {}
        except requests.RequestException as e: raise RuntimeError(f'Cannot reach NEXORA API at {API}. Start the API first.\n{e}')
    def clear(self):
        for w in self.root.winfo_children(): w.destroy()
    def brand(self,parent,small=False):
        f=tk.Frame(parent,bg=NAVY,padx=18,pady=12); tk.Label(f,image=self.logo_image,bg=NAVY).pack(side='left',padx=(0,10)); tk.Label(f,text='NEXORA',font=('Segoe UI',22 if not small else 17,'bold'),fg=WHITE,bg=NAVY).pack(side='left'); tk.Label(f,text='SMART COMMERCE',font=('Segoe UI',8,'bold'),fg='#AFC8E8',bg=NAVY).pack(side='left',padx=12); return f
    def show_auth(self):
        self.clear(); self.root.configure(bg=BG)
        outer=tk.Frame(self.root,bg=BG); outer.pack(fill='both',expand=True)
        left=tk.Frame(outer,bg=NAVY,width=430); left.pack(side='left',fill='both'); left.pack_propagate(False)
        tk.Label(left,image=self.logo_image,bg=NAVY).pack(pady=(125,20))
        tk.Label(left,text='NEXORA',font=('Segoe UI',32,'bold'),fg=WHITE,bg=NAVY).pack()
        tk.Label(left,text='Discover more. Shop smarter.',font=('Segoe UI',15),fg='#C7D8EC',bg=NAVY).pack(pady=12)
        tk.Label(left,text='A fresh way to shop your everyday favourites.',font=('Segoe UI',10),fg='#AFC8E8',bg=NAVY).pack(pady=4)
        panel=tk.Frame(outer,bg=WHITE,padx=52,pady=35); panel.pack(side='left',fill='both',expand=True)
        tk.Label(panel,text='Welcome to NEXORA',font=('Segoe UI',25,'bold'),fg=TEXT,bg=WHITE).pack(anchor='w',pady=(75,5))
        tk.Label(panel,text='Sign in or create an account to continue.',font=('Segoe UI',11),fg=MUTED,bg=WHITE).pack(anchor='w',pady=(0,24))
        tabs=tk.Frame(panel,bg=WHITE); tabs.pack(anchor='w',pady=4)
        self.auth_mode=tk.StringVar(value='login')
        ttk.Button(tabs,text='Login',command=lambda:self.auth_form(panel,'login')).pack(side='left',padx=(0,8))
        ttk.Button(tabs,text='Create account',command=lambda:self.auth_form(panel,'register')).pack(side='left')
        self.auth_body=tk.Frame(panel,bg=WHITE); self.auth_body.pack(fill='x',pady=18)
        self.auth_form(panel,'login')
    def auth_form(self,panel,mode):
        self.auth_mode.set(mode)
        for w in self.auth_body.winfo_children(): w.destroy()
        fields=[]
        def field(label,show=None):
            tk.Label(self.auth_body,text=label,font=('Segoe UI',10,'bold'),fg=TEXT,bg=WHITE).pack(anchor='w',pady=(10,5))
            e=ttk.Entry(self.auth_body,width=43,show=show); e.pack(fill='x',ipady=8); fields.append(e); return e
        if mode=='register': field('Full name'); email=field('Email address'); pw=field('Password (minimum 8 characters)','•'); field('Phone (optional)'); field('Delivery address (optional)')
        else: email=field('Email address'); pw=field('Password','•')
        def submit():
            vals=[x.get().strip() for x in fields]
            try:
                if mode=='login': data=self.request('POST','/auth/login',json={'email':vals[0],'password':vals[1]})
                else:
                    if len(vals[1])<8: raise ValueError('Password must contain at least 8 characters')
                    data=self.request('POST','/auth/register',json={'name':vals[0],'email':vals[1],'password':vals[2],'phone':vals[3],'address':vals[4]})
                self.token=data['token']; self.customer=data['customer']; self.show_store()
            except Exception as e: messagebox.showerror('NEXORA',str(e))
        ttk.Button(self.auth_body,text='Continue to NEXORA',command=submit).pack(fill='x',pady=24,ipady=7)
        if mode=='login': tk.Label(self.auth_body,text='New here? Choose Create account above.',bg=WHITE,fg=MUTED).pack(anchor='w')
    def show_store(self):
        self.clear(); self.root.configure(bg=BG)
        header=tk.Frame(self.root,bg=NAVY); header.pack(fill='x')
        self.brand(header,True).pack(side='left')
        searchbox=tk.Entry(header,textvariable=self.search,font=('Segoe UI',11),width=35,relief='flat'); searchbox.pack(side='left',padx=35,ipady=9); searchbox.insert(0,'')
        ttk.Button(header,text='Search',command=self.render_products).pack(side='left')
        tk.Label(header,text=f'Hello, {self.customer["name"]}',font=('Segoe UI',10,'bold'),fg=WHITE,bg=NAVY).pack(side='right',padx=15)
        ttk.Button(header,text='Logout',command=self.logout).pack(side='right',padx=8,pady=12)
        nav=tk.Frame(self.root,bg=WHITE,padx=18,pady=10); nav.pack(fill='x')
        for label,fn in [('Home',self.render_products),('My Cart',self.show_cart),('My Orders',self.show_orders)]: ttk.Button(nav,text=label,command=fn).pack(side='left',padx=5)
        self.content=tk.Frame(self.root,bg=BG,padx=24,pady=18); self.content.pack(fill='both',expand=True)
        self.render_products()
    def heading(self,title,subtitle=''):
        tk.Label(self.content,text=title,font=('Segoe UI',23,'bold'),fg=TEXT,bg=BG).pack(anchor='w')
        if subtitle: tk.Label(self.content,text=subtitle,font=('Segoe UI',10),fg=MUTED,bg=BG).pack(anchor='w',pady=(3,14))
    def render_products(self):
        for w in self.content.winfo_children(): w.destroy()
        self.heading('Find your next favourite','Thoughtful picks for work, play and everyday life.')
        try: self.products=self.request('GET','/products')
        except Exception as e: messagebox.showerror('Product catalogue',str(e)); return
        cats=['All']+sorted({p.get('category') or 'General' for p in self.products})
        bar=tk.Frame(self.content,bg=BG); bar.pack(fill='x',pady=(0,12))
        tk.Label(bar,text='Category',bg=BG,fg=TEXT).pack(side='left')
        cb=ttk.Combobox(bar,textvariable=self.category,values=cats,state='readonly',width=20); cb.pack(side='left',padx=8); cb.bind('<<ComboboxSelected>>',lambda e:self.draw_cards())
        self.card_area=tk.Frame(self.content,bg=BG); self.card_area.pack(fill='both',expand=True)
        self.draw_cards()
    def draw_cards(self):
        for w in self.card_area.winfo_children(): w.destroy()
        q=self.search.get().strip().lower(); cat=self.category.get()
        items=[p for p in self.products if (cat=='All' or p.get('category')==cat) and (not q or q in p['product_name'].lower() or q in (p.get('category') or '').lower())]
        if not items: tk.Label(self.card_area,text='No products match your search.',bg=BG,fg=MUTED,font=('Segoe UI',12)).pack(pady=40); return
        for i,p in enumerate(items):
            card=tk.Frame(self.card_area,bg=WHITE,highlightbackground='#E0E7F0',highlightthickness=1,padx=18,pady=15); card.grid(row=i//3,column=i%3,sticky='nsew',padx=8,pady=8)
            self.card_area.grid_columnconfigure(i%3,weight=1)
            tk.Label(card,text='✦',font=('Segoe UI',25),fg=ORANGE,bg=WHITE).pack(anchor='w')
            tk.Label(card,text=p['product_name'],font=('Segoe UI',14,'bold'),fg=TEXT,bg=WHITE,wraplength=260).pack(anchor='w',pady=(6,2))
            tk.Label(card,text=p.get('category','General'),font=('Segoe UI',9,'bold'),fg=BLUE,bg=WHITE).pack(anchor='w')
            tk.Label(card,text=p.get('description',''),font=('Segoe UI',9),fg=MUTED,bg=WHITE,wraplength=260,justify='left').pack(anchor='w',pady=9)
            tk.Label(card,text=f'₹{p["price"]:,.2f}',font=('Segoe UI',18,'bold'),fg=TEXT,bg=WHITE).pack(anchor='w')
            stock='In stock' if p['stock']>0 else 'Out of stock'; tk.Label(card,text=f'{stock} · {p["stock"]} available',font=('Segoe UI',9),fg='#21835B' if p['stock']>0 else '#B33A3A',bg=WHITE).pack(anchor='w',pady=5)
            ttk.Button(card,text='Add to cart',command=lambda pid=p['product_id']:self.add_to_cart(pid)).pack(fill='x',pady=(8,0))
    def add_to_cart(self,pid):
        try: self.request('POST','/cart',json={'product_id':pid,'quantity':1}); messagebox.showinfo('NEXORA','Added to your cart.')
        except Exception as e: messagebox.showerror('Cart',str(e))
    def show_cart(self):
        for w in self.content.winfo_children(): w.destroy()
        self.heading('Your shopping cart','Review items, update quantities or remove products.')
        try: data=self.request('GET','/cart')
        except Exception as e: messagebox.showerror('Cart',str(e)); return
        if not data['items']: tk.Label(self.content,text='Your cart is empty. Explore the catalogue to add something.',bg=BG,fg=MUTED,font=('Segoe UI',12)).pack(pady=40); return
        cols=('cart_id','product_name','price','quantity','subtotal'); tree=ttk.Treeview(self.content,columns=cols,show='headings',height=10)
        for c,t in zip(cols,['Cart ID','Product','Price','Qty','Subtotal']): tree.heading(c,text=t); tree.column(c,width=150)
        tree.pack(fill='x',pady=10)
        for x in data['items']: tree.insert('','end',iid=str(x['cart_id']),values=(x['cart_id'],x['product_name'],f'₹{x["price"]:,.2f}',x['quantity'],f'₹{x["subtotal"]:,.2f}'))
        tk.Label(self.content,text=f'Total: ₹{data["total"]:,.2f}',font=('Segoe UI',20,'bold'),bg=BG,fg=TEXT).pack(anchor='e',pady=12)
        actions=tk.Frame(self.content,bg=BG); actions.pack(anchor='e')
        def update():
            sel=tree.selection()
            if not sel: messagebox.showwarning('Cart','Select an item first.'); return
            qty=simpledialog.askinteger('Update quantity','Enter new quantity:',minvalue=1,maxvalue=99)
            if qty:
                try:self.request('PUT',f'/cart/{sel[0]}',json={'quantity':qty});self.show_cart()
                except Exception as e:messagebox.showerror('Cart',str(e))
        def remove():
            sel=tree.selection()
            if not sel: messagebox.showwarning('Cart','Select an item first.'); return
            try:self.request('DELETE',f'/cart/{sel[0]}');self.show_cart()
            except Exception as e:messagebox.showerror('Cart',str(e))
        ttk.Button(actions,text='Update quantity',command=update).pack(side='left',padx=5); ttk.Button(actions,text='Remove item',command=remove).pack(side='left',padx=5); ttk.Button(actions,text='Proceed to checkout',command=self.checkout).pack(side='left',padx=5)
    def checkout(self):
        address=simpledialog.askstring('Delivery address','Enter delivery address:')
        if not address or len(address.strip())<5:return
        method=simpledialog.askstring('Payment method','Enter COD, UPI_DEMO or CARD_DEMO:\nDemo payment does not charge real money.')
        if not method:return
        method=method.strip().upper()
        if method not in ('COD','UPI_DEMO','CARD_DEMO'): messagebox.showwarning('Payment','Choose COD, UPI_DEMO or CARD_DEMO.'); return
        if not messagebox.askyesno('Confirm order',f'Place order using {method}?\nDemo payment is simulated only.'):return
        try:
            result=self.request('POST','/checkout',json={'payment_method':method,'address':address.strip()})
            messagebox.showinfo('Purchase successful',f'{result["message"]}!\nOrder #{result["order_id"]}\nTotal: ₹{result["total"]:,.2f}\n{result["note"]}')
            self.show_orders()
        except Exception as e:messagebox.showerror('Checkout',str(e))
    def show_orders(self):
        for w in self.content.winfo_children(): w.destroy()
        self.heading('Your orders','Track purchases made through NEXORA.')
        try: orders=self.request('GET','/orders')
        except Exception as e: messagebox.showerror('Orders',str(e)); return
        if not orders: tk.Label(self.content,text='No orders yet.',bg=BG,fg=MUTED,font=('Segoe UI',12)).pack(pady=40); return
        for order in orders:
            box=tk.Frame(self.content,bg=WHITE,padx=16,pady=12,highlightbackground='#E0E7F0',highlightthickness=1); box.pack(fill='x',pady=7)
            tk.Label(box,text=f'Order #{order["order_id"]}   ·   {order["status"]}',font=('Segoe UI',12,'bold'),bg=WHITE,fg=TEXT).pack(anchor='w')
            tk.Label(box,text='  |  '.join(f'{x["product_name"]} × {x["quantity"]}' for x in order['items']),bg=WHITE,fg=MUTED).pack(anchor='w',pady=5)
            tk.Label(box,text=f'Total ₹{order["total"]:,.2f}',font=('Segoe UI',11,'bold'),bg=WHITE,fg=BLUE).pack(anchor='e')
    def logout(self):
        try:self.request('POST','/auth/logout')
        except Exception:pass
        self.token=None;self.customer=None;self.show_auth()

def run_storefront():
    root=tk.Tk(); NexoraApp(root); root.mainloop()
if __name__=='__main__':run_storefront()
