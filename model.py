# ================= SISTEM RUMAH SAKIT LENGKAP =================
# Python + OOP (Encapsulation, Inheritance, Polymorphism)
# GUI: Tkinter | Database: SQLite

import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import date

# ================= DATABASE =================
class Database:
    def __init__(self, db_name="rumahsakit.db"):
        self.conn = sqlite3.connect(db_name)
        self.create_tables()

    def create_tables(self):
        c = self.conn.cursor()
        c.execute("""CREATE TABLE IF NOT EXISTS pasien(
            idPasien TEXT PRIMARY KEY,
            nama TEXT,
            alamat TEXT,
            noTelp TEXT,
            statusPasien TEXT)""")

        c.execute("""CREATE TABLE IF NOT EXISTS pendaftaran(
            idPendaftaran TEXT PRIMARY KEY,
            tanggalDaftar TEXT,
            status TEXT,
            idPasien TEXT)""")

        c.execute("""CREATE TABLE IF NOT EXISTS antrian(
            idAntrian TEXT PRIMARY KEY,
            nomorAntrian INTEGER,
            status TEXT)""")

        c.execute("""CREATE TABLE IF NOT EXISTS rekam_medis(
            idRekamMedis INTEGER PRIMARY KEY AUTOINCREMENT,
            tanggal TEXT,
            riwayat TEXT,
            idPasien TEXT)""")

        c.execute("""CREATE TABLE IF NOT EXISTS tagihan(
            idTagihan INTEGER PRIMARY KEY AUTOINCREMENT,
            totalBiaya REAL,
            statusPembayaran TEXT)""")

        c.execute("""
        CREATE TABLE IF NOT EXISTS pembayaran(
            idPembayaran INTEGER PRIMARY KEY AUTOINCREMENT,
            metode TEXT,
            tanggal TEXT)""")

        self.conn.commit()

# ================= OOP DOMAIN =================
class Pasien:
    def __init__(self, idPasien, nama, alamat, noTelp, statusPasien="Aktif"):
        self._idPasien = idPasien
        self._nama = nama
        self._alamat = alamat
        self._noTelp = noTelp
        self._statusPasien = statusPasien

    def daftar(self, db: Database):
        c = db.conn.cursor()
        c.execute("INSERT INTO pasien VALUES (?,?,?,?,?)",
                  (self._idPasien, self._nama, self._alamat, self._noTelp, self._statusPasien))
        db.conn.commit()

class Pendaftaran:
    def __init__(self, idPendaftaran, pasien: Pasien):
        self.idPendaftaran = idPendaftaran
        self.tanggalDaftar = date.today()
        self.status = "Terdaftar"
        self.pasien = pasien

    def simpan(self, db: Database):
        c = db.conn.cursor()
        c.execute("INSERT INTO pendaftaran VALUES (?,?,?,?)",
                  (self.idPendaftaran, self.tanggalDaftar, self.status, self.pasien._idPasien))
        db.conn.commit()

class Antrian:
    def __init__(self, idAntrian, nomor):
        self.idAntrian = idAntrian
        self.nomor = nomor
        self.status = "Menunggu"

    def nomor_terakhir(db: Database):
        c = db.conn.cursor()
        c.execute("SELECT MAX(nomorAntrian) FROM antrian")
        hasil = c.fetchone()[0]
        return hasil if hasil else 0
    
    def tambah(self, db:Database):
        if self.nomor is None:
            self.nomor = Antrian.nomor_terakhir(db) + 1

        c = db.conn.cursor()
        c.execute("INSERT INTO antrian VALUES (?,?,?)",
                  (self.idAntrian, self.nomor, self.status)
                )
        db.conn.commit()

    @staticmethod
    def semua(db: Database):
        c = db.conn.cursor()
        c.execute("SELECT * FROM antrian")
        return c.fetchall()
    
    def panggil(self, db: Database):
        self.status = "Dipanggil"
        c = db.conn.cursor()
        c.execute(
            "UPDATE antrian SET status=? WHERE idAntrian=?",
            (self.status, self.idAntrian)
        )
        db.conn.commit()


# ========== INHERITANCE & POLYMORPHISM ==========
class Pemeriksaan:
    def __init__(self, idPemeriksaan):
        self.idPemeriksaan = idPemeriksaan

    def inputData(self):
        raise NotImplementedError

class PemeriksaanAwal(Pemeriksaan):
    def __init__(self, idPemeriksaan, tensi, berat, tinggi):
        super().__init__(idPemeriksaan)
        self.tensi = tensi
        self.berat = berat
        self.tinggi = tinggi

    def inputData(self):
        return f"Tensi: {self.tensi}, BB: {self.berat}, TB: {self.tinggi}"

class PemeriksaanMedis(Pemeriksaan):
    def __init__(self, idPemeriksaan, diagnosa, tindakan, catatan):
        super().__init__(idPemeriksaan)
        self.diagnosa = diagnosa
        self.tindakan = tindakan
        self.catatan = catatan

    def inputData(self):
        return f"Diagnosa: {self.diagnosa}, Tindakan: {self.tindakan}, Catatan: {self.catatan}"

class RekamMedis:
    def __init__(self, pasien_id, pemeriksaan: Pemeriksaan):
        self.tanggal = date.today()
        self.riwayat = pemeriksaan.inputData()
        self.pasien_id = pasien_id

    def simpan(self, db: Database):
        c = db.conn.cursor()
        c.execute("INSERT INTO rekam_medis (tanggal, riwayat, idPasien) VALUES (?,?,?)",
                  (self.tanggal, self.riwayat, self.pasien_id))
        db.conn.commit()

class Tagihan:
    def __init__(self, total):
        self.total = total
        self.status = "Belum Lunas"

    def simpan(self, db: Database):
        c = db.conn.cursor()
        c.execute("INSERT INTO tagihan (totalBiaya, statusPembayaran) VALUES (?,?)",
                  (self.total, self.status))
        db.conn.commit()

class Pembayaran:
    def __init__(self, metode):
        self.metode = metode
        self.tanggal = date.today()
    
class PembayaranTunai(Pembayaran):
    def prosesPembayaran(self):
        return "Pembayaran Tunai Berhasil"
    
class PembayaranNonTunai(Pembayaran):
    def prosesPembayaran(self):
        return "Pembayaran Non Tunai Berhasil"

# ================= GUI =================
class App:
    def __init__(self, root):
        self.db = Database()
        self.root = root
        self.root.title("Sistem Rumah Sakit Lengkap")
        self.build_ui()

    def build_ui(self):
        tab = ttk.Notebook(self.root)
        tab.pack(expand=True, fill='both')

        self.tab_pasien = ttk.Frame(tab)
        self.tab_pemeriksaan = ttk.Frame(tab)
        self.tab_tagihan = ttk.Frame(tab)
        self.tab_pembayaran = ttk.Frame(tab)

        tab.add(self.tab_pasien, text='Pasien')
        tab.add(self.tab_pemeriksaan, text='Pemeriksaan')
        tab.add(self.tab_tagihan, text='Tagihan')
        tab.add(self.tab_pembayaran, text='Pembayaran')

        self.ui_pasien()
        self.ui_pemeriksaan()
        self.ui_tagihan()
        self.ui_pembayaran()

    # -------- PASIEN --------
    def ui_pasien(self):
        f = self.tab_pasien
        ttk.Label(f, text='ID Pasien').grid(row=0, column=0)
        ttk.Label(f, text='Nama').grid(row=1, column=0)
        ttk.Label(f, text='Alamat').grid(row=2, column=0)
        ttk.Label(f, text='No Telp').grid(row=3, column=0)

        self.e_id = ttk.Entry(f)
        self.e_nama = ttk.Entry(f)
        self.e_alamat = ttk.Entry(f)
        self.e_telp = ttk.Entry(f)

        self.e_id.grid(row=0, column=1)
        self.e_nama.grid(row=1, column=1)
        self.e_alamat.grid(row=2, column=1)
        self.e_telp.grid(row=3, column=1)

        ttk.Button(f, text='Daftar Pasien', command=self.daftar_pasien).grid(row=4, columnspan=2, pady=10)

    def daftar_pasien(self):
        try:
            p = Pasien(self.e_id.get(), self.e_nama.get(), self.e_alamat.get(), self.e_telp.get())
            p.daftar(self.db)
            messagebox.showinfo('Sukses', 'Pasien terdaftar')
        except Exception as e:
            messagebox.showerror('Error', str(e))

    # -------- PEMERIKSAAN --------
    def ui_pemeriksaan(self):
        f = self.tab_pemeriksaan
        ttk.Label(f, text='ID Pasien').grid(row=0, column=0)
        ttk.Label(f, text='Tensi').grid(row=1, column=0)
        ttk.Label(f, text='Berat').grid(row=2, column=0)
        ttk.Label(f, text='Tinggi').grid(row=3, column=0)
        ttk.Label(f, text='Diagnosa').grid(row=4, column=0)

        self.pid = ttk.Entry(f)
        self.tensi = ttk.Entry(f)
        self.berat = ttk.Entry(f)
        self.tinggi = ttk.Entry(f)
        self.diagnosa = ttk.Entry(f)

        self.pid.grid(row=0, column=1)
        self.tensi.grid(row=1, column=1)
        self.berat.grid(row=2, column=1)
        self.tinggi.grid(row=3, column=1)
        self.diagnosa.grid(row=4, column=1)

        ttk.Button(f, text='Simpan Rekam Medis', command=self.simpan_rekam).grid(row=5, columnspan=2, pady=10)

    def simpan_rekam(self):
        pemeriksaan = PemeriksaanMedis("PM1", self.diagnosa.get(), "Rawat Jalan", "-")
        rekam = RekamMedis(self.pid.get(), pemeriksaan)
        rekam.simpan(self.db)
        messagebox.showinfo('Sukses', 'Rekam medis tersimpan')

    # -------- TAGIHAN --------
    def ui_tagihan(self):
        f = self.tab_tagihan
        ttk.Label(f, text='Total Biaya').grid(row=0, column=0)
        self.biaya = ttk.Entry(f)
        self.biaya.grid(row=0, column=1)
        ttk.Button(f, text='Simpan Tagihan', command=self.simpan_tagihan).grid(row=1, columnspan=2, pady=10)

    def simpan_tagihan(self):
        t = Tagihan(float(self.biaya.get()))
        t.simpan(self.db)
        messagebox.showinfo('Sukses', 'Tagihan disimpan')

    # ------- PEMBAYARAN --------
    def ui_pembayaran(self):
        f = self.tab_pembayaran
        ttk.Label(f, text='Metode Pembayaran').grid(row=0, column=0)

        self.metode = ttk.Combobox(f, values=['Tunai', 'Non Tunai'])
        self.metode.grid(row=0, column=1)

        ttk.Button(f, text='Proses Pembayaran', command=self.prosesPembayaran)\
            .grid(row=1, columnspan=2, pady=10)
        
    def prosesPembayaran(self):
        metode = self.metode.get()

        if metode == "":
            messagebox.showwarning("Peringatan", "Pilih metode pembayaran!")
            return
        
        if metode == "Tunai":
            bayar = PembayaranTunai("Tunai")
        else:
            bayar = PembayaranNonTunai("Non Tunai")

        messagebox.showinfo("Info", f"Pembayaran dengan metode {bayar.metode} berhasil diproses pada {bayar.tanggal}.")


# ================= RUN =================
if __name__ == '__main__':
    root = tk.Tk()
    App(root)
    root.mainloop()
