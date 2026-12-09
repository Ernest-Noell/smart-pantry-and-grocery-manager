# TODO:
# 4. Daftar belanja.

# Libraries
from datetime import datetime as dt
import json
import time

# Custom modules
from modules.crud import *
from modules.recommendation import *
from modules.shopping_list import *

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

<<<<<<< HEAD
=======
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
    FILE_BELANJA = "daftar_belanja.json"

    # Muat daftar belanja dari file (kalau belum ada, mulai dari list kosong)
    try:
        with open(FILE_BELANJA, "r") as file:
            daftar_belanja = json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        daftar_belanja = []

    while True:
        # Tampilkan isi daftar belanja
        print(f"\n{BLUE}--- Daftar Belanja ---{RESET}")
        if len(daftar_belanja) == 0:
            print("Daftar belanja masih kosong.")
        else:
            nomor = 1
            for barang in daftar_belanja:
                print(f"{nomor}. {barang['nama']} x{barang['jumlah']} ({barang['alasan']})")
                nomor += 1

        print("\nMenu Daftar Belanja:")
        print("1. Buat otomatis dari stok (habis/menipis/kedaluwarsa)")
        print("2. Tambah barang manual")
        print("3. Hapus barang (sudah dibeli)")
        print("4. Kosongkan daftar belanja")
        print("5. Kembali ke menu utama")
        pilihan = input("Masukkan pilihan: ").strip()

        # Nama-nama barang yang sudah ada di daftar belanja
        nama_di_belanja = [barang["nama"] for barang in daftar_belanja]

        match pilihan:
            case '1':
                # Ambil barang yang habis, kedaluwarsa, atau stoknya menipis
                daftar_item = muat_data()
                hari_ini = dt.today().date()
                jumlah_ditambah = 0

                for nama in daftar_item:
                    item = daftar_item[nama]
                    if nama in nama_di_belanja:
                        continue  # sudah ada di daftar belanja

                    sisa_hari = (item.exdate - hari_ini).days
                    if item.stok == 0:
                        alasan = "stok habis"
                    elif sisa_hari < 0:
                        alasan = "kedaluwarsa"
                    elif item.stok <= BATAS_STOK_MENIPIS:
                        alasan = f"stok menipis, sisa {item.stok}"
                    else:
                        continue  # stok aman

                    daftar_belanja.append({"nama": nama, "jumlah": 1, "alasan": alasan})
                    print(f"{YELLOW}{nama} ditambahkan ({alasan}).{RESET}")
                    jumlah_ditambah += 1

                if jumlah_ditambah == 0:
                    print(f"{GREEN}Semua stok masih aman, tidak ada yang perlu dibeli.{RESET}")

            case '2':
                nama = input("Nama barang: ").strip().lower()
                if nama == "":
                    print(f"{RED}Nama barang tidak boleh kosong!{RESET}")
                    continue
                try:
                    jumlah = int(input("Jumlah: "))
                except ValueError:
                    print(f"{RED}Jumlah harus berupa angka!{RESET}")
                    continue
                if jumlah <= 0:
                    print(f"{RED}Jumlah harus lebih dari 0!{RESET}")
                    continue

                if nama in nama_di_belanja:
                    for barang in daftar_belanja:
                        if barang["nama"] == nama:
                            barang["jumlah"] += jumlah
                    print(f"{GREEN}Jumlah {nama} di daftar belanja ditambah.{RESET}")
                else:
                    daftar_belanja.append({"nama": nama, "jumlah": jumlah, "alasan": "tambahan manual"})
                    print(f"{GREEN}{nama} ditambahkan ke daftar belanja.{RESET}")

            case '3':
                if len(daftar_belanja) == 0:
                    print("Tidak ada yang bisa dihapus.")
                    continue
                try:
                    nomor = int(input("Nomor barang yang sudah dibeli: "))
                except ValueError:
                    print(f"{RED}Nomor harus berupa angka!{RESET}")
                    continue
                if nomor < 1 or nomor > len(daftar_belanja):
                    print(f"{RED}Nomor tidak valid!{RESET}")
                    continue
                barang = daftar_belanja.pop(nomor - 1)
                print(f"{GREEN}{barang['nama']} dihapus dari daftar belanja.{RESET}")

            case '4':
                yakin = input("Yakin mau mengosongkan daftar belanja? (y/n): ").strip().lower()
                if yakin == "y":
                    daftar_belanja.clear()
                    print(f"{GREEN}Daftar belanja dikosongkan.{RESET}")
                else:
                    print("Dibatalkan.")

            case '5':
                break

            case _:
                print(f"{RED}Pilihan menu invalid!{RESET}")
                continue

        # Simpan setiap kali ada perubahan
        with open(FILE_BELANJA, "w") as file:
            json.dump(daftar_belanja, file, indent=4)

        
 JUMLAH_SARAN = 3 
def menu_rekomendasi_masakan():
    daftar_item = muat_data()
    if len(daftar_item) == 0:
        print(MESSAGE["NO_ITEM"])
        return

    hari_ini = dt.today().date()
    bisa_dimasak = []   # isi: (sisa hari, item)
    kedaluwarsa = []

    for item in daftar_item.values():
        if item.stok == 0:
            continue  # stok habis, tidak bisa dimasak
        sisa_hari = (item.exdate - hari_ini).days
        if sisa_hari < 0:
            kedaluwarsa.append(item)
        else:
            bisa_dimasak.append((sisa_hari, item))

    # Urutkan dari yang paling cepat kedaluwarsa
    bisa_dimasak.sort(key=lambda x: x[0])

    print(f"\n{BLUE}--- Rekomendasi Masakan ---{RESET}")
    if len(bisa_dimasak) == 0:
        print("Tidak ada bahan yang bisa dimasak. Cek menu Daftar Belanja.")
    else:
        print("Bahan yang sebaiknya dimasak lebih dulu:")
        for i, (sisa_hari, item) in enumerate(bisa_dimasak, start=1):
            if sisa_hari == 0:
                keterangan = f"{RED}kedaluwarsa HARI INI{RESET}"
            elif sisa_hari <= BATAS_HARI_EXPIRE:
                keterangan = f"{YELLOW}kedaluwarsa {sisa_hari} hari lagi{RESET}"
            else:
                keterangan = f"{GREEN}masih {sisa_hari} hari{RESET}"
            print(f"{i}. {item.nama} (stok {item.stok}) - {keterangan}")

        saran = [item.nama for sisa_hari, item in bisa_dimasak[:JUMLAH_SARAN]]
        print(f"\n{GREEN}Saran: masak hari ini dengan bahan {', '.join(saran)}.{RESET}")

    if len(kedaluwarsa) > 0:
        nama_kedaluwarsa = [item.nama for item in kedaluwarsa]
        print(f"{RED}Jangan dimasak, sudah kedaluwarsa: {', '.join(nama_kedaluwarsa)}.{RESET}")



>>>>>>> 4ff410e39203c8a16194cdfc94d811ab15ab5e98
def main():
    print("==============+ Smart Pantry & Grocery Manager +==============")
    with open('data/stock.json', 'r+') as stock:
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
