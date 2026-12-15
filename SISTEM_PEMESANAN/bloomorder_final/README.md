# BloomOrder — Sistem Informasi Pemesanan Bunga Berbasis Web

Versi 1.0 — prototype aplikatif untuk tugas akhir.

## Aktor
- Admin: dashboard, produk, kategori, stok, pesanan, laporan, log, UAT.
- Customer: registrasi/login, katalog, detail produk, checkout, riwayat dan tracking.
- Courier: daftar pengiriman dan update Delivered.

## Demo akun
- Admin: admin@bloomorder.local / admin123
- Customer: customer@bloomorder.local / customer123
- Courier: courier@bloomorder.local / courier123

## Menjalankan
```bash
python -m venv .venv
.venv\\Scripts\\activate
pip install -r requirements.txt
python run.py
```
Buka http://127.0.0.1:5000

## Struktur
- `run.py`: entry point Flask.
- `app/__init__.py`: konfigurasi aplikasi, database, seed data.
- `app/models.py`: model User, Category, Product, Order, OrderItem, ActivityLog.
- `app/routes.py`: routing, autentikasi, role guard, CRUD, transaksi, laporan, UAT.
- `app/templates/`: antarmuka per halaman.
- `app/static/css/app.css`: desain responsif.
- `app/bloomorder.db`: SQLite dibuat otomatis saat pertama dijalankan.

## Catatan akademik
Laporan profit menggunakan asumsi modal 65% dari subtotal sebagai data demonstrasi. Untuk implementasi nyata, tambahkan tabel biaya/modal per produk.
