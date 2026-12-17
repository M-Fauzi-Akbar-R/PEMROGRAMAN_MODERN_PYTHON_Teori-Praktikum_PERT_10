"""
Soal Praktik 1 — Rata-rata Gaji per Jabatan
============================================
Membaca file CSV berisi data karyawan (NIP, Nama, Jabatan, Gaji),
kemudian menghitung dan menampilkan rata-rata gaji per jabatan.

Pembacaan menggunakan csv.DictReader sesuai permintaan soal.
"""

import csv
import os

FILE_CSV = "data_karyawan.csv"

FIELDNAMES = ["NIP", "Nama", "Jabatan", "Gaji"]

# Data contoh — dibuat otomatis jika file belum ada
DATA_CONTOH = [
    {"NIP": "19800101", "Nama": "Andi Pratama",  "Jabatan": "Programmer",   "Gaji": "8500000"},
    {"NIP": "19800202", "Nama": "Budi Santoso",  "Jabatan": "Programmer",   "Gaji": "9200000"},
    {"NIP": "19800303", "Nama": "Citra Dewi",    "Jabatan": "Analyst",      "Gaji": "7800000"},
    {"NIP": "19800404", "Nama": "Dewi Lestari",  "Jabatan": "Analyst",      "Gaji": "8100000"},
    {"NIP": "19800505", "Nama": "Eko Saputra",   "Jabatan": "Manager",      "Gaji": "15000000"},
    {"NIP": "19800606", "Nama": "Fitri Handayani","Jabatan": "Manager",     "Gaji": "16000000"},
    {"NIP": "19800707", "Nama": "Gunawan Wibowo","Jabatan": "HRD",          "Gaji": "6500000"},
    {"NIP": "19800808", "Nama": "Hana Puspita",  "Jabatan": "HRD",          "Gaji": "7000000"},
    {"NIP": "19800909", "Nama": "Indra Gunawan", "Jabatan": "Programmer",   "Gaji": "8800000"},
    {"NIP": "19801010", "Nama": "Joko Susilo",   "Jabatan": "Analyst",      "Gaji": "7600000"},
]


def init_file():
    """Inisialisasi file CSV contoh jika belum ada."""
    if not os.path.exists(FILE_CSV):
        with open(FILE_CSV, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
            writer.writeheader()
            writer.writerows(DATA_CONTOH)
        print(f"[info] File contoh '{FILE_CSV}' dibuat.")


def baca_karyawan(path_file):
    """
    Membaca file CSV data karyawan menggunakan csv.DictReader.
    Mengembalikan list of dict; list kosong jika file bermasalah.
    """
    karyawan = []
    try:
        with open(path_file, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for baris in reader:
                karyawan.append(baris)
    except FileNotFoundError:
        print(f"[error] File '{path_file}' tidak ditemukan.")
    except PermissionError:
        print(f"[error] Tidak ada izin membaca file '{path_file}'.")
    except UnicodeDecodeError as e:
        print(f"[error] Encoding file tidak sesuai: {e}")
    return karyawan


def rata_rata_gaji_per_jabatan(karyawan):
    """
    Menghitung rata-rata gaji per jabatan.
    Mengembalikan dict: {jabatan: {"total": x, "jumlah": n, "rata_rata": y}}

    Record dengan Gaji tidak valid (bukan angka) dilewati dan dilaporkan
    (prinsip fail-fast: data invalid tidak ikut dihitung).
    """
    statistik = {}
    for i, k in enumerate(karyawan, start=1):
        jabatan = k["Jabatan"].strip()
        try:
            gaji = float(k["Gaji"])
        except (ValueError, TypeError):
            print(f"[warning] Baris #{i}: Gaji '{k['Gaji']}' tidak valid, dilewati.")
            continue

        if jabatan not in statistik:
            statistik[jabatan] = {"total": 0.0, "jumlah": 0}
        statistik[jabatan]["total"] += gaji
        statistik[jabatan]["jumlah"] += 1

    for jabatan, s in statistik.items():
        s["rata_rata"] = s["total"] / s["jumlah"] if s["jumlah"] > 0 else 0.0
    return statistik


def tampilkan_laporan(statistik):
    """Menampilkan laporan rata-rata gaji per jabatan dalam format tabel."""
    print()
    print("=" * 60)
    print("  LAPORAN RATA-RATA GAJI PER JABATAN")
    print("=" * 60)
    print(f"{'Jabatan':<15}{'Jumlah':>8}{'Total Gaji':>18}{'Rata-rata':>18}")
    print("-" * 60)

    total_semua = 0
    for jabatan, s in sorted(statistik.items()):
        total_semua += s["total"]
        print(f"{jabatan:<15}{s['jumlah']:>8}"
              f"{'Rp ' + format(int(s['total']), ','):>18}"
              f"{'Rp ' + format(int(s['rata_rata']), ','):>18}")

    print("-" * 60)
    print(f"{'TOTAL':<15}{'':>8}{'Rp ' + format(int(total_semua), ','):>18}")
    print("=" * 60)


def main():
    init_file()
    karyawan = baca_karyawan(FILE_CSV)

    if not karyawan:
        print("[error] Tidak ada data karyawan untuk diproses.")
        return

    print(f"[info] Berhasil membaca {len(karyawan)} record karyawan.")
    statistik = rata_rata_gaji_per_jabatan(karyawan)
    tampilkan_laporan(statistik)


if __name__ == "__main__":
    main()
