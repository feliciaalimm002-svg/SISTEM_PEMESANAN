from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from pathlib import Path
from werkzeug.security import generate_password_hash

db = SQLAlchemy()

def create_app():
    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'ganti-secret-key-untuk-produksi'
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + str(Path(app.root_path) / 'bloomorder.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)
    from .routes import bp
    app.register_blueprint(bp)
    with app.app_context():
        db.create_all()
        from .models import User, Category, Product
        if User.query.count() == 0:
            db.session.add_all([
                User(name='Administrator', email='admin@bloomorder.local', password_hash=generate_password_hash('admin123'), role='admin'),
                User(name='Pelanggan Demo', email='customer@bloomorder.local', password_hash=generate_password_hash('customer123'), role='customer'),
                User(name='Kurir Demo', email='courier@bloomorder.local', password_hash=generate_password_hash('courier123'), role='courier')])
        if Category.query.count() == 0:
            cats = [Category(name=x) for x in ['Mawar','Wisuda','Ulang Tahun','Romantis','Custom']]
            db.session.add_all(cats); db.session.flush()
            data = [
                ('Buket Mawar Elegan','Mawar',150000,15,'Buket mawar merah dengan tampilan elegan untuk berbagai momen.'),
                ('Buket Wisuda Ceria','Wisuda',200000,12,'Pilihan buket untuk wisuda dengan nuansa ceria dan rapi.'),
                ('Pastel Harmony','Ulang Tahun',175000,10,'Rangkaian pastel lembut untuk hadiah ulang tahun.'),
                ('Romantic White','Romantis',225000,8,'Rangkaian bunga putih dengan kesan minimalis dan romantis.'),
                ('Custom Premium','Custom',300000,5,'Buket custom yang dapat disesuaikan dengan catatan pelanggan.')]
            for n,c,p,s,d in data: db.session.add(Product(name=n, category_id=Category.query.filter_by(name=c).first().id, price=p, stock=s, description=d, active=True))
        db.session.commit()
    return app
