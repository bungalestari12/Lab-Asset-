import sqlite3

def init_db():
    conn = sqlite3.connect('lab_asset.db')
    c = conn.cursor()

    # Tabel Users
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL
        )
    ''')

    # Tabel Assets
    c.execute('''
        CREATE TABLE IF NOT EXISTS assets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nama_barang TEXT NOT NULL,
            kategori TEXT NOT NULL,
            jumlah_total INTEGER NOT NULL,
            kondisi_baik INTEGER NOT NULL,
            kondisi_rusak INTEGER NOT NULL,
            lokasi TEXT NOT NULL
        )
    ''')

    # Insert Dummy Data
    c.execute("SELECT COUNT(*) FROM users")
    if c.fetchone()[0] == 0:
        c.execute("INSERT INTO users (username, password, role) VALUES ('admin', 'admin123', 'Admin')")
        c.execute("INSERT INTO users (username, password, role) VALUES ('asisten', 'asisten123', 'Asisten Lab')")
        
        # Dummy Asset
        c.execute("INSERT INTO assets (nama_barang, kategori, jumlah_total, kondisi_baik, kondisi_rusak, lokasi) VALUES ('Mouse Logitech', 'Periferal', 50, 45, 5, 'Rak A1')")

    conn.commit()
    conn.close()
    print("Database lab_asset.db berhasil dibuat dan diinisialisasi!")

if __name__ == '__main__':
    init_db()