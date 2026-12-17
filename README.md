# Pertemuan 10 — File Processing dan Serialisasi Data (CSV, JSON)

**Nama:** Muhammad Fauzi Akbar Rafsanjani

**NPM:** 20241320022

**Program Studi:** Sistem Informasi

**Mata Kuliah:** Pemrograman Modern (Python)

**Materi:** Jawaban Latihan Soal Teori (Modul Bahan Ajar: File Processing dan Serialisasi Data untuk Data Operasional Sistem Informasi)

---

## A. Soal Teori

### 1. Perbedaan mode akses file `r`, `w`, dan `a` dalam Python

| Mode | Perilaku | Jika file belum ada | Jika file sudah ada |
|------|----------|---------------------|---------------------|
| `r` (read) | Hanya untuk membaca | Error `FileNotFoundError` | Isi file **tetap utuh**, pointer di **awal** file |
| `w` (write) | Hanya untuk menulis | Dibuat baru | Isi lama **dihapus seluruhnya** (ditimpa/overwrite), pointer di awal file |
| `a` (append) | Hanya untuk menambahkan | Dibuat baru | Isi lama **tetap utuh**, data baru **ditambahkan di akhir** file |

Penjelasan:

- **`r` (read-only)** adalah mode default dari `open()`. File dibuka dalam kondisi hanya-baca, sehingga setiap upaya menulis akan memunculkan `io.UnsupportedOperation: not writable`. Karena file pointer berada di awal file, proses pembacaan dimulai dari byte pertama.
- **`w` (write-only)** berperilaku destruktif terhadap data lama: begitu file dibuka dengan mode `w`, isi file yang sudah ada langsung dikosongkan (truncate) sebelum satu byte pun ditulis. Mode ini harus digunakan hati-hati karena data lama yang terhapus tidak dapat dikembalikan. Jika kita berniat menambah data tetapi keliru memakai `w`, data historis akan hilang.
- **`a` (append)** menempatkan file pointer di akhir file, sehingga setiap penulisan selalu ditambahkan setelah konten yang sudah ada. Mode ini ideal untuk operasi logging dan pencatatan data historis, karena entri baru tidak pernah merusak entri sebelumnya.

Contoh demonstrasi singkat:

```python
# Kondisi awal: catatan.txt berisi "data lama\n"

with open("catatan.txt", "r") as f:   # aman, isi terbaca utuh
    print(f.read())                   # "data lama"

with open("catatan.txt", "w") as f:   # ISI LAMA HILANG!
    f.write("data baru\n")

with open("catatan.txt", "a") as f:   # menambah, tidak merusak
    f.write("data tambahan\n")
# Isi akhir: "data baru\ndata tambahan\n"
```

---

### 2. Mengapa context manager (`with`) lebih direkomendasikan daripada `open()` dan `close()` manual

Penggunaan `with` direkomendasikan karena statement ini menjamin file **selalu tertutup secara otomatis** ketika blok selesai dieksekusi, **bahkan ketika terjadi exception** di dalam blok tersebut. Pola ini mengikuti prinsip **RAII (Resource Acquisition Is Initialization)**: sumber daya yang diambil akan dilepas dengan pasti.

Kelemahan pola manual:

```python
# Pola manual — berisiko
file_obj = open("data.txt", "r")
konten = file_obj.read()      # Jika baris ini melempar exception...
file_obj.close()              # ...baris ini TIDAK PERNAH dijalankan!
```

Jika antara `open()` dan `close()` terjadi exception (misalnya `UnicodeDecodeError` saat membaca, atau kesalahan logika seperti pembagian nol saat memproses isi file), maka `close()` tidak pernah dipanggil. Akibatnya terjadi **resource leak**: file handle tetap terbuka, memori buffer tidak dilepas, dan pada beberapa sistem operasi file tersebut terkunci sehingga **proses lain tidak dapat mengaksesnya** (misalnya proses backup gagal membaca file karena file masih di-hold oleh proses yang crash).

Contoh skenario nyata di mana kegagalan menutup file menyebabkan masalah:

1. **Program logging jangka panjang** membuka file log dengan pola manual, lalu crash karena data input tidak valid. File log tetap terbuka; pada Windows, file log tidak dapat dihapus atau dirotasi oleh utilitas lain.
2. **Aplikasi batch membaca ribuan file** dalam satu proses tanpa menutup file di tengah jalan. Karena jumlah file handle yang boleh dibuka oleh satu proses terbatas (misalnya ulimit di Linux), program akhirnya gagal dengan `OSError: Too many open files`.
3. **Data belum ter-flush ke disk**: penulisan dengan pola manual yang diakhiri crash menyebabkan data yang masih ada di buffer belum ditulis ke disk, sehingga data hilang padahal menurut program ia sudah "menulis".

Dengan `with`, semua risiko di atas hilang:

```python
# Pola best practice
with open("data.txt", "r", encoding="utf-8") as f:
    konten = f.read()   # Jika exception terjadi di sini,
                        # close() TETAP dipanggil secara otomatis
```

Selain itu, `with` mendukung pembukaan beberapa file sekaligus dalam satu statement — berguna saat membaca satu file dan menulis ke file lain secara simultan (transformasi/migrasi data):

```python
with open("input.csv", "r") as fin, open("output.csv", "w") as fout:
    for line in fin:
        fout.write(line.upper())
```

---

### 3. Perbedaan `read()`, `readline()`, dan `readlines()` — dan metode terbaik untuk file sangat besar

| Metode | Perilaku | Nilai kembalian |
|--------|----------|-----------------|
| `read()` | Membaca **seluruh isi file** sekaligus | Satu string berisi seluruh isi file |
| `readline()` | Membaca **satu baris** pada satu pemanggilan; pemanggilan berikutnya membaca baris berikutnya (pointer maju) | Satu string satu baris (termasuk karakter `\n`) |
| `readlines()` | Membaca seluruh file dan memecahnya per baris | **List** of string, satu elemen per baris |

```python
with open("data_mahasiswa.txt", "r") as f:
    seluruh = f.read()        # seluruh isi sebagai satu string

with open("data_mahasiswa.txt", "r") as f:
    baris1 = f.readline()     # baris pertama saja
    baris2 = f.readline()     # baris kedua saja

with open("data_mahasiswa.txt", "r") as f:
    daftar = f.readlines()    # list semua baris
```

**Rekomendasi untuk file berukuran sangat besar: iterasi langsung pada objek file (`for baris in f`).**

Alasannya adalah penggunaan memori:

- `read()` dan `readlines()` memuat **seluruh isi file ke memori RAM** sekaligus. Untuk file ratusan MB hingga GB, pendekatan ini tidak efisien dan berpotensi menyebabkan `MemoryError`, karena program bisa saja membutuhkan memori lebih besar daripada RAM yang tersedia.
- Iterasi langsung (`for baris in f:`) bekerja secara **lazy (streaming)**: Python hanya membaca **satu baris pada satu waktu** dari disk hanya ketika loop membutuhkannya, lalu baris sebelumnya dapat dibersihkan dari memori. Kebutuhan memori konstan (sebesar satu baris) tidak peduli seberapa besar file-nya, sehingga program mampu memproses file yang lebih besar daripada kapasitas RAM.

```python
# Paling hemat memori untuk file besar
with open("data_besar.csv", "r", encoding="utf-8") as f:
    for baris in f:           # satu baris pada satu waktu
        proses(baris)
```

Alternatif lain untuk file biner sangat besar adalah membaca dalam **chunk** berukuran tetap menggunakan `f.read(chunk_size)` di dalam loop (misalnya 8 KB per chunk), yang juga bersifat streaming.

---

### 4. Perbedaan `csv.reader` dan `csv.DictReader`

| Aspek | `csv.reader` | `csv.DictReader` |
|-------|--------------|------------------|
| Bentuk keluaran | **List** nilai field per baris | **Dictionary** (`OrderedDict`/dict) per baris |
| Cara akses nilai | Berdasarkan **indeks posisi** (`baris[0]`, `baris[1]`, ...) | Berdasarkan **nama kolom** dari baris header (`baris["NIM"]`) |
| Penanganan header | Manual (dibaca dengan `next(reader)`) | Otomatis dipakai sebagai key dictionary |
| Ketahanan perubahan struktur | Rentan bug bila urutan kolom berubah | Tahan: kode tidak berubah selama nama kolom ada |
| Keterbacaan kode | Kurang jelas (`row[2]` tidak informatif) | Jelas dan self-documented (`row["IPK"]`) |

```python
import csv

# csv.reader — akses berbasis indeks
with open("mahasiswa.csv", "r", newline="") as f:
    reader = csv.reader(f)
    header = next(reader)          # baris header dibaca manual
    for nim, nama, ipk in reader:  # urutan harus tepat!
        print(f"{nim} - {nama}: {ipk}")

# csv.DictReader — akses berbasis nama kolom
with open("mahasiswa.csv", "r", newline="") as f:
    for baris in csv.DictReader(f):
        print(f"{baris['NIM']} - {baris['Nama']}: {baris['IPK']}")
```

**Kapan `DictReader` lebih menguntungkan:**

1. **Banyak kolom** (misalnya 15–20 kolom data operasional): mengingat indeks posisi setiap kolom rawan salah; `baris["gaji"]` jauh lebih aman daripada `baris[4]`.
2. **Struktur file dapat berubah** (kolom ditambahkan/disisipkan/diurut ulang oleh sistem lain): kode berbasis indeks harus diperbarui setiap kali urutan kolom berubah, sedangkan kode berbasis nama kolom tidak perlu dimodifikasi selama nama kolom masih ada. Ini sangat penting untuk data import/export antar sistem.
3. **Keterbacaan dan maintainabilitas**: kode yang memakai nama kolom lebih mudah dipahami dan di-review oleh programmer lain, sehingga mengurangi bug jangka panjang pada aplikasi Sistem Informasi yang dirawat lintas angkatan developer.

Catatan: untuk data sederhana berkolom sedikit dengan struktur yang pasti stabil, `csv.reader` tetap cukup dan sedikit lebih cepat karena overhead dictionary dihilangkan.

---

### 5. Fungsi parameter `ensure_ascii` pada `json.dumps()` — dan mengapa `ensure_ascii=False` direkomendasikan untuk teks bahasa Indonesia

Parameter `ensure_ascii` mengontrol bagaimana **karakter non-ASCII** ditangani saat serialisasi:

- **`ensure_ascii=True`** (default): semua karakter non-ASCII di-escape menjadi **Unicode escape sequence** (`\uXXXX`). Teksnya tetap valid secara teknis, tetapi tidak langsung terbaca manusia.
- **`ensure_ascii=False`**: karakter non-ASCII **ditulis apa adanya** (karakter asli), sehingga output langsung terbaca.

Contoh nyata:

```python
import json
data = {"nama": "Nur Hidayah", "lokasi": "Sukajaya, Cirebon"}

print(json.dumps(data, ensure_ascii=True))
# {"nama": "Nur Hidayah", "lokasi": "Sukajaya, Cirebon"}   <- tetap terbaca di sini
# Tetapi karakter seperti é, ñ, 中, atau emoji menjadi "\u00e9", "\u4e2d", dst.

print(json.dumps(data, ensure_ascii=False))
# {"nama": "Nur Hidayah", "lokasi": "Sukajaya, Cirebon"}   <- karakter asli
```

**Mengapa `ensure_ascii=False` direkomendasikan untuk data bahasa Indonesia:**

1. **Keterbacaan (human-readable)**: file JSON konfigurasi atau data operasional sering diperiksa dan diedit langsung oleh administrator. Dengan `ensure_ascii=False`, isi file identik dengan teks aslinya — tidak ada escape sequence yang menghalangi pembacaan. Ini khususnya penting ketika data mengandung karakter non-ASCII seperti huruf beraksen, simbol mata uang, atau nama tempat/sumber daya dengan karakter khusus.
2. **Ukuran file lebih kecil**: satu karakter asli disimpan dalam beberapa byte UTF-8, sedangkan bentuk `\uXXXX` menyimpan **enam karakter** untuk satu karakter asli. Untuk data berisi banyak teks non-ASCII, `ensure_ascii=False` menghasilkan file yang lebih ringkas.
3. **Debugging lebih mudah**: saat inspeksi isi file dengan editor atau `cat`, developer langsung melihat karakter asli, tidak perlu melakukan decode escape sequence terlebih dahulu.

Syarat penting: saat menulis/membaca file dengan `ensure_ascii=False`, file harus dibuka dengan `encoding="utf-8"` agar karakter non-ASCII tersimpan dan terbaca dengan benar di semua platform.

---

### 6. Perbandingan keamanan format serialisasi CSV, JSON, dan Pickle — mengapa `pickle.load()` berbahaya

| Format | Keamanan | Alasan |
|--------|----------|--------|
| **CSV** | **Aman** | Hanya teks biasa; tidak ada mekanisme eksekusi kode. Parsing tidak pernah menjalankan apapun dari isi data |
| **JSON** | **Aman** | Juga teks biasa; `json.loads()` hanya mengkonversi string menjadi tipe data dasar (dict, list, str, int, float, bool, None) — tidak ada eksekusi kode |
| **Pickle** | **Tidak aman** | Format biner yang dapat menyimpan **kode Python**; `pickle.load()` dapat mengeksekusi **kode arbiter (arbitrary code execution)** selama proses deserialisasi |

**Mengapa `pickle.load()` berbahaya:**

Pickle tidak sekadar menyimpan data, melainkan menyimpan **cara membangun kembali objek Python**, termasuk instruksi untuk memanggil fungsi/konstruktor tertentu. Format pickle dapat merepresentasikan objek apa pun — dan di antara instruksi yang tersimpan, penyerang dapat menyelipkan objek jahat yang, saat di-unpickle, **mengeksekusi perintah apa pun** dengan hak akses program yang menjalankan `pickle.load()`: menghapus file, membaca file berisi kredensial, mengunduh malware, atau membuka koneksi balik ke server penyerang. Dengan kata lain, memanggil `pickle.load()` pada data dari sumber tidak terpercaya sama saja dengan **menjalankan program buatan penyerang** di komputer kita.

Skenario serangan nyata:

1. **File yang diunggah pengguna**: aplikasi menerima file `.pkl` dari pengguna untuk "restore data". Pengguna jahat mengunggah pickle berisi payload eksekusi perintah — begitu server memanggil `pickle.load()`, servernya dikendalikan penyerang.
2. **Data dari jaringan tanpa autentikasi**: dua layanan bertukar objek pickle lewat socket/queue; penyerang yang dapat menyisipkan paket mengirim pickle jahat ke layanan penerima.

**Kesimpulan dan rekomendasi:**

- `pickle.load()` **hanya boleh digunakan pada data yang dibuat sendiri oleh program kita** dan tersimpan di lokasi yang terlindungi (caching internal, checkpointing, sesi internal).
- Untuk pertukaran data antar sistem, antar proses, atau data dari luar — **selalu gunakan JSON** atau format teks aman lainnya.
- Jika serialisasi biner diperlukan untuk data eksternal, pertimbangkan format dengan desain aman seperti protokol yang tidak mengeksekusi kode.

---

### 7. Empat exception paling umum pada operasi file processing

Berdasarkan modul, exception umum pada file processing antara lain:

**a) `FileNotFoundError` — file yang dibuka tidak ditemukan**

Terjadi ketika file dibuka dengan mode baca (`r` atau `r+`) tetapi file tidak ada di path tersebut, misalnya salah nama, salah direktori, atau file memang belum dibuat.

```python
open("data_mahasiswa.csv", "r")
# FileNotFoundError: [Errno 2] No such file or directory: 'data_mahasiswa.csv'
```
Skenario: program membaca `laporan_harian.csv` yang seharusnya dibuat oleh job batch malam sebelumnya, tetapi job tersebut gagal berjalan.

**b) `PermissionError` — tidak memiliki izin akses file**

Terjadi ketika program mencoba membaca/menulis file yang tidak diizinkan oleh sistem operasi: file read-only, file milik user lain, atau direktori sistem yang terproteksi.

```python
open("/etc/passwd", "w")
# PermissionError: [Errno 13] Permission denied
```
Skenario: aplikasi mencoba menulis log ke folder `C:\Program Files\` di Windows tanpa hak administrator, atau menimpa file backup yang di-set read-only.

**c) `IsADirectoryError` — path yang dituju adalah direktori, bukan file**

Terjadi ketika `open()` diberikan path direktori tanpa nama file.

```python
open("data/", "r")
# IsADirectoryError: [Errno 21] Is a directory: 'data/'
```
Skenario: variabel path terisi hanya nama folder karena konkatenasi path keliru (misalnya `path = "data/" + "/"` lalu `open(path, "r")`), atau konfigurasi pengguna berisi lokasi folder padahal program mengharapkan lokasi file.

**d) `UnicodeDecodeError` — encoding file tidak sesuai**

Terjadi ketika isi file di-decode dengan encoding yang salah, misalnya file tersimpan dalam UTF-16 atau encoding legacy tetapi dibuka dengan `encoding="utf-8"`.

```python
open("data_utf16.csv", "r", encoding="utf-8").read()
# UnicodeDecodeError: 'utf-8' codec can't decode byte 0xff in position 0
```
Skenario: file ekspor dari sistem lama (Windows-1252/UTF-16) dibaca oleh sistem baru yang mengasumsikan UTF-8; data multibahasa dengan karakter non-ASCII di-decode dengan encoding default yang berbeda antar platform.

Selain keempat di atas, dua exception lain yang sering muncul pada file processing adalah:

**e) `OSError`** — error sistem operasi umum (disk penuh saat menulis, path terlalu panjang, nama file invalid). `FileNotFoundError`, `PermissionError`, dan `IsADirectoryError` sebenarnya adalah subclass dari `OSError`.

**f) `json.JSONDecodeError`** — format JSON tidak valid; terjadi ketika `json.loads()`/`json.load()` menerima string/file JSON yang malformed (misalnya file terpotong karena penulisan sebelumnya gagal, atau file dikorupsi). Contoh: `json.loads("{nama: 'Andi'}")` gagal karena key tidak dibungkus tanda kutip ganda.

---

### 8. Keuntungan `pathlib` dibandingkan `os.path`

`pathlib` (Python ≥ 3.4) menangani path sebagai **objek `Path`** dengan metode dan properti bawaan, sedangkan `os.path` adalah kumpulan **fungsi berbasis string**. Keuntungan utamanya:

1. **Portabilitas otomatis**: `Path` menggunakan separator yang benar untuk setiap sistem operasi (`\` di Windows, `/` di Linux/macOS), sehingga tidak perlu hardcoding separator. `os.path.join()` juga portable, tetapi sisa operasi masih berbasis string manual.
2. **API berorientasi objek yang lebih bersih dan readable**: penggabungan path cukup dengan operator `/` — `Path("data") / "operasional" / "mahasiswa.csv"` — jauh lebih alami daripada `os.path.join("data", "operasional", "mahasiswa.csv")` yang berulang-ulang.
3. **Operasi umum menjadi properti/metode satu baris**, tidak perlu fungsi terpisah per kebutuhan:

| Kebutuhan | `os.path` (legacy) | `pathlib` (modern) |
|-----------|--------------------|--------------------|
| Gabung path | `os.path.join(data_dir, "mahasiswa.csv")` | `data_dir / "mahasiswa.csv"` |
| Cek keberadaan | `os.path.exists(p)` | `p.exists()` |
| Nama file | `os.path.basename(p)` | `p.name` |
| Nama direktori | `os.path.dirname(p)` | `p.parent` |
| Ekstensi | `os.path.splitext(p)[1]` | `p.suffix` |
| Nama tanpa ekstensi | `os.path.splitext(os.path.basename(p))[0]` | `p.stem` |
| Buat direktori | `os.makedirs(d, exist_ok=True)` | `d.mkdir(parents=True, exist_ok=True)` |
| Cari file pola tertentu | `glob.glob(str(p / "*.csv"))` | `p.glob("*.csv")` |
| Baca/tulis teks | `open()` + `read()`/`write()` | `p.read_text()` / `p.write_text()` |

4. **Metode baca-tulis langsung** (`read_text()`, `write_text()`, `read_bytes()`, `write_bytes()`) menyederhanakan operasi file sederhana tanpa membuka-tutup file manual.
5. **Iterasi direktori elegan**: `for f in data_dir.glob("*.csv"):` langsung menghasilkan objek `Path` yang bisa dipakai untuk `open()`.

Contoh perbandingan:

```python
# os.path (legacy) — verbose dan berbasis string
import os
data_dir = os.path.join("data", "operasional")
file_path = os.path.join(data_dir, "mahasiswa.csv")
if os.path.exists(file_path):
    nama = os.path.basename(file_path)

# pathlib (modern) — ringkas dan berbasis objek
from pathlib import Path
data_dir = Path("data") / "operasional"
file_path = data_dir / "mahasiswa.csv"
if file_path.exists():
    print(file_path.name, file_path.stem, file_path.suffix)
data_dir.mkdir(parents=True, exist_ok=True)
for csv_file in data_dir.glob("*.csv"):
    print(f"Memproses: {csv_file.name}")
```

Untuk proyek baru, `pathlib` sangat direkomendasikan; `os.path` tetap berfungsi dan sering ditemui di kode lama (legacy), jadi programmer perlu menguasai keduanya.

---

### 9. Pentingnya spesifikasi encoding eksplisit (`encoding='utf-8'`) dan risiko bergantung pada encoding default

**Mengapa penting:**

Encoding menentukan bagaimana karakter dikonversi menjadi byte dalam representasi biner file. Jika program menulis dengan encoding A dan membaca (atau dibaca oleh sistem lain) dengan encoding B yang berbeda, terjadi ketidakcocokan: karakter rusak (**mojibake**, misalnya `Ã©` untuk `é`) atau program crash dengan `UnicodeDecodeError`.

Python **tidak menjamin** encoding yang sama di semua platform: jika parameter `encoding` tidak diberikan, Python memakai **encoding default sistem (locale)** — `UTF-8` di Linux/macOS modern, tetapi di Windows dapat menjadi `cp1252` atau `cp65001` tergantung versi dan locale. Kode yang bekerja sempurna di mesin developer Linux bisa rusak saat dijalankan di server Windows produksi.

**Risiko bergantung pada encoding default sistem:**

1. **Perilaku berbeda antar platform**: file yang ditulis di Windows (`cp1252`) berisi karakter non-ASCII yang tidak valid di UTF-8; saat dibaca di Linux (UTF-8) muncul `UnicodeDecodeError`, atau sebaliknya menghasilkan mojibake.
2. **Data rusak secara diam-diam (silent corruption)**: beberapa encoding menerima hampir semua byte sehingga decode "berhasil" tetapi hasilnya salah — karakter berubah menjadi simbol aneh tanpa error. Data korup ini merambat ke sistem lain sebelum terdeteksi.
3. **`UnicodeDecodeError` di tengah pemrosesan**: file data besar gagal dibaca di posisi karakter non-ASCII tertentu, menghentikan proses batch yang sudah berjalan lama.
4. **Reproducibility sulit**: bug encoding sering hanya muncul di environment tertentu (misalnya hanya di server produksi Windows), karena environment development berbeda locale.

**Best practice:**

```python
# SALAH — bergantung pada encoding default sistem (berbeda antar OS!)
with open("data.txt", "r") as f:
    konten = f.read()

# BENAR — selalu tentukan encoding secara eksplisit
with open("data.txt", "r", encoding="utf-8") as f:
    konten = f.read()

with open("output.txt", "w", encoding="utf-8") as f:
    f.write("Data Sistem Informasi\n")

# Untuk file legacy yang mungkin korup: errors="replace" agar proses berlanjut
with open("data_legacy.txt", "r", encoding="utf-8", errors="replace") as f:
    konten = f.read()
```

Dengan `encoding="utf-8"` di semua operasi file (dan `ensure_ascii=False` untuk JSON), data tetap konsisten dan portable di Windows, Linux, maupun macOS. Opsi parameter `errors` mengatur perilaku ketika ada byte yang tidak bisa di-decode: `strict` (default, raise error), `replace` (ganti dengan `\uFFFD`), `ignore` (lewati), dan `backslashreplace` (ganti dengan escape sequence Python).

---

### 10. Prinsip fail-fast dalam validasi data saat deserialisasi

**Definisi:** *Fail-fast* adalah prinsip untuk **mendeteksi dan melaporkan error sesegera mungkin** — pada titik paling awal di mana data masuk ke program — alih-alih membiarkan data invalid diproses lebih lanjut dan gagal di lokasi yang jauh dari penyebabnya. Dalam konteks deserialisasi: validasi struktur dan tipe data dilakukan **saat data dibaca dari file** (entry point), sebelum data digunakan oleh logika bisnis apa pun.

Bentuk validasi fail-fast saat deserialisasi:

1. **Validasi keberadaan key wajib**: pastikan semua key yang dibutuhkan logika bisnis ada (misalnya `nim`, `nama`, `ipk`, `prodi`).
2. **Validasi tipe data**: pastikan nilai berada pada tipe yang benar (IPK angka, NIM string 5 karakter, dst.).
3. **Validasi rentang/nilai**: pastikan nilai masuk akal (`0 <= IPK <= 4`, jumlah stok tidak negatif).
4. **Laporkan dengan pesan kontekstual**: sebutkan record ke berapa dan key apa yang invalid, sehingga perbaikan cepat.

```python
def validasi_data_mahasiswa(data):
    """Validasi struktur dan tipe data mahasiswa."""
    required_keys = ["nim", "nama", "ipk", "prodi"]
    for key in required_keys:
        if key not in data:
            raise ValueError(f"Key wajib '{key}' tidak ditemukan")
    if not isinstance(data["nim"], str) or len(data["nim"]) != 5:
        raise ValueError("NIM harus berupa string 5 karakter")
    if not isinstance(data["ipk"], (int, float)) or not (0 <= data["ipk"] <= 4):
        raise ValueError("IPK harus berupa angka antara 0 dan 4")
    return True

def baca_data_aman(path_file):
    """Membaca dan memvalidasi data JSON."""
    try:
        with open(path_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, list):
            for i, record in enumerate(data):
                try:
                    validasi_data_mahasiswa(record)
                except ValueError as e:
                    print(f"Record #{i+1} tidak valid: {e}")
                    continue        # lewati record rusak, proses lanjut
        return data
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Error membaca file: {e}")
        return []
```

**Bagaimana fail-fast mencegah *silent failure* dalam Sistem Informasi:**

- **Tanpa fail-fast**, data invalid (misalnya IPK berupa string `"3,75"` karena format Eropa, atau record kehilangan key `prodi` karena diedit manual) lolos dari pembacaan file, merambat ke fungsi perhitungan, dan menyebabkan dampak yang jauh dari sumbernya: laporan IPK salah, agregasi menghasilkan `NaN`, atau crash di modul pelaporan tiga hari kemudian. Dalam kasus terburuk, tidak ada error sama sekali — angka laporan hanya **salah secara diam-diam** (*silent failure*), dan keputusan bisnis diambil berdasarkan data yang korup. Mencari akar masalah menjadi sulit karena lokasi kegagalan jauh dari lokasi penyebab.
- **Dengan fail-fast**, data invalid **ditolak di pintu masuk**: error muncul tepat di titik deserialisasi dengan pesan yang jelas ("Record #7 tidak valid: IPK harus berupa angka antara 0 dan 4"), sehingga:
  1. **Data invalid tidak pernah merambat** ke logika bisnis dan laporan;
  2. **Debugging cepat** karena pesan error menunjuk langsung ke record dan field bermasalah;
  3. **Integritas data operasional terjaga** — laporan, agregasi, dan keputusan hanya dibangun dari data yang sudah tervalidasi;
  4. **Respons sistem deterministik**: record rusak dapat dilewati dengan pencatatan (continue) atau menghentikan proses secara eksplisit, sesuai kebijakan, tetapi tidak pernah diproses seolah-olah valid.

Karena itu prinsip fail-fast menyatakan: **validasi pada saat deserialisasi (entry point) lebih efektif daripada validasi yang tersebar di seluruh logika bisnis.**

---

## B. Soal Praktik

Kode program jawaban untuk 6 soal praktik tersedia di folder `praktik/` dengan rincian:

| No | File | Deskripsi |
|----|------|-----------|
| 1 | `praktik/praktik_1_rata_gaji.py` | Membaca CSV data karyawan (NIP, Nama, Jabatan, Gaji) dan menghitung rata-rata gaji per jabatan dengan `csv.DictReader` |
| 2 | `praktik/praktik_2_konfigurasi_json.py` | Membaca, memodifikasi, dan menyimpan kembali konfigurasi JSON dengan error handling `FileNotFoundError` dan `json.JSONDecodeError` |
| 3 | `praktik/praktik_3_convert_csv_json.py` | Fungsi `convert_csv_to_json()`: header CSV sebagai key, baris data sebagai list of dictionary |
| 4 | `praktik/praktik_4_logging.py` | Sistem logging sederhana `[timestamp] [LEVEL] pesan` dengan rotasi file log harian berdasarkan tanggal |
| 5 | `praktik/praktik_5_gabung_csv.py` | Menggabungkan dua file CSV (data mahasiswa + data nilai) berdasarkan NIM, simpan ke JSON, dengan validasi dan error handling lengkap |
| 6 | `praktik/praktik_6_file_manager.py` | Kelas `FileManager` dengan `read_csv()`, `write_csv()`, `read_json()`, `write_json()`, `backup()`, `restore()` menggunakan pathlib dan best practices |

Semua program sudah diuji dan dapat dijalankan langsung dengan `python praktik/praktik_N_*.py`. Setiap program membuat file data contohnya sendiri jika belum ada, sehingga langsung berjalan tanpa persiapan tambahan.
