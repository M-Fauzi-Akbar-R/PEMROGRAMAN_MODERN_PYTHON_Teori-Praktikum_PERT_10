"""
Soal Praktik 3 — Konversi CSV ke JSON
======================================
Implementasi fungsi convert_csv_to_json() yang membaca file CSV
dan mengkonversinya ke format JSON.

Aturan konversi (sesuai soal):
- Header CSV (baris pertama) menjadi key pada setiap dictionary.
- Setiap baris data menjadi satu dictionary.
- Hasil akhir berupa list of dictionary.
"""

import csv
import json
import os

FILE_CSV = "data_penjualan.csv"
FILE_JSON = "data_penjualan.json"

# Data contoh — dibuat otomatis jika file belum ada
DATA_CONTOH = [
    ["ID", "Produk", "Kategori", "Harga", "Stok"],
    ["PRD001", "Laptop ThinkPad",  "Elektronik",  "8500000", "12"],
    ["PRD002", "Mouse Wireless",   "Aksesoris",   "150000",  "85"],
    ["PRD003", "Keyboard Mekanik", "Aksesoris",   "450000",  "40"],
    ["PRD004", "Monitor 24 inch",  "Elektronik",  "1800000", "25"],
    ["PRD005", "Flash Disk 64GB",  "Penyimpanan", "120000",  "150"],
]


def init_file():
    """Membuat file CSV contoh jika belum ada."""
    if not os.path.exists(FILE_CSV):
        with open(FILE_CSV, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerows(DATA_CONTOH)
        print(f"[info] File contoh '{FILE_CSV}' dibuat.")


def convert_csv_to_json(path_csv, path_json=None):
    """
    Membaca file CSV dan mengkonversinya ke format JSON.

    Header CSV digunakan sebagai key, setiap baris data menjadi satu
    dictionary, dan hasil akhirnya berupa list of dictionary.

    Parameter:
        path_csv  : path file CSV sumber
        path_json : path file JSON tujuan (opsional; jika None,
                    hasil hanya dikembalikan sebagai list tanpa
                    menyimpan file)

    Mengembalikan list of dictionary hasil konversi, atau list kosong
    jika terjadi error.

    Contoh hasil:
        CSV:     ID,Produk,Harga
                 1,Buku,25000
        JSON:    [{"ID": "1", "Produk": "Buku", "Harga": "25000"}]
    """
    hasil = []

    # --- Validasi input: fail-fast sebelum membuka file ---
    if not os.path.isfile(path_csv):
        print(f"[error] File CSV '{path_csv}' tidak ditemukan.")
        return hasil

    try:
        # newline="" wajib untuk modul csv (best practice)
        with open(path_csv, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)

            # DictReader otomatis memakai baris pertama (header) sebagai key.
            # Pastikan header valid sebelum iterasi data.
            if reader.fieldnames is None:
                print(f"[error] File CSV '{path_csv}' kosong / tanpa header.")
                return hasil

            print(f"[info] Kolom header: {reader.fieldnames}")

            for nomor, baris in enumerate(reader, start=2):  # start=2 (header baris 1)
                # Buang nilai None (kolom kosong berlebih) dan strip whitespace
                record = {}
                ada_isi = False
                for key, nilai in baris.items():
                    if key is None:
                        # Kolom berlebih tanpa nama header
                        print(f"[warning] Baris #{nomor}: ada kolom tanpa header, dilewati.")
                        continue
                    nilai_bersih = nilai.strip() if isinstance(nilai, str) else nilai
                    if nilai_bersih:
                        ada_isi = True
                    record[key] = nilai_bersih

                # Lewati baris yang benar-benar kosong
                if ada_isi:
                    hasil.append(record)

    except (FileNotFoundError, PermissionError) as e:
        print(f"[error] Gagal membaca '{path_csv}': {e}")
        return []
    except UnicodeDecodeError as e:
        print(f"[error] Encoding file tidak sesuai: {e}")
        return []
    except csv.Error as e:
        print(f"[error] Kesalahan parsing CSV: {e}")
        return []

    # --- Simpan ke file JSON jika path tujuan diberikan ---
    if path_json is not None:
        try:
            with open(path_json, "w", encoding="utf-8") as f:
                json.dump(hasil, f, indent=2, ensure_ascii=False)
            print(f"[info] Hasil konversi disimpan ke '{path_json}'.")
        except OSError as e:
            print(f"[error] Gagal menulis '{path_json}': {e}")

    return hasil


def tampilkan_hasil(data):
    """Menampilkan hasil konversi di terminal."""
    print()
    print("=" * 70)
    print(f"  HASIL KONVERSI CSV -> JSON ({len(data)} record)")
    print("=" * 70)
    print(json.dumps(data, indent=2, ensure_ascii=False))
    print("=" * 70)


def main():
    init_file()
    data = convert_csv_to_json(FILE_CSV, FILE_JSON)
    if data:
        tampilkan_hasil(data)
    else:
        print("[error] Tidak ada data yang berhasil dikonversi.")


if __name__ == "__main__":
    main()
