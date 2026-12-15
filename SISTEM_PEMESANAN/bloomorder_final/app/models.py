from . import db
from datetime import datetime

class User(db.Model):
    id=db.Column(db.Integer,primary_key=True); name=db.Column(db.String(120),nullable=False); email=db.Column(db.String(160),unique=True,nullable=False); password_hash=db.Column(db.String(255),nullable=False); role=db.Column(db.String(30),nullable=False,default='customer'); created_at=db.Column(db.DateTime,default=datetime.utcnow)
class Category(db.Model):
    id=db.Column(db.Integer,primary_key=True); name=db.Column(db.String(100),unique=True,nullable=False); products=db.relationship('Product',backref='category',lazy=True)
class Product(db.Model):
    id=db.Column(db.Integer,primary_key=True); name=db.Column(db.String(150),nullable=False); category_id=db.Column(db.Integer,db.ForeignKey('category.id'),nullable=False); price=db.Column(db.Integer,nullable=False); stock=db.Column(db.Integer,nullable=False,default=0); description=db.Column(db.Text,default=''); details=db.Column(db.Text,default=''); active=db.Column(db.Boolean,default=True); created_at=db.Column(db.DateTime,default=datetime.utcnow)
class Order(db.Model):
    id=db.Column(db.Integer,primary_key=True); user_id=db.Column(db.Integer,db.ForeignKey('user.id')); customer_name=db.Column(db.String(150),nullable=False); phone=db.Column(db.String(40),nullable=False); address=db.Column(db.Text,nullable=False); delivery_date=db.Column(db.String(30),default=''); payment_method=db.Column(db.String(40),default='Transfer'); payment_status=db.Column(db.String(30),default='Pending'); status=db.Column(db.String(40),default='Pending Payment'); subtotal=db.Column(db.Integer,default=0); shipping=db.Column(db.Integer,default=0); total=db.Column(db.Integer,default=0); courier=db.Column(db.String(100),default=''); note=db.Column(db.Text,default=''); created_at=db.Column(db.DateTime,default=datetime.utcnow); user=db.relationship('User')
class OrderItem(db.Model):
    id=db.Column(db.Integer,primary_key=True); order_id=db.Column(db.Integer,db.ForeignKey('order.id'),nullable=False); product_id=db.Column(db.Integer,db.ForeignKey('product.id'),nullable=False); product_name=db.Column(db.String(150),nullable=False); price=db.Column(db.Integer,nullable=False); quantity=db.Column(db.Integer,nullable=False); order=db.relationship('Order',backref=db.backref('items',lazy=True)); product=db.relationship('Product')
class ActivityLog(db.Model):
    id=db.Column(db.Integer,primary_key=True); user_id=db.Column(db.Integer,db.ForeignKey('user.id')); action=db.Column(db.String(200),nullable=False); created_at=db.Column(db.DateTime,default=datetime.utcnow); user=db.relationship('User')
