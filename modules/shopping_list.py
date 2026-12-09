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
