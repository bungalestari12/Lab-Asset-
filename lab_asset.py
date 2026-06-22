from flask import Flask, render_template, request, redirect, url_for, session, flash, Response
import sqlite3
import csv
import io

# Konfigurasi aplikasi dan folder HTML ke 'halaman'
app = Flask(__name__, template_folder='halaman')
app.secret_key = 'super_secret_key_lab_asset'

# Function 1: Koneksi Database
def get_db_connection():
    conn = sqlite3.connect('lab_asset.db')
    conn.row_factory = sqlite3.Row
    return conn

# Function 2: Route Login
@app.route('/', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ? AND password = ?', (username, password)).fetchone()
        conn.close()
        
        # Percabangan if-else untuk login
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            return redirect(url_for('dashboard'))
        else:
            flash('Username atau password salah!', 'danger')
            
    return render_template('login.html')

# Function 3: Route Dashboard
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    assets = conn.execute('SELECT * FROM assets').fetchall()
    conn.close()
    
    # Perulangan untuk menghitung total
    total_baik = 0
    total_rusak = 0
    total_aset = 0
    for asset in assets:
        total_baik += asset['kondisi_baik']
        total_rusak += asset['kondisi_rusak']
        total_aset += asset['jumlah_total']
        
    # Perhitungan persentase
    persentase_rusak = (total_rusak / total_aset * 100) if total_aset > 0 else 0
    persentase_baik = (total_baik / total_aset * 100) if total_aset > 0 else 0
    
    return render_template('dashboard.html', 
                           total_aset=total_aset,
                           total_baik=total_baik, 
                           total_rusak=total_rusak,
                           persentase_baik=persentase_baik,
                           persentase_rusak=persentase_rusak)

# Function 4: Route Tampilkan & Cari Data Aset
@app.route('/assets', methods=['GET'])
def assets():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    search_query = request.args.get('search', '')
    conn = get_db_connection()
    
    # Percabangan if-else untuk pencarian
    if search_query:
        query = 'SELECT * FROM assets WHERE nama_barang LIKE ? OR lokasi LIKE ?'
        assets = conn.execute(query, ('%' + search_query + '%', '%' + search_query + '%')).fetchall()
    else:
        assets = conn.execute('SELECT * FROM assets').fetchall()
        
    conn.close()
    return render_template('assets.html', assets=assets, search_query=search_query)

# Function 5: Route Tambah Data Aset (Admin Only)
@app.route('/add', methods=['GET', 'POST'])
def add():
    # Percabangan if-elif-else untuk Hak Akses
    if 'user_id' not in session:
        return redirect(url_for('login'))
    elif session.get('role') != 'Admin':
        flash('Anda tidak memiliki akses ke halaman ini.', 'danger')
        return redirect(url_for('assets'))
        
    if request.method == 'POST':
        nama = request.form['nama_barang']
        kategori = request.form['kategori']
        total = int(request.form['jumlah_total'])
        baik = int(request.form['kondisi_baik'])
        rusak = int(request.form['kondisi_rusak'])
        lokasi = request.form['lokasi']
        
        conn = get_db_connection()
        conn.execute('INSERT INTO assets (nama_barang, kategori, jumlah_total, kondisi_baik, kondisi_rusak, lokasi) VALUES (?, ?, ?, ?, ?, ?)',
                     (nama, kategori, total, baik, rusak, lokasi))
        conn.commit()
        conn.close()
        flash('Data aset berhasil ditambahkan!', 'success')
        return redirect(url_for('assets'))
        
    return render_template('form.html', action="Tambah")

# Function 6: Route Update Data Aset
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    asset = conn.execute('SELECT * FROM assets WHERE id = ?', (id,)).fetchone()
    
    if request.method == 'POST':
        total = int(request.form['jumlah_total'])
        baik = int(request.form['kondisi_baik'])
        rusak = int(request.form['kondisi_rusak'])
        lokasi = request.form['lokasi']
        
        # Admin bisa update semua, Asisten Lab hanya update jumlah & lokasi
        nama = request.form.get('nama_barang', asset['nama_barang'])
        kategori = request.form.get('kategori', asset['kategori'])
        
        conn.execute('UPDATE assets SET nama_barang=?, kategori=?, jumlah_total=?, kondisi_baik=?, kondisi_rusak=?, lokasi=? WHERE id=?',
                     (nama, kategori, total, baik, rusak, lokasi, id))
        conn.commit()
        conn.close()
        flash('Data aset berhasil diperbarui!', 'success')
        return redirect(url_for('assets'))
        
    conn.close()
    return render_template('form.html', action="Edit", asset=asset)

# Function 7: Route Hapus Data Aset (Admin Only)
@app.route('/delete/<int:id>')
def delete(id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    elif session.get('role') != 'Admin':
        flash('Anda tidak memiliki izin untuk menghapus data.', 'danger')
        return redirect(url_for('assets'))
        
    conn = get_db_connection()
    conn.execute('DELETE FROM assets WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash('Data berhasil dihapus.', 'success')
    return redirect(url_for('assets'))

# Function 8: Route Laporan & Export CSV
@app.route('/report')
def report():
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    assets = conn.execute('SELECT * FROM assets').fetchall()
    conn.close()
    
    total_aset = sum([a['jumlah_total'] for a in assets])
    total_baik = sum([a['kondisi_baik'] for a in assets])
    total_rusak = sum([a['kondisi_rusak'] for a in assets])
    persentase_rusak = (total_rusak / total_aset * 100) if total_aset > 0 else 0
    
    export = request.args.get('export')
    if export == 'csv':
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(['ID', 'Nama Barang', 'Kategori', 'Total', 'Baik', 'Rusak', 'Lokasi'])
        for a in assets:
            writer.writerow([a['id'], a['nama_barang'], a['kategori'], a['jumlah_total'], a['kondisi_baik'], a['kondisi_rusak'], a['lokasi']])
        
        return Response(output.getvalue(), mimetype="text/csv", headers={"Content-Disposition": "attachment;filename=laporan_inventaris.csv"})

    return render_template('report.html', total_aset=total_aset, total_baik=total_baik, total_rusak=total_rusak, persentase_rusak=persentase_rusak)

# Function 9: Route Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)