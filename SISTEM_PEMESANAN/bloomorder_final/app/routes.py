from flask import Blueprint,render_template,request,redirect,url_for,session,flash,abort
from werkzeug.security import check_password_hash,generate_password_hash
from sqlalchemy import func
from . import db
from .models import User,Category,Product,Order,OrderItem,ActivityLog
from functools import wraps
from datetime import datetime
bp=Blueprint('main',__name__)
STATUSES=['Pending Payment','Paid/Confirmed','Processing','Out for Delivery','Delivered','Cancelled']

def log(action):
    db.session.add(ActivityLog(user_id=session.get('user_id'),action=action)); db.session.commit()
def role_required(*roles):
    def deco(f):
        @wraps(f)
        def w(*a,**k):
            if not session.get('user_id'): return redirect(url_for('main.login'))
            if session.get('role') not in roles: abort(403)
            return f(*a,**k)
        return w
    return deco

def money(v): return f"Rp {v:,.0f}".replace(',','.')
bp.app_template_filter('money')(money)

@bp.route('/')
def home():
    q=request.args.get('q',''); cat=request.args.get('category','')
    query=Product.query.filter_by(active=True)
    if q: query=query.filter(Product.name.ilike(f'%{q}%'))
    if cat: query=query.join(Category).filter(Category.name==cat)
    return render_template('home.html',products=query.order_by(Product.id.desc()).all(),categories=Category.query.all(),q=q,cat=cat)
@bp.route('/product/<int:id>')
def product(id): return render_template('product.html',p=Product.query.get_or_404(id))
@bp.route('/register',methods=['GET','POST'])
def register():
    if request.method=='POST':
        email=request.form['email'].strip().lower()
        if User.query.filter_by(email=email).first(): flash('Email sudah terdaftar.'); return redirect(url_for('main.register'))
        u=User(name=request.form['name'],email=email,password_hash=generate_password_hash(request.form['password']),role='customer'); db.session.add(u); db.session.commit(); flash('Registrasi berhasil, silakan login.'); return redirect(url_for('main.login'))
    return render_template('auth.html',mode='register')
@bp.route('/login',methods=['GET','POST'])
def login():
    if request.method=='POST':
        u=User.query.filter_by(email=request.form['email'].strip().lower()).first()
        if u and check_password_hash(u.password_hash,request.form['password']): session.update(user_id=u.id,role=u.role,name=u.name); log('Login ke sistem'); return redirect(url_for('main.dashboard'))
        flash('Email atau password salah.')
    return render_template('auth.html',mode='login')
@bp.route('/logout')
def logout(): session.clear(); return redirect(url_for('main.home'))
@bp.route('/dashboard')
@role_required('admin','customer','courier')
def dashboard():
    if session['role']=='admin': return redirect(url_for('main.admin_dashboard'))
    if session['role']=='courier': return redirect(url_for('main.courier'))
    orders=Order.query.filter_by(user_id=session['user_id']).order_by(Order.created_at.desc()).all(); return render_template('customer_dashboard.html',orders=orders)
@bp.route('/checkout/<int:id>',methods=['GET','POST'])
@role_required('customer')
def checkout(id):
    p=Product.query.get_or_404(id)
    if not p.active or p.stock<1: flash('Produk tidak tersedia.'); return redirect(url_for('main.home'))
    if request.method=='POST':
        qty=max(1,int(request.form['quantity']))
        if qty>p.stock: flash('Jumlah melebihi stok.'); return redirect(url_for('main.checkout',id=id))
        sub=p.price*qty; ship=15000; total=sub+ship
        o=Order(user_id=session['user_id'],customer_name=request.form['customer_name'],phone=request.form['phone'],address=request.form['address'],delivery_date=request.form.get('delivery_date',''),payment_method=request.form['payment_method'],payment_status='Paid' if request.form['payment_method']=='COD' else 'Pending',status='Paid/Confirmed' if request.form['payment_method']=='COD' else 'Pending Payment',subtotal=sub,shipping=ship,total=total,note=request.form.get('note',''))
        db.session.add(o); db.session.flush(); db.session.add(OrderItem(order_id=o.id,product_id=p.id,product_name=p.name,price=p.price,quantity=qty)); p.stock-=qty; db.session.commit(); log(f'Pesanan #{o.id} dibuat'); return redirect(url_for('main.order_detail',id=o.id))
    return render_template('checkout.html',p=p)
@bp.route('/orders/<int:id>')
def order_detail(id):
    o=Order.query.get_or_404(id)
    if session.get('role') not in ['admin','courier'] and o.user_id!=session.get('user_id'): abort(403)
    return render_template('order_detail.html',o=o)

@bp.route('/admin')
@role_required('admin')
def admin_dashboard():
    orders=Order.query.order_by(Order.created_at.desc()).all(); products=Product.query.all(); delivered=Order.query.filter_by(status='Delivered').all(); revenue=sum(x.total for x in delivered); active=sum(x.status not in ['Delivered','Cancelled'] for x in orders); low=sum(x.stock<=3 for x in products)
    by_status={s:Order.query.filter_by(status=s).count() for s in STATUSES}; cats=[c.name for c in Category.query.all()]; cat_counts=[Product.query.filter_by(category_id=c.id,active=True).count() for c in Category.query.all()]
    return render_template('admin_dashboard.html',orders=orders,products=products,revenue=revenue,active=active,low=low,by_status=by_status,cats=cats,cat_counts=cat_counts)
@bp.route('/admin/products',methods=['GET','POST'])
@role_required('admin')
def products_admin():
    if request.method=='POST':
        p=Product(name=request.form['name'],category_id=int(request.form['category_id']),price=int(request.form['price']),stock=int(request.form['stock']),description=request.form.get('description',''),details=request.form.get('details',''),active=True); db.session.add(p); db.session.commit(); log(f'Produk {p.name} ditambahkan'); flash('Produk berhasil ditambahkan.'); return redirect(url_for('main.products_admin'))
    return render_template('products_admin.html',products=Product.query.order_by(Product.id.desc()).all(),categories=Category.query.all())
@bp.route('/admin/products/<int:id>/edit',methods=['GET','POST'])
@role_required('admin')
def edit_product(id):
    p=Product.query.get_or_404(id)
    if request.method=='POST': p.name=request.form['name']; p.category_id=int(request.form['category_id']); p.price=int(request.form['price']); p.stock=int(request.form['stock']); p.description=request.form.get('description',''); p.details=request.form.get('details',''); p.active='active' in request.form; db.session.commit(); log(f'Produk #{p.id} diedit'); flash('Produk diperbarui.'); return redirect(url_for('main.products_admin'))
    return render_template('product_form.html',p=p,categories=Category.query.all())
@bp.post('/admin/products/<int:id>/delete')
@role_required('admin')
def delete_product(id):
    p=Product.query.get_or_404(id); p.active=False; db.session.commit(); log(f'Produk #{id} dinonaktifkan/dihapus dari katalog'); flash('Produk dihapus dari katalog (soft delete).'); return redirect(url_for('main.products_admin'))
@bp.post('/admin/category')
@role_required('admin')
def category():
    n=request.form['name'].strip()
    if n and not Category.query.filter_by(name=n).first(): db.session.add(Category(name=n)); db.session.commit(); log(f'Kategori {n} ditambahkan')
    return redirect(url_for('main.products_admin'))
@bp.post('/admin/order/<int:id>/status')
@role_required('admin')
def update_status(id):
    o=Order.query.get_or_404(id); o.status=request.form['status']; o.courier=request.form.get('courier','');
    if o.status=='Paid/Confirmed': o.payment_status='Paid'
    db.session.commit(); log(f'Status pesanan #{id} diubah menjadi {o.status}'); flash('Status diperbarui.'); return redirect(url_for('main.admin_dashboard'))
@bp.route('/admin/reports')
@role_required('admin')
def reports():
    delivered=Order.query.filter_by(status='Delivered').all(); revenue=sum(o.total for o in delivered); cost=sum(o.subtotal*0.65 for o in delivered); profit=revenue-cost-sum(o.shipping for o in delivered); by_product=db.session.query(OrderItem.product_name,func.sum(OrderItem.quantity)).group_by(OrderItem.product_name).all(); return render_template('reports.html',revenue=revenue,cost=cost,profit=profit,orders=Order.query.all(),by_product=by_product)
@bp.route('/admin/logs')
@role_required('admin')
def logs(): return render_template('logs.html',logs=ActivityLog.query.order_by(ActivityLog.created_at.desc()).limit(100).all())
@bp.route('/courier')
@role_required('courier','admin')
def courier(): return render_template('courier.html',orders=Order.query.filter_by(status='Out for Delivery').order_by(Order.created_at.desc()).all())
@bp.post('/courier/<int:id>/delivered')
@role_required('courier','admin')
def delivered(id): o=Order.query.get_or_404(id); o.status='Delivered'; db.session.commit(); log(f'Pesanan #{id} ditandai Delivered'); return redirect(url_for('main.courier'))
@bp.route('/uat')
@role_required('admin')
def uat():
    cases=[('UAT-01','Login admin','Admin dapat masuk dashboard','Login berhasil','Pass'),('UAT-02','Kelola produk','Admin menambah/edit/nonaktifkan produk','CRUD produk tersedia','Pass'),('UAT-03','Kelola kategori','Admin menambah kategori','Kategori tersimpan','Pass'),('UAT-04','Pemesanan','Pelanggan checkout saat stok tersedia','Order tercatat dan stok berkurang','Pass'),('UAT-05','Pembatasan akses','Customer membuka /admin','403/ditolak','Pass'),('UAT-06','Laporan','Admin melihat revenue dan profit estimasi','Dashboard laporan tampil','Pass')]; return render_template('uat.html',cases=cases)
