"""
Soal Praktik 2 — Baca-Modifikasi-Simpan Konfigurasi JSON
=========================================================
Membaca file JSON berisi konfigurasi sistem, memodifikasi salah satu
nilai konfigurasi, kemudian menyimpan kembali ke file.

Error handling yang diterapkan (sesuai soal):
- FileNotFoundError      : file konfigurasi belum ada / salah path
- json.JSONDecodeError   : isi file bukan JSON yang valid
"""

import json
import os

CONFIG_FILE = "config_sistem.json"

# Konfigurasi contoh — dibuat otomatis jika file belum ada
CONFIG_DEFAULT = {
    "database": {
        "host": "localhost",
        "port": 5432,
        "nama": "db_sistem_informasi",
        "max_koneksi": 100
    },
    "aplikasi": {
        "log_level": "INFO",
        "timeout_detik": 30,
        "mode_debug": False,
        "bahasa": "id"
    },
    "backup": {
        "aktif": True,
        "jadwal": "02:00",
        "retensi_hari": 7
    }
}


def init_file():
    """Membuat file konfigurasi contoh jika belum ada."""
    if not os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(CONFIG_DEFAULT, f, indent=2, ensure_ascii=False)
        print(f"[info] File contoh '{CONFIG_FILE}' dibuat.")


def baca_konfigurasi(path_file):
    """
    Membaca file konfigurasi JSON dengan error handling lengkap.
    Mengembalikan dict konfigurasi, atau None jika gagal.
    """
    try:
        with open(path_file, "r", encoding="utf-8") as f:
            config = json.load(f)
        print(f"[info] Konfigurasi berhasil dimuat dari '{path_file}'.")
        return config

    except FileNotFoundError:
        print(f"[error] File konfigurasi '{path_file}' tidak ditemukan.")
        print("        Solusi: buat file konfigurasi atau jalankan ulang untuk")
        print("        membuat file contoh secara otomatis.")
        return None

    except json.JSONDecodeError as e:
        print(f"[error] Format JSON tidak valid di '{path_file}':")
        print(f"        {e.msg} (baris {e.lineno}, kolom {e.colno})")
        print("        Periksa kembali isi file: tanda kutip, koma, dan kurung.")
        return None

    except PermissionError:
        print(f"[error] Tidak ada izin membaca file '{path_file}'.")
        return None


def simpan_konfigurasi(path_file, config):
    """Menyimpan konfigurasi ke file JSON (pretty-print, encoding eksplisit)."""
    try:
        with open(path_file, "w", encoding="utf-8") as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        print(f"[info] Konfigurasi berhasil disimpan ke '{path_file}'.")
        return True
    except OSError as e:
        print(f"[error] Gagal menulis file '{path_file}': {e}")
        return False


def tampilkan_konfigurasi(config, judul="KONFIGURASI SAAT INI"):
    """Menampilkan isi konfigurasi terformat rapi."""
    print()
    print("=" * 50)
    print(f"  {judul}")
    print("=" * 50)
    print(json.dumps(config, indent=2, ensure_ascii=False))
    print("=" * 50)


def modifikasi_konfigurasi(config):
    """
    Memodifikasi salah satu nilai konfigurasi.
    Skenario: mode_debug diubah menjadi True, timeout dinaikkan jadi 60 detik,
    dan jadwal backup dipindah ke pukul 03:00.
    """
    # Gunakan .get() dengan pengecekan agar tidak KeyError
    aplikasi = config.get("aplikasi")
    if aplikasi is None:
        print("[error] Bagian 'aplikasi' tidak ada dalam konfigurasi.")
        return config

    nilai_lama = aplikasi.get("mode_debug")
    aplikasi["mode_debug"] = True if not nilai_lama else False
    timeout_lama = aplikasi.get("timeout_detik")
    aplikasi["timeout_detik"] = 60

    backup = config.get("backup")
    jadwal_lama = None
    if backup is not None:
        jadwal_lama = backup.get("jadwal")
        backup["jadwal"] = "03:00"

    print("\n[info] Perubahan yang dilakukan:")
    print(f"        aplikasi.mode_debug   : {nilai_lama} -> {aplikasi['mode_debug']}")
    print(f"        aplikasi.timeout_detik: {timeout_lama} -> {aplikasi['timeout_detik']}")
    if backup is not None:
        print(f"        backup.jadwal         : {jadwal_lama} -> {backup['jadwal']}")
    return config


def main():
    init_file()

    # 1. Baca konfigurasi
    config = baca_konfigurasi(CONFIG_FILE)
    if config is None:
        return

    tampilkan_konfigurasi(config)

    # 2. Modifikasi salah satu nilai
    config = modifikasi_konfigurasi(config)

    # 3. Simpan kembali ke file
    if simpan_konfigurasi(CONFIG_FILE, config):
        # 4. Verifikasi: baca ulang untuk memastikan perubahan tersimpan
        hasil = baca_konfigurasi(CONFIG_FILE)
        if hasil is not None:
            tampilkan_konfigurasi(hasil, judul="KONFIGURASI SETELAH DIMODIFIKASI (baca ulang)")


if __name__ == "__main__":
    main()
