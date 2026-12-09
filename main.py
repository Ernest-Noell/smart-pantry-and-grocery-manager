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
