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


