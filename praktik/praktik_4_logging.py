"""
Soal Praktik 4 — Sistem Logging Sederhana dengan Rotasi Harian
===============================================================
Menulis log aktivitas ke file dengan format:
    [timestamp] [LEVEL] pesan
contoh:
    [2025-01-15 14:30:25] [INFO] Aplikasi dimulai

Rotasi file log sederhana: file log baru dibuat setiap hari,
dengan nama file berdasarkan tanggal, misalnya:
    logs/app_2025-01-15.log
    logs/app_2025-01-16.log   <- otomatis ke sini saat tanggal berganti
"""

import os
from datetime import datetime

LOG_DIR = "logs"

# Level yang diizinkan — sesuai kebiasaan logging standar
LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")


def path_log_hari_ini(tanggal=None):
    """
    Mengembalikan path file log untuk tanggal tertentu.
    Nama file memuat tanggal -> inilah mekanisme rotasi harian.
    """
    if tanggal is None:
        tanggal = datetime.now().strftime("%Y-%m-%d")
    return os.path.join(LOG_DIR, f"app_{tanggal}.log")


def tulis_log(level, pesan, timestamp=None):
    """
    Menulis satu baris log dengan format [timestamp] [LEVEL] pesan.

    - level   : DEBUG/INFO/WARNING/ERROR/CRITICAL (tidak valid -> WARNING)
    - pesan   : teks log
    - timestamp : datetime opsional untuk pengujian; default waktu sekarang
    """
    # Validasi level: fail-fast, level asing dinormalisasi ke WARNING
    level = str(level).upper()
    if level not in LEVELS:
        print(f"[warning] Level '{level}' tidak dikenal, dipakai WARNING.")
        level = "WARNING"

    # ROTASI HARIAN: path file ditentukan dari TANGGAL pada timestamp log.
    # Ketika tanggal berganti (atau log ditulis untuk tanggal lain),
    # otomatis ditulis ke file log hari tersebut.
    if timestamp is None:
        timestamp = datetime.now()
    waktu_str = timestamp.strftime("%Y-%m-%d %H:%M:%S")
    nama_file = path_log_hari_ini(timestamp.strftime("%Y-%m-%d"))

    os.makedirs(LOG_DIR, exist_ok=True)  # pastikan folder logs ada

    # Mode "a" (append): log baru ditambahkan, tidak pernah menimpa log lama.
    with open(nama_file, "a", encoding="utf-8") as f:
        f.write(f"[{waktu_str}] [{level}] {pesan}\n")

    return nama_file


def baca_log(nama_file):
    """Membaca dan menampilkan isi file log."""
    try:
        with open(nama_file, "r", encoding="utf-8") as f:
            isi = f.readlines()
    except FileNotFoundError:
        print(f"[error] File log '{nama_file}' tidak ditemukan.")
        return []

    print()
    print("=" * 70)
    print(f"  ISI FILE LOG: {nama_file} ({len(isi)} baris)")
    print("=" * 70)
    for baris in isi:
        print(baris.rstrip("\n"))
    print("=" * 70)
    return isi


def daftar_file_log():
    """Menampilkan semua file log yang ada di folder logs (rotasi yang sudah terjadi)."""
    if not os.path.isdir(LOG_DIR):
        print("[info] Folder logs belum ada.")
        return []

    files = sorted(f for f in os.listdir(LOG_DIR) if f.startswith("app_") and f.endswith(".log"))
    print()
    print(f"File log di folder '{LOG_DIR}/' (rotasi harian):")
    if not files:
        print("  (kosong)")
    for nama in files:
        ukuran = os.path.getsize(os.path.join(LOG_DIR, nama))
        print(f"  - {nama}  ({ukuran} bytes)")
    return files


def demo_rotasi_tanggal_lain():
    """
    Demonstrasi rotasi: menulis beberapa log dengan tanggal berbeda
    untuk memperlihatkan bahwa file log berpindah sesuai tanggal.
    """
    print("\n[info] Demonstrasi rotasi: menulis log untuk 3 tanggal berbeda...")
    # Simulasi log kemarin dan lusa menggunakan timestamp manual
    from datetime import timedelta

    kemarin = datetime.now() - timedelta(days=1)
    lusa = datetime.now() - timedelta(days=2)

    tulis_log("INFO", "Backup otomatis selesai (simulasi dua hari lalu)", timestamp=lusa)
    tulis_log("WARNING", "Disk hampir penuh (simulasi kemarin)", timestamp=kemarin)
    tulis_log("INFO", "User 'admin' login ke sistem")
    tulis_log("ERROR", "Koneksi database timeout setelah 30 detik")
    tulis_log("CRITICAL", "Service utama berhenti mendadak")


def main():
    print("=" * 70)
    print("  DEMO SISTEM LOGGING SEDERHANA DENGAN ROTASI HARIAN")
    print("=" * 70)

    demo_rotasi_tanggal_lain()

    # Tampilkan isi log hari ini
    isi = baca_log(path_log_hari_ini())

    # Tampilkan semua file log (terlihat 3 file: lusa, kemarin, hari ini)
    daftar_file_log()

    print(f"\n[info] Total baris log hari ini: {len(isi)}")


if __name__ == "__main__":
    main()
