"""
Soal Praktik 5 — Penggabungan Dua File CSV Berdasarkan NIM
============================================================
Membaca dua file CSV (data mahasiswa dan data nilai), menggabungkan
data berdasarkan NIM (JOIN), kemudian menyimpan hasil penggabungan
ke file JSON.

Diterapkan (sesuai soal):
- Validasi data   : key wajib ada, NIM format benar, nilai IPK/nilai masuk akal
- Error handling  : FileNotFoundError, json.JSONDecodeError, csv.Error, OSError
- Prinsip fail-fast: record invalid dilaporkan dan dilewati, tidak ikut digabung
"""

import csv
import json
import os

FILE_MAHASISWA = "mahasiswa.csv"
FILE_NILAI = "nilai.csv"
FILE_HASIL = "data_gabungan.json"

FIELDNAMES_MHS = ["NIM", "Nama", "Prodi", "Semester"]
FIELDNAMES_NILAI = ["NIM", "MataKuliah", "Nilai", "SKS"]


# ----------------------------------------------------------------------
# Pembuatan data contoh
# ----------------------------------------------------------------------
def init_file_contoh():
    """Membuat file CSV contoh jika belum ada."""
    data_mhs = [
        ["NIM", "Nama", "Prodi", "Semester"],
        ["22001", "Andi Pratama", "Sistem Informasi", "5"],
        ["22002", "Budi Santoso", "Sistem Informasi", "3"],
        ["22003", "Citra Dewi", "Informatika", "5"],
        ["22004", "Dewi Lestari", "Informatika", "3"],
    ]
    data_nilai = [
        ["NIM", "MataKuliah", "Nilai", "SKS"],
        ["22001", "Algoritma", "3.75", "3"],
        ["22001", "Basis Data", "3.50", "3"],
        ["22002", "Algoritma", "3.42", "3"],
        ["22003", "Basis Data", "3.88", "3"],
        ["22003", "Algoritma", "3.90", "3"],
        ["22005", "Jaringan Komputer", "3.20", "3"],   # NIM tidak ada di data mahasiswa
    ]
    if not os.path.exists(FILE_MAHASISWA):
        with open(FILE_MAHASISWA, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(data_mhs)
        print(f"[info] File contoh '{FILE_MAHASISWA}' dibuat.")
    if not os.path.exists(FILE_NILAI):
        with open(FILE_NILAI, "w", newline="", encoding="utf-8") as f:
            csv.writer(f).writerows(data_nilai)
        print(f"[info] File contoh '{FILE_NILAI}' dibuat.")


# ----------------------------------------------------------------------
# Validasi data (fail-fast)
# ----------------------------------------------------------------------
def validasi_mahasiswa(record, nomor_baris):
    """Validasi satu record mahasiswa. Melempar ValueError jika invalid."""
    for key in ("NIM", "Nama", "Prodi", "Semester"):
        if key not in record or record[key] is None or str(record[key]).strip() == "":
            raise ValueError(f"Key wajib '{key}' kosong/tidak ada")
    nim = record["NIM"].strip()
    if len(nim) != 5 or not nim.isdigit():
        raise ValueError(f"NIM '{record['NIM']}' harus 5 digit angka")
    try:
        semester = int(record["Semester"])
        if not (1 <= semester <= 14):
            raise ValueError
    except ValueError:
        raise ValueError(f"Semester '{record['Semester']}' harus angka 1-14")
    return True


def validasi_nilai(record, nomor_baris):
    """Validasi satu record nilai. Melempar ValueError jika invalid."""
    for key in ("NIM", "MataKuliah", "Nilai"):
        if key not in record or record[key] is None or str(record[key]).strip() == "":
            raise ValueError(f"Key wajib '{key}' kosong/tidak ada")
    nim = record["NIM"].strip()
    if len(nim) != 5 or not nim.isdigit():
        raise ValueError(f"NIM '{record['NIM']}' harus 5 digit angka")
    try:
        nilai = float(record["Nilai"])
        if not (0.0 <= nilai <= 4.0):
            raise ValueError
    except ValueError:
        raise ValueError(f"Nilai '{record['Nilai']}' harus angka 0.0-4.0")
    return True


# ----------------------------------------------------------------------
# Pembacaan CSV dengan validasi
# ----------------------------------------------------------------------
def baca_csv_valid(path_file, fieldnames_diharapkan, fungsi_validasi, nama_data):
    """
    Membaca file CSV dan memvalidasi setiap baris dengan fungsi_validasi.
    Mengembalikan list of dict (hanya record valid).
    """
    hasil = []
    try:
        with open(path_file, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)

            if reader.fieldnames is None:
                print(f"[error] File {nama_data} kosong / tanpa header.")
                return []

            # Cek kesesuaian kolom header
            kolom_kurang = set(fieldnames_diharapkan) - set(reader.fieldnames)
            if kolom_kurang:
                print(f"[error] Kolom {sorted(kolom_kurang)} tidak ada di {nama_data}.")
                return []

            for nomor, baris in enumerate(reader, start=2):
                try:
                    fungsi_validasi(baris, nomor)
                    hasil.append({k: v.strip() for k, v in baris.items()})
                except ValueError as e:
                    # Fail-fast per record: laporkan dan lewati, jangan biarkan merambat
                    print(f"[warning] {nama_data} baris #{nomor} invalid: {e} -> dilewati")

    except FileNotFoundError:
        print(f"[error] File '{path_file}' tidak ditemukan.")
        return []
    except PermissionError:
        print(f"[error] Tidak ada izin membaca '{path_file}'.")
        return []
    except UnicodeDecodeError as e:
        print(f"[error] Encoding '{path_file}' tidak sesuai: {e}")
        return []
    except csv.Error as e:
        print(f"[error] Kesalahan parsing CSV di '{path_file}': {e}")
        return []

    print(f"[info] {nama_data}: {len(hasil)} record valid.")
    return hasil


# ----------------------------------------------------------------------
# Penggabungan berdasarkan NIM (join) + penyimpanan JSON
# ----------------------------------------------------------------------
def gabungkan_data(mahasiswa, nilai):
    """
    Menggabungkan data nilai ke data mahasiswa berdasarkan NIM.
    Satu mahasiswa bisa punya banyak mata kuliah -> bentuk list 'nilai'.
    """
    # Index mahasiswa berdasarkan NIM untuk pencarian cepat (O(1))
    index_mhs = {m["NIM"]: m for m in mahasiswa}

    gabungan = []
    for m in mahasiswa:
        gabungan.append({
            "NIM": m["NIM"],
            "Nama": m["Nama"],
            "Prodi": m["Prodi"],
            "Semester": int(m["Semester"]),
            "nilai": [],          # daftar mata kuliah & nilai
            "rata_rata": 0.0,
        })

    index_gab = {g["NIM"]: g for g in gabungan}

    # Masukkan tiap record nilai ke mahasiswa yang sesuai
    for n in nilai:
        target = index_gab.get(n["NIM"])
        if target is None:
            # Nilai dari NIM yang tidak terdaftar -> dilaporkan (integritas referensi)
            print(f"[warning] Nilai NIM '{n['NIM']}' ({n['MataKuliah']}) tidak punya "
                  f"data mahasiswa -> dilewati.")
            continue
        target["nilai"].append({
            "MataKuliah": n["MataKuliah"],
            "Nilai": float(n["Nilai"]),
        })

    # Hitung rata-rata nilai per mahasiswa
    total_ipk_semua = 0.0
    jumlah_mhs_bernilai = 0
    for g in gabungan:
        if g["nilai"]:
            rata = sum(v["Nilai"] for v in g["nilai"]) / len(g["nilai"])
            g["rata_rata"] = round(rata, 2)
            total_ipk_semua += rata
            jumlah_mhs_bernilai += 1
        else:
            g.pop("rata_rata")   # tidak ada nilai -> key dihapus agar bersih

    if jumlah_mhs_bernilai > 0:
        print(f"[info] Rata-rata nilai mahasiswa yang memiliki nilai: "
              f"{total_ipk_semua / jumlah_mhs_bernilai:.2f} "
              f"({jumlah_mhs_bernilai} dari {len(gabungan)} mahasiswa)")
    return gabungan


def simpan_json(path_file, data):
    """Menyimpan data ke file JSON dengan best practice (indent, encoding)."""
    try:
        with open(path_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"[info] Hasil penggabungan disimpan ke '{path_file}' "
              f"({len(data)} mahasiswa).")
        return True
    except OSError as e:
        print(f"[error] Gagal menulis '{path_file}': {e}")
        return False


def main():
    print("=" * 70)
    print("  PENGGABUNGAN DATA MAHASISWA + NILAI -> JSON (JOIN berdasarkan NIM)")
    print("=" * 70)

    init_file_contoh()

    # 1. Baca kedua file dengan validasi
    mahasiswa = baca_csv_valid(FILE_MAHASISWA, FIELDNAMES_MHS,
                               validasi_mahasiswa, "Data mahasiswa")
    nilai = baca_csv_valid(FILE_NILAI, FIELDNAMES_NILAI,
                           validasi_nilai, "Data nilai")

    if not mahasiswa:
        print("[error] Data mahasiswa kosong — proses dihentikan.")
        return

    # 2. Gabungkan
    gabungan = gabungkan_data(mahasiswa, nilai)

    # 3. Simpan ke JSON
    if simpan_json(FILE_HASIL, gabungan):
        # 4. Tampilkan pratinjau hasil
        print()
        print("=" * 70)
        print(f"  PRATINJAU '{FILE_HASIL}'")
        print("=" * 70)
        print(json.dumps(gabungan, indent=2, ensure_ascii=False))
        print("=" * 70)


if __name__ == "__main__":
    main()
