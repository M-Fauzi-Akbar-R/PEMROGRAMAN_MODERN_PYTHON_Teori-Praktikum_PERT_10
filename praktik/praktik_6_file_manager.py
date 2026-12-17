"""
Soal Praktik 6 — Kelas FileManager
===================================
Kelas utilitas untuk operasi file dengan metode:
    read_csv(), write_csv(), read_json(), write_json(), backup(), restore()

Best practice yang diterapkan (dari Bab 8 modul):
1.  Path handling menggunakan pathlib (bukan os.path / string manual)
2.  Encoding eksplisit encoding="utf-8" di semua operasi file
3.  Context manager (with) untuk semua operasi baca-tulis
4.  newline="" untuk operasi CSV
5.  Error handling exception spesifik (FileNotFoundError, PermissionError,
    json.JSONDecodeError, csv.Error, ...)
6.  ensure_ascii=False untuk JSON (teks Indonesia tetap terbaca)
7.  indent=2 untuk JSON agar mudah dibaca dan di-debug
"""

import csv
import json
import shutil
from datetime import datetime
from pathlib import Path


class FileManager:
    """
    Kelas utilitas operasi file (CSV, JSON, backup, restore).

    Semua path diterima sebagai string atau Path dan dinormalisasi
    menjadi objek pathlib.Path di dalam kelas.
    """

    def __init__(self, base_dir=None, backup_dir="backup"):
        """
        Parameter:
            base_dir   : direktori kerja utama (default: folder saat ini)
            backup_dir : nama folder penyimpanan backup (relatif ke base_dir)
        """
        self.base_dir = Path(base_dir) if base_dir is not None else Path.cwd()
        self.backup_dir = self.base_dir / backup_dir
        # Buat direktori jika belum ada (parents=True: sekalian buat induknya)
        self.backup_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # Metode internal
    # ------------------------------------------------------------------
    def _resolve(self, path):
        """Normalisasi path string/Path menjadi Path lengkap terhadap base_dir."""
        p = Path(path)
        return p if p.is_absolute() else self.base_dir / p

    # ------------------------------------------------------------------
    # CSV
    # ------------------------------------------------------------------
    def read_csv(self, path):
        """
        Membaca file CSV -> list of dict (header otomatis menjadi key).

        Mengembalikan list kosong dan mencetak pesan error jika gagal.
        """
        f_path = self._resolve(path)
        try:
            with open(f_path, "r", newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                data = list(reader)
            print(f"[ok] read_csv  : '{f_path.name}' ({len(data)} record)")
            return data
        except FileNotFoundError:
            print(f"[error] read_csv  : file '{f_path}' tidak ditemukan.")
        except PermissionError:
            print(f"[error] read_csv  : tidak ada izin membaca '{f_path}'.")
        except UnicodeDecodeError as e:
            print(f"[error] read_csv  : encoding tidak sesuai di '{f_path}': {e}")
        except csv.Error as e:
            print(f"[error] read_csv  : kesalahan parsing CSV: {e}")
        return []

    def write_csv(self, path, data, fieldnames=None):
        """
        Menulis list of dict ke file CSV.

        Parameter:
            path       : tujuan file
            data       : list of dict
            fieldnames : daftar kolom (opsional; default = key dict pertama)
        """
        f_path = self._resolve(path)
        if not data:
            print("[error] write_csv : data kosong, tidak ada yang ditulis.")
            return False
        if fieldnames is None:
            fieldnames = list(data[0].keys())

        try:
            with open(f_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(data)
            print(f"[ok] write_csv : '{f_path.name}' ({len(data)} record)")
            return True
        except PermissionError:
            print(f"[error] write_csv : tidak ada izin menulis '{f_path}'.")
        except OSError as e:
            print(f"[error] write_csv : gagal menulis '{f_path}': {e}")
        return False

    # ------------------------------------------------------------------
    # JSON
    # ------------------------------------------------------------------
    def read_json(self, path):
        """
        Membaca file JSON -> objek Python (dict/list).
        Mengembalikan None jika file tidak ada atau JSON tidak valid.
        """
        f_path = self._resolve(path)
        try:
            with open(f_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            print(f"[ok] read_json : '{f_path.name}'")
            return data
        except FileNotFoundError:
            print(f"[error] read_json : file '{f_path}' tidak ditemukan.")
        except json.JSONDecodeError as e:
            print(f"[error] read_json : JSON tidak valid di '{f_path}' "
                  f"({e.msg}, baris {e.lineno}, kolom {e.colno}).")
        except PermissionError:
            print(f"[error] read_json : tidak ada izin membaca '{f_path}'.")
        return None

    def write_json(self, path, data):
        """Menulis objek Python ke file JSON (indent=2, ensure_ascii=False)."""
        f_path = self._resolve(path)
        try:
            with open(f_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            print(f"[ok] write_json: '{f_path.name}'")
            return True
        except (TypeError, ValueError) as e:
            print(f"[error] write_json: data tidak bisa diserialisasi ke JSON: {e}")
        except PermissionError:
            print(f"[error] write_json: tidak ada izin menulis '{f_path}'.")
        except OSError as e:
            print(f"[error] write_json: gagal menulis '{f_path}': {e}")
        return False

    # ------------------------------------------------------------------
    # Backup & Restore
    # ------------------------------------------------------------------
    def backup(self, path):
        """
        Membuat salinan backup file ke folder backup.
        Nama backup memuat tanggal & jam agar setiap backup unik dan
        tidak menimpa backup sebelumnya:
            <nama_file>.bak.2025-01-15_143025
        """
        src = self._resolve(path)
        if not src.is_file():
            print(f"[error] backup   : file '{src}' tidak ditemukan.")
            return None

        stamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
        dst = self.backup_dir / f"{src.name}.bak.{stamp}"
        try:
            shutil.copy2(src, dst)   # copy2: metadata (mtime) ikut disalin
            print(f"[ok] backup   : '{src.name}' -> '{dst.relative_to(self.base_dir)}'")
            # Kembalikan path absolut agar aman dipakai ulang oleh restore()
            # (path relatif akan di-resolve terhadap base_dir dua kali)
            return dst.resolve()
        except (OSError, shutil.SameFileError) as e:
            print(f"[error] backup   : gagal menyalin '{src}': {e}")
            return None

    def restore(self, backup_path, target=None):
        """
        Mengembalikan file dari backup ke lokasi asalnya (atau lokasi lain).

        Parameter:
            backup_path : path file backup (hasil dari backup())
            target      : lokasi tujuan restore (opsional; default = nama file
                          asli di base_dir, diambil dari nama backup
                          dengan menyangkan suffix '.bak.<timestamp>')
        """
        src = self._resolve(backup_path)
        if not src.is_file():
            print(f"[error] restore : file backup '{src}' tidak ditemukan.")
            return None

        if target is None:
            # 'data.csv.bak.2025-01-15_143025' -> 'data.csv'
            nama_asli = src.name.split(".bak.")[0]
            dst = self.base_dir / nama_asli
        else:
            dst = self._resolve(target)

        try:
            shutil.copy2(src, dst)
            print(f"[ok] restore  : '{src.name}' -> '{dst}'")
            return dst
        except (OSError, shutil.SameFileError) as e:
            print(f"[error] restore : gagal mengembalikan '{src}': {e}")
            return None

    def daftar_backup(self):
        """Menampilkan semua file backup yang tersimpan."""
        files = sorted(self.backup_dir.glob("*.bak.*"))
        print(f"\nFile backup di '{self.backup_dir}':")
        if not files:
            print("  (kosong)")
        for f in files:
            print(f"  - {f.name}  ({f.stat().st_size} bytes)")
        return files


# ----------------------------------------------------------------------
# Demo penggunaan
# ----------------------------------------------------------------------
def main():
    print("=" * 70)
    print("  DEMO KELAS FileManager — utilitas operasi file dengan pathlib")
    print("=" * 70)

    # Semua file demo disimpan di folder demo_filemanager agar rapi
    fm = FileManager(base_dir="demo_filemanager")

    # --- 1. write_csv + read_csv ---
    data_mhs = [
        {"NIM": "22001", "Nama": "Andi Pratama", "Prodi": "Sistem Informasi", "IPK": "3.75"},
        {"NIM": "22002", "Nama": "Budi Santoso", "Prodi": "Sistem Informasi", "IPK": "3.42"},
        {"NIM": "22003", "Nama": "Citra Dewi",   "Prodi": "Informatika",      "IPK": "3.88"},
    ]
    fm.write_csv("mahasiswa.csv", data_mhs)
    hasil_csv = fm.read_csv("mahasiswa.csv")
    print(f"     Contoh record: {hasil_csv[0]}")

    # --- 2. write_json + read_json ---
    konfigurasi = {
        "aplikasi": {"nama": "Sistem Informasi Akademik", "versi": "1.0"},
        "database": {"host": "localhost", "port": 5432},
        "fitur": ["login", "krs", "kartu ujian"],
    }
    fm.write_json("config_app.json", konfigurasi)
    hasil_json = fm.read_json("config_app.json")
    print(f"     Nama aplikasi : {hasil_json['aplikasi']['nama']}")

    # --- 3. backup ---
    bak_csv = fm.backup("mahasiswa.csv")
    bak_json = fm.backup("config_app.json")

    # --- 4. ubah file asli, lalu restore dari backup ---
    data_mhs.append({"NIM": "22004", "Nama": "Dewi Lestari",
                     "Prodi": "Informatika", "IPK": "3.60"})
    fm.write_csv("mahasiswa.csv", data_mhs)
    print(f"\n[info] Setelah diedit, isi CSV jadi {len(fm.read_csv('mahasiswa.csv'))} record.")

    print("[info] Mengembalikan versi asli dari backup...")
    if bak_csv:
        fm.restore(bak_csv)
    print(f"[info] Setelah restore, isi CSV kembali {len(fm.read_csv('mahasiswa.csv'))} record.")

    # --- 5. demonstrasi error handling ---
    print("\n[info] Demonstrasi penanganan error:")
    fm.read_csv("file_tidak_ada.csv")        # FileNotFoundError
    fm.read_json("json_rusak.json")          # JSONDecodeError
    Path("demo_filemanager/json_rusak.json").write_text(
        "{nama: 'salah format'", encoding="utf-8")
    fm.read_json("json_rusak.json")          # sekarang file ada tapi JSON invalid

    # --- 6. daftar backup ---
    fm.daftar_backup()

    print("\n[done] Demo selesai.")


if __name__ == "__main__":
    main()
