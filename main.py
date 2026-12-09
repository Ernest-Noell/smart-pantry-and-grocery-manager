# TODO:
# 1. Catatan persediaan barang.
# 2. Daftar dan pengingat expire.
# 3. Notifikasi stok.
# 4. Daftar belanja.

from datetime import datetime as dt
import json
import time

# Warna teks
RED = "\033[31m"
GREEN = "\033[32m"
YELLOW = "\033[33m"
BLUE = "\033[34m"
RESET = "\033[0m"

class Item:
    def __init__(self, nama, stok, exdate):
        self.nama = nama
        self.stok = stok
        self.exdate = exdate

MESSAGE = {
    "NO_ITEM": "Belum ada stok tercatat. Mulai dengan menambahkan barang."
}

BATAS_STOK_MENIPIS = 2   # stok <= 2 dianggap hampir habis
BATAS_HARI_EXPIRE = 3    # sisa hari <= 3 dianggap hampir kedaluwarsa


def muat_data():
    daftar_item = {}
    try:
        with open('stock.json', 'r') as file:
            data = json.load(file)
        for nama in data:
            stok = data[nama]["stok"]
            tgl = dt.strptime(data[nama]["exdate"], "%Y-%m-%d").date()
            daftar_item[nama] = Item(nama, stok, tgl)
    except (FileNotFoundError, json.JSONDecodeError):
        pass  # file kosong/belum ada = belum ada barang
    return daftar_item


def simpan_data(daftar_item):
    data = {}
    for nama in daftar_item:
        item = daftar_item[nama]
        data[nama] = {
            "stok": item.stok,
            "exdate": item.exdate.strftime("%Y-%m-%d")
        }
    with open('stock.json', 'w') as file:
        json.dump(data, file, indent=4)


# ---------- READ ----------
def tampilkan_barang(daftar_item):
    if len(daftar_item) == 0:
        print(MESSAGE["NO_ITEM"])
        return
    print("--- Daftar Barang ---")
    nomor = 1
    for nama in daftar_item:
        item = daftar_item[nama]
        print(f"{nomor}. {item.nama} | stok: {item.stok} | exp: {item.exdate}")
        nomor += 1


# ---------- NOTIFIKASI stok & kedaluwarsa ----------
def cek_notifikasi(daftar_item):
    if len(daftar_item) == 0:
        return

    hari_ini = dt.today().date()
    ada_notif = False
    print("--- Notifikasi ---")

    for nama in daftar_item:
        item = daftar_item[nama]
        sisa_hari = (item.exdate - hari_ini).days

        if sisa_hari < 0:
            print(f"{RED}[KEDALUWARSA] {nama} sudah kedaluwarsa sejak {item.exdate}!{RESET}")
            ada_notif = True
        elif sisa_hari <= BATAS_HARI_EXPIRE:
            print(f"{YELLOW}[SEGERA EXPIRED] {nama} kedaluwarsa {sisa_hari} hari lagi ({item.exdate}).{RESET}")
            ada_notif = True

        if item.stok == 0:
            print(f"{RED}[HABIS] Stok {nama} habis!{RESET}")
            ada_notif = True
        elif item.stok <= BATAS_STOK_MENIPIS:
            print(f"{YELLOW}[STOK MENIPIS] Stok {nama} tinggal {item.stok}.{RESET}")
            ada_notif = True

    if not ada_notif:
        print("Semua aman, tidak ada notifikasi.")
    print("------------------")


# ---------- CREATE ----------
def menu_tambah_barang():
    daftar_item = muat_data()
    tampilkan_barang(daftar_item)   # fitur lihat daftar

    print("--- Tambah Barang ---")
    nama = input("Nama barang: ").strip().lower()
    if nama == "":
        print("Nama barang tidak boleh kosong!")
        return

    try:
        jumlah = int(input("Jumlah: "))
    except ValueError:
        print("Jumlah harus berupa angka!")
        return
    if jumlah <= 0:
        print("Jumlah harus lebih dari 0!")
        return

    if nama in daftar_item:
        daftar_item[nama].stok += jumlah
        print(f"Stok {nama} ditambah. Sekarang: {daftar_item[nama].stok}")
    else:
        tanggal = input("Tanggal kedaluwarsa (YYYY-MM-DD): ")
        try:
            exdate = dt.strptime(tanggal, "%Y-%m-%d").date()
        except ValueError:
            print("Format tanggal salah! Contoh: 2026-12-31")
            return
        daftar_item[nama] = Item(nama, jumlah, exdate)
        print(f"{nama} berhasil ditambahkan.")

    simpan_data(daftar_item)
    time.sleep(3)
    cek_notifikasi(daftar_item)



# ---------- UPDATE (kurangi stok) + DELETE ----------
def menu_kurangi_barang():
    daftar_item = muat_data()
    tampilkan_barang(daftar_item)   # fitur lihat daftar
    if len(daftar_item) == 0:
        return

    print("--- Kurangi Barang ---")
    nama = input("Nama barang: ").strip().lower()
    if nama not in daftar_item:
        print("Barang tidak ditemukan!")
        return

    try:
        jumlah = int(input("Jumlah yang dipakai: "))
    except ValueError:
        print("Jumlah harus berupa angka!")
        return
    if jumlah <= 0:
        print("Jumlah harus lebih dari 0!")
        return
    if jumlah > daftar_item[nama].stok:
        print(f"Stok tidak cukup! Stok {nama} hanya {daftar_item[nama].stok}.")
        return

    daftar_item[nama].stok -= jumlah
    print(f"Stok {nama} sekarang: {daftar_item[nama].stok}")

    # fitur hapus: ditawarkan kalau stok sudah habis
    if daftar_item[nama].stok == 0:
        hapus = input(f"Stok {nama} habis. Hapus dari daftar? (y/n): ").strip().lower()
        if hapus == "y":
            del daftar_item[nama]
            print(f"{nama} dihapus dari daftar.")

    simpan_data(daftar_item)
    time.sleep(3)
    cek_notifikasi(daftar_item)


def menu_daftar_belanja():
    pass # Kasih fungsi buat bikin daftar belanja
def menu_rekomendasi_masakan():
    pass # Kasih fungsi buat bikin rekomendasi menu masakan


def main():
    print("==============+ Smart Pantry & Grocery Manager +==============")
    with open('stock.json', 'r+') as stock:
        try:
            daftar_item = json.load(stock) # Loading daftar stok ke program.

            # Instansiasi setiap barang menjadi objek class Item:
            for item_name in daftar_item.keys():
                stok = daftar_item[item_name]["stok"]
                exdate = dt.strptime(daftar_item[item_name]["exdate"], "%Y-%m-%d").date()
                daftar_item[item_name] = Item(item_name, stok, exdate)
            tampilkan_barang(daftar_item)
            cek_notifikasi(daftar_item)
        except json.JSONDecodeError:
            print(MESSAGE["NO_ITEM"])
        while True:
            time.sleep(3)
            print("Pilih Menu: ")
            print("1. Tambahkan barang.")
            print("2. Kurangi barang.")
            print("3. Buat daftar belanja.")
            print("4. Beri rekomendasi menu masakan.")
            print("5. Keluar")
            menu = input("Masukkan pilihan: ")
            match menu:
                case '1': menu_tambah_barang()
                case '2': menu_kurangi_barang()
                case '3': menu_daftar_belanja()
                case '4': menu_rekomendasi_masakan()
                case '5':
                    print("Aplikasi ditutup. Terima kasih telah menggunakan!")
                    break
                case _: 
                    print("=====================")
                    print("Pilihan menu invalid!")
                    print("=====================")


if __name__ == "__main__":
    main()
