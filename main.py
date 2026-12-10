# Smart Pantry & Grocery Manager 
# JOV 4

import json
import os
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import datetime as dt

# ---------- Pengaturan ----------
FILE_STOK = "data/stock.json"
FILE_BELANJA = "data/daftar_belanja.json"

BATAS_STOK_MENIPIS = 2   # stok <= 2 dianggap hampir habis
BATAS_HARI_EXPIRE = 3    # sisa hari <= 3 dianggap hampir kedaluwarsa

# Warna tampilan
HIJAU = "#2e7d32"
HIJAU_MUDA = "#d4ebc9"
BG = "#f6f6f1"
PUTIH = "white"
GARIS = "#dddddd"
MERAH_MUDA = "#fde2e2"
KUNING_MUDA = "#fdf0cf"
HIJAU_STATUS = "#e3f4dc"

# Resep sederhana: nama, emoji, daftar bahan
RESEP = [
    {"nama": "Nasi Goreng", "emoji": "🍛", "bahan": ["nasi", "telur", "ayam"]},
    {"nama": "Omelet", "emoji": "🍳", "bahan": ["telur", "susu"]},
    {"nama": "Ayam Goreng", "emoji": "🍗", "bahan": ["ayam", "tepung"]},
    {"nama": "Bubur Ayam", "emoji": "🥣", "bahan": ["nasi", "ayam"]},
]


class Item:
    def __init__(self, nama, stok, exdate):
        self.nama = nama
        self.stok = stok
        self.exdate = exdate


# ---------- Fungsi data ----------
def muat_data():
    daftar_item = {}
    try:
        with open(FILE_STOK, "r") as file:
            data = json.load(file)
        for nama in data:
            stok = data[nama]["stok"]
            tgl = dt.strptime(data[nama]["exdate"], "%Y-%m-%d").date()
            daftar_item[nama] = Item(nama, stok, tgl)
    except (FileNotFoundError, json.JSONDecodeError):
        pass  # file kosong/belum ada = belum ada barang
    return daftar_item


def simpan_data(daftar_item):
    os.makedirs("data", exist_ok=True)
    data = {}
    for nama in daftar_item:
        item = daftar_item[nama]
        data[nama] = {
            "stok": item.stok,
            "exdate": item.exdate.strftime("%Y-%m-%d")
        }
    with open(FILE_STOK, "w") as file:
        json.dump(data, file, indent=4)


def muat_belanja():
    try:
        with open(FILE_BELANJA, "r") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def simpan_belanja(daftar_belanja):
    os.makedirs("data", exist_ok=True)
    with open(FILE_BELANJA, "w") as file:
        json.dump(daftar_belanja, file, indent=4)


def sisa_hari(item):
    return (item.exdate - dt.today().date()).days


def cek_status(item):
    """Mengembalikan teks status satu barang."""
    sisa = sisa_hari(item)
    if sisa < 0:
        return "Kedaluwarsa"
    if item.stok == 0:
        return "Habis"
    if sisa <= BATAS_HARI_EXPIRE:
        return "Segera Expired"
    if item.stok <= BATAS_STOK_MENIPIS:
        return "Stok Menipis"
    return "Aman"


def buat_notifikasi(daftar_item):
    """Mengembalikan list (teks, level). level: merah / kuning"""
    hasil = []
    for nama in daftar_item:
        item = daftar_item[nama]
        sisa = sisa_hari(item)

        if sisa < 0:
            hasil.append((f"{nama} sudah kedaluwarsa sejak {item.exdate}!", "merah"))
        elif sisa <= BATAS_HARI_EXPIRE:
            hasil.append((f"{nama} kedaluwarsa {sisa} hari lagi ({item.exdate}).", "kuning"))

        if item.stok == 0:
            hasil.append((f"Stok {nama} habis!", "merah"))
        elif item.stok <= BATAS_STOK_MENIPIS:
            hasil.append((f"Stok {nama} tinggal {item.stok}.", "kuning"))
    return hasil


# ---------- Aplikasi ----------
class AplikasiPantry(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Smart Pantry & Grocery Manager")
        self.geometry("1000x620")
        self.configure(bg=BG)

        self.indeks_resep = 0
        self.tombol_menu = {}
        self.menu = {
            "Dashboard": self.halaman_dashboard,
            "Inventory": self.halaman_inventory,
            "Daftar Belanja": self.halaman_belanja,
            "Rekomendasi Masakan": self.halaman_resep,
        }

        self.buat_sidebar()
        self.isi = tk.Frame(self, bg=BG)
        self.isi.pack(side="right", fill="both", expand=True)
        self.buka_halaman("Dashboard")

    # ----- kerangka -----
    def buat_sidebar(self):
        sidebar = tk.Frame(self, bg=PUTIH, width=210)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="🧺 Smart Pantry\n& Grocery Manager", bg=PUTIH,
                 font=("Arial", 12, "bold"), justify="left").pack(padx=15, pady=25, anchor="w")

        for nama in self.menu:
            tombol = tk.Button(sidebar, text=nama, anchor="w", bg=PUTIH, relief="flat",
                               font=("Arial", 11), padx=15, pady=8, cursor="hand2",
                               command=lambda n=nama: self.buka_halaman(n))
            tombol.pack(fill="x", padx=10, pady=2)
            self.tombol_menu[nama] = tombol

    def buka_halaman(self, nama):
        for widget in self.isi.winfo_children():
            widget.destroy()
        for n in self.tombol_menu:
            warna = HIJAU_MUDA if n == nama else PUTIH
            self.tombol_menu[n].config(bg=warna)
        self.halaman_aktif = nama
        self.menu[nama]()

    def judul(self, judul, subjudul):
        frame = tk.Frame(self.isi, bg=BG)
        frame.pack(fill="x", padx=25, pady=(20, 10))
        tk.Label(frame, text=judul, font=("Arial", 20, "bold"), bg=BG).pack(anchor="w")
        tk.Label(frame, text=subjudul, font=("Arial", 10), fg="gray", bg=BG).pack(anchor="w")
        return frame

    def tombol_hijau(self, parent, teks, perintah):
        return tk.Button(parent, text=teks, command=perintah, bg=HIJAU, fg="white",
                         relief="flat", font=("Arial", 10, "bold"), padx=12, pady=5,
                         cursor="hand2")

    # ----- halaman Dashboard -----
    def halaman_dashboard(self):
        self.judul("Dashboard", "Ringkasan pantry kamu")
        daftar_item = muat_data()

        menipis = 0
        segera = 0
        for item in daftar_item.values():
            if item.stok <= BATAS_STOK_MENIPIS:
                menipis += 1
            if 0 <= sisa_hari(item) <= BATAS_HARI_EXPIRE:
                segera += 1

        kartu = tk.Frame(self.isi, bg=BG)
        kartu.pack(fill="x", padx=20)
        self.buat_kartu(kartu, "📦", "Total Barang", len(daftar_item), HIJAU)
        self.buat_kartu(kartu, "⚠️", "Stok Menipis", menipis, "#e69500")
        self.buat_kartu(kartu, "📅", "Segera Expired", segera, "#d32f2f")

        kotak = tk.Frame(self.isi, bg=PUTIH, highlightbackground=GARIS, highlightthickness=1)
        kotak.pack(fill="both", expand=True, padx=25, pady=20)
        tk.Label(kotak, text="🔔 Notifikasi", font=("Arial", 14, "bold"),
                 bg=PUTIH).pack(anchor="w", padx=15, pady=10)

        if len(daftar_item) == 0:
            tk.Label(kotak, text="Belum ada stok tercatat. Mulai dengan menambahkan barang.",
                     bg=PUTIH, fg="gray").pack(anchor="w", padx=15)
            return

        notifikasi = buat_notifikasi(daftar_item)
        if len(notifikasi) == 0:
            tk.Label(kotak, text="Semua aman, tidak ada notifikasi.",
                     bg=PUTIH, fg="gray").pack(anchor="w", padx=15)
        for teks, level in notifikasi:
            warna = MERAH_MUDA if level == "merah" else KUNING_MUDA
            tk.Label(kotak, text=teks, bg=warna, anchor="w", font=("Arial", 10),
                     padx=10, pady=6).pack(fill="x", padx=15, pady=3)

    def buat_kartu(self, parent, ikon, judul, angka, warna):
        kartu = tk.Frame(parent, bg=PUTIH, highlightbackground=GARIS, highlightthickness=1)
        kartu.pack(side="left", expand=True, fill="x", padx=5)
        tk.Label(kartu, text=ikon, font=("Arial", 22), bg=PUTIH).pack(side="left", padx=12, pady=12)
        teks = tk.Frame(kartu, bg=PUTIH)
        teks.pack(side="left")
        tk.Label(teks, text=judul, font=("Arial", 10), bg=PUTIH).pack(anchor="w")
        tk.Label(teks, text=str(angka), font=("Arial", 20, "bold"), fg=warna,
                 bg=PUTIH).pack(anchor="w")

    # ----- halaman Inventory -----
    def halaman_inventory(self):
        bagian_atas = self.judul("Inventory", "Kelola stok makanan dan tanggal kedaluwarsa")
        self.tombol_hijau(bagian_atas, "+ Tambah Barang", self.popup_tambah).place(relx=1.0, rely=0.3, anchor="ne")

        # Kolom cari + filter
        bar = tk.Frame(self.isi, bg=BG)
        bar.pack(fill="x", padx=25, pady=5)
        self.var_cari = tk.StringVar()
        self.var_cari.trace_add("write", lambda *args: self.isi_tabel())
        tk.Entry(bar, textvariable=self.var_cari, font=("Arial", 11), relief="solid",
                 bd=1).pack(side="left", fill="x", expand=True, ipady=4)
        self.var_filter = tk.StringVar(value="Semua")
        filter_box = ttk.Combobox(bar, textvariable=self.var_filter, state="readonly", width=16,
                                  values=["Semua", "Aman", "Stok Menipis", "Segera Expired",
                                          "Kedaluwarsa", "Habis"])
        filter_box.pack(side="left", padx=(10, 0))
        filter_box.bind("<<ComboboxSelected>>", lambda e: self.isi_tabel())

        # Tabel
        kolom = ("barang", "stok", "exp", "status")
        self.tabel = ttk.Treeview(self.isi, columns=kolom, show="headings", height=12)
        for k, judul, lebar in [("barang", "Barang", 200), ("stok", "Stok", 80),
                                ("exp", "Kedaluwarsa", 140), ("status", "Status", 140)]:
            self.tabel.heading(k, text=judul)
            self.tabel.column(k, width=lebar, anchor="w")
        self.tabel.pack(fill="both", expand=True, padx=25, pady=10)
        self.tabel.tag_configure("merah", background=MERAH_MUDA)
        self.tabel.tag_configure("kuning", background=KUNING_MUDA)
        self.tabel.tag_configure("hijau", background=HIJAU_STATUS)

        # Tombol bawah
        bawah = tk.Frame(self.isi, bg=BG)
        bawah.pack(fill="x", padx=25, pady=(0, 15))
        self.tombol_hijau(bawah, "Kurangi Stok", self.kurangi_barang).pack(side="left")
        tk.Button(bawah, text="Hapus Barang", command=self.hapus_barang, relief="flat",
                  bg=MERAH_MUDA, padx=12, pady=5, cursor="hand2").pack(side="left", padx=10)

        self.isi_tabel()

    def isi_tabel(self):
        for baris in self.tabel.get_children():
            self.tabel.delete(baris)

        daftar_item = muat_data()
        kata = self.var_cari.get().strip().lower()
        filter_status = self.var_filter.get()

        for nama in daftar_item:
            item = daftar_item[nama]
            status = cek_status(item)
            if kata != "" and kata not in nama:
                continue
            if filter_status != "Semua" and status != filter_status:
                continue

            if status in ("Kedaluwarsa", "Habis"):
                tag = "merah"
            elif status == "Aman":
                tag = "hijau"
            else:
                tag = "kuning"
            self.tabel.insert("", "end", iid=nama, tags=(tag,),
                              values=(nama, item.stok, item.exdate, status))

    def barang_terpilih(self):
        pilihan = self.tabel.selection()
        if len(pilihan) == 0:
            messagebox.showwarning("Peringatan", "Pilih barang di tabel dulu!")
            return None
        return pilihan[0]   # iid = nama barang

    def kurangi_barang(self):
        nama = self.barang_terpilih()
        if nama is None:
            return
        daftar_item = muat_data()
        stok_sekarang = daftar_item[nama].stok
        if stok_sekarang == 0:
            messagebox.showinfo("Info", f"Stok {nama} sudah 0.")
            return

        jumlah = simpledialog.askinteger("Kurangi Barang", f"Jumlah {nama} yang dipakai:",
                                         minvalue=1, maxvalue=stok_sekarang)
        if jumlah is None:
            return

        daftar_item[nama].stok -= jumlah
        if daftar_item[nama].stok == 0:
            if messagebox.askyesno("Stok habis", f"Stok {nama} habis. Hapus dari daftar?"):
                del daftar_item[nama]
        simpan_data(daftar_item)
        self.isi_tabel()

    def hapus_barang(self):
        nama = self.barang_terpilih()
        if nama is None:
            return
        if messagebox.askyesno("Hapus", f"Yakin hapus {nama}?"):
            daftar_item = muat_data()
            del daftar_item[nama]
            simpan_data(daftar_item)
            self.isi_tabel()

    def popup_tambah(self):
        jendela = tk.Toplevel(self)
        jendela.title("Tambah Barang Baru")
        jendela.geometry("320x300")
        jendela.configure(bg=PUTIH)
        jendela.grab_set()

        tk.Label(jendela, text="Tambah Barang Baru", font=("Arial", 14, "bold"),
                 bg=PUTIH).pack(anchor="w", padx=20, pady=15)

        tk.Label(jendela, text="Nama Barang", bg=PUTIH).pack(anchor="w", padx=20)
        entry_nama = tk.Entry(jendela, relief="solid", bd=1)
        entry_nama.pack(fill="x", padx=20, pady=(0, 8), ipady=3)

        tk.Label(jendela, text="Stok (Jumlah)", bg=PUTIH).pack(anchor="w", padx=20)
        entry_stok = tk.Entry(jendela, relief="solid", bd=1)
        entry_stok.pack(fill="x", padx=20, pady=(0, 8), ipady=3)

        tk.Label(jendela, text="Tanggal Kedaluwarsa (YYYY-MM-DD)", bg=PUTIH).pack(anchor="w", padx=20)
        entry_tgl = tk.Entry(jendela, relief="solid", bd=1)
        entry_tgl.pack(fill="x", padx=20, pady=(0, 8), ipady=3)

        def simpan():
            nama = entry_nama.get().strip().lower()
            if nama == "":
                messagebox.showerror("Error", "Nama barang tidak boleh kosong!", parent=jendela)
                return
            try:
                jumlah = int(entry_stok.get())
            except ValueError:
                messagebox.showerror("Error", "Jumlah harus berupa angka!", parent=jendela)
                return
            if jumlah <= 0:
                messagebox.showerror("Error", "Jumlah harus lebih dari 0!", parent=jendela)
                return

            daftar_item = muat_data()
            if nama in daftar_item:
                # barang sudah ada: cukup tambah stok
                daftar_item[nama].stok += jumlah
            else:
                try:
                    exdate = dt.strptime(entry_tgl.get(), "%Y-%m-%d").date()
                except ValueError:
                    messagebox.showerror("Error", "Format tanggal salah! Contoh: 2026-12-31",
                                         parent=jendela)
                    return
                daftar_item[nama] = Item(nama, jumlah, exdate)

            simpan_data(daftar_item)
            jendela.destroy()
            self.buka_halaman(self.halaman_aktif)

        tombol = tk.Frame(jendela, bg=PUTIH)
        tombol.pack(side="bottom", pady=15)
        tk.Button(tombol, text="Batal", command=jendela.destroy, padx=12).pack(side="left", padx=5)
        self.tombol_hijau(tombol, "Tambah", simpan).pack(side="left", padx=5)

    # ----- halaman Daftar Belanja -----
    def halaman_belanja(self):
        self.judul("Daftar Belanja", "Barang yang perlu dibeli")
        self.daftar_belanja = muat_belanja()

        kolom = ("barang", "jumlah", "alasan")
        self.tabel_belanja = ttk.Treeview(self.isi, columns=kolom, show="headings", height=12)
        for k, judul, lebar in [("barang", "Barang", 200), ("jumlah", "Jumlah", 80),
                                ("alasan", "Alasan", 220)]:
            self.tabel_belanja.heading(k, text=judul)
            self.tabel_belanja.column(k, width=lebar, anchor="w")
        self.tabel_belanja.pack(fill="both", expand=True, padx=25, pady=10)

        tombol = tk.Frame(self.isi, bg=BG)
        tombol.pack(fill="x", padx=25, pady=(0, 15))
        self.tombol_hijau(tombol, "Buat Otomatis dari Stok", self.belanja_otomatis).pack(side="left")
        self.tombol_hijau(tombol, "+ Tambah Manual", self.belanja_manual).pack(side="left", padx=8)
        tk.Button(tombol, text="Sudah Dibeli", command=self.belanja_hapus, relief="flat",
                  bg=HIJAU_MUDA, padx=12, pady=5).pack(side="left")
        tk.Button(tombol, text="Kosongkan", command=self.belanja_kosongkan, relief="flat",
                  bg=MERAH_MUDA, padx=12, pady=5).pack(side="right")

        self.isi_tabel_belanja()

    def isi_tabel_belanja(self):
        for baris in self.tabel_belanja.get_children():
            self.tabel_belanja.delete(baris)
        nomor = 0
        for barang in self.daftar_belanja:
            self.tabel_belanja.insert("", "end", iid=str(nomor),
                                      values=(barang["nama"], barang["jumlah"], barang["alasan"]))
            nomor += 1

    def belanja_otomatis(self):
        daftar_item = muat_data()
        nama_di_belanja = [barang["nama"] for barang in self.daftar_belanja]
        jumlah_ditambah = 0

        for nama in daftar_item:
            item = daftar_item[nama]
            if nama in nama_di_belanja:
                continue  # sudah ada di daftar belanja

            if item.stok == 0:
                alasan = "stok habis"
            elif sisa_hari(item) < 0:
                alasan = "kedaluwarsa"
            elif item.stok <= BATAS_STOK_MENIPIS:
                alasan = f"stok menipis, sisa {item.stok}"
            else:
                continue  # stok aman

            self.daftar_belanja.append({"nama": nama, "jumlah": 1, "alasan": alasan})
            jumlah_ditambah += 1

        if jumlah_ditambah == 0:
            messagebox.showinfo("Info", "Semua stok masih aman, tidak ada yang perlu dibeli.")
        simpan_belanja(self.daftar_belanja)
        self.isi_tabel_belanja()

    def belanja_manual(self):
        nama = simpledialog.askstring("Tambah Manual", "Nama barang:")
        if nama is None:
            return
        nama = nama.strip().lower()
        if nama == "":
            messagebox.showerror("Error", "Nama barang tidak boleh kosong!")
            return
        jumlah = simpledialog.askinteger("Tambah Manual", "Jumlah:", minvalue=1)
        if jumlah is None:
            return

        ketemu = False
        for barang in self.daftar_belanja:
            if barang["nama"] == nama:
                barang["jumlah"] += jumlah
                ketemu = True
        if not ketemu:
            self.daftar_belanja.append({"nama": nama, "jumlah": jumlah, "alasan": "tambahan manual"})

        simpan_belanja(self.daftar_belanja)
        self.isi_tabel_belanja()

    def belanja_hapus(self):
        pilihan = self.tabel_belanja.selection()
        if len(pilihan) == 0:
            messagebox.showwarning("Peringatan", "Pilih barang yang sudah dibeli dulu!")
            return
        nomor = int(pilihan[0])
        self.daftar_belanja.pop(nomor)
        simpan_belanja(self.daftar_belanja)
        self.isi_tabel_belanja()

    def belanja_kosongkan(self):
        if messagebox.askyesno("Kosongkan", "Yakin mau mengosongkan daftar belanja?"):
            self.daftar_belanja.clear()
            simpan_belanja(self.daftar_belanja)
            self.isi_tabel_belanja()

    # ----- halaman Rekomendasi Masakan -----
    def halaman_resep(self):
        self.judul("Rekomendasi Masakan", "Ide masakan berdasarkan bahan yang ada")
        daftar_item = muat_data()

        # nama bahan yang tersedia (stok > 0 dan belum kedaluwarsa)
        tersedia = []
        for nama in daftar_item:
            item = daftar_item[nama]
            if item.stok > 0 and sisa_hari(item) >= 0:
                tersedia.append(nama)

        # Urutkan resep: yang bahannya paling lengkap di atas
        def jumlah_cocok(resep):
            cocok = 0
            for bahan in resep["bahan"]:
                if bahan in tersedia:
                    cocok += 1
            return cocok
        urutan = sorted(RESEP, key=jumlah_cocok, reverse=True)

        # Kartu resep + tombol panah
        area = tk.Frame(self.isi, bg=PUTIH, highlightbackground=GARIS, highlightthickness=1)
        area.pack(fill="x", padx=25, pady=10)

        def tampil():
            for w in area.winfo_children():
                w.destroy()
            resep = urutan[self.indeks_resep]
            tk.Button(area, text="◀", command=lambda: geser(-1), relief="flat",
                      bg=PUTIH).pack(side="left", padx=10)
            tk.Button(area, text="▶", command=lambda: geser(1), relief="flat",
                      bg=PUTIH).pack(side="right", padx=10)
            tk.Label(area, text=resep["emoji"], font=("Arial", 50), bg=PUTIH).pack(side="left", padx=20, pady=15)

            info = tk.Frame(area, bg=PUTIH)
            info.pack(side="left", pady=15)
            tk.Label(info, text=resep["nama"], font=("Arial", 16, "bold"), bg=PUTIH).pack(anchor="w")
            for bahan in resep["bahan"]:
                if bahan in tersedia:
                    tk.Label(info, text=f"✔ {bahan}", fg=HIJAU, bg=PUTIH).pack(anchor="w")
                else:
                    tk.Label(info, text=f"✘ {bahan} (belum ada)", fg="#d32f2f", bg=PUTIH).pack(anchor="w")

        def geser(arah):
            self.indeks_resep = (self.indeks_resep + arah) % len(urutan)
            tampil()

        self.indeks_resep = 0
        tampil()

        # Bahan yang sebaiknya dimasak lebih dulu (dari kode rekomendasi kamu)
        bisa_dimasak = []
        kedaluwarsa = []
        for item in daftar_item.values():
            if item.stok == 0:
                continue
            sisa = sisa_hari(item)
            if sisa < 0:
                kedaluwarsa.append(item)
            else:
                bisa_dimasak.append((sisa, item))
        bisa_dimasak.sort(key=lambda x: x[0])

        kotak = tk.Frame(self.isi, bg=BG)
        kotak.pack(fill="x", padx=25, pady=10)
        tk.Label(kotak, text="Bahan yang sebaiknya dimasak lebih dulu:",
                 font=("Arial", 12, "bold"), bg=BG).pack(anchor="w")

        if len(bisa_dimasak) == 0:
            tk.Label(kotak, text="Tidak ada bahan yang bisa dimasak. Cek Daftar Belanja.",
                     bg=BG).pack(anchor="w")
        for sisa, item in bisa_dimasak[:3]:
            if sisa == 0:
                ket = "kedaluwarsa HARI INI"
            else:
                ket = f"kedaluwarsa {sisa} hari lagi"
            tk.Label(kotak, text=f"• {item.nama} (stok {item.stok}) - {ket}", bg=BG).pack(anchor="w")

        if len(kedaluwarsa) > 0:
            nama_kedaluwarsa = [item.nama for item in kedaluwarsa]
            tk.Label(kotak, text=f"Jangan dimasak, sudah kedaluwarsa: {', '.join(nama_kedaluwarsa)}",
                     fg="#d32f2f", bg=BG).pack(anchor="w", pady=(6, 0))


def main():
    app = AplikasiPantry()
    app.mainloop()


if __name__ == "__main__":
    main()
