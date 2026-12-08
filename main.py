# TODO:
# 1. Catatan persediaan barang.
# 2. Daftar dan pengingat expire.
# 3. Notifikasi stok.
# 4. Daftar belanja.

from datetime import datetime as dt
import json
import time

class Item:
    def __init__(self, nama, stok, exdate):
        self.nama = nama
        self.stok = stok
        self.exdate = exdate

MESSAGE = {
    "NO_ITEM": "Belum ada stok tercatat. Mulai dengan menambahkan barang."
}
def menu_tambah_barang():
    pass # Kasih fungsi buat tambah barang
def menu_kurangi_barang():
    pass # Kasih fungsi buat kurangin barang
def menu_daftar_belanja():
    pass # Kasih fungsi buat bikin daftar belanja
def menu_rekomendasi_masakan():
    pass # Kasih fungsi buat bikin rekomendasi menu masakan


def main():
    print("==============+ Smart Pantry & Grocery Manager +==============")
    with open('stock.json', 'r+') as stock:
        try:
            daftar_item = json.load(stock) # Loading daftar stok ke program.
            print(daftar_item)

            # Instansiasi setiap barang menjadi objek class Item:
            for item_name in daftar_item.keys():
                stok = daftar_item[item_name]["stok"]
                exdate = dt.strptime(daftar_item[item_name]["exdate"], "%Y-%m-%d").date()
                daftar_item[item_name] = Item(item_name, stok, exdate)
        except json.JSONDecodeError:
            print(MESSAGE["NO_ITEM"])
        while True:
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
                    time.sleep(3)


if __name__ == "__main__":
    main()
