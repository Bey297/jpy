import sys
import json
import re

# =========================
# MEMISAHKAN PIPELINE
# =========================

def pisah_pipeline(query):
    bagian = []
    teks = ""
    kedalaman = 0
    kutip = None
    escape = False

    for char in query:
        if escape:
            teks += char
            escape = False
            continue

        if char == "\\" and kutip:
            teks += char
            escape = True
            continue

        if char in ('"', "'"):
            if kutip == char:
                kutip = None
            elif kutip is None:
                kutip = char

        elif kutip is None:
            if char in "({[":
                kedalaman += 1
            elif char in ")}]":
                kedalaman -= 1
            elif char == "|" and kedalaman == 0:
                bagian.append(teks.strip())
                teks = ""
                continue

        teks += char

    if teks.strip():
        bagian.append(teks.strip())

    return bagian


# =========================
# MEMISAHKAN ARGUMEN
# =========================

def pisah_argumen(isi):
    bagian = []
    teks = ""
    kedalaman = 0
    kutip = None
    escape = False

    for char in isi:
        if escape:
            teks += char
            escape = False
            continue

        if char == "\\" and kutip:
            teks += char
            escape = True
            continue

        if char in ('"', "'"):
            if kutip == char:
                kutip = None
            elif kutip is None:
                kutip = char

        elif kutip is None:
            if char in "({[":
                kedalaman += 1
            elif char in ")}]":
                kedalaman -= 1
            elif char == "," and kedalaman == 0:
                bagian.append(teks.strip())
                teks = ""
                continue

        teks += char

    bagian.append(teks.strip())

    return bagian


# =========================
# AKSES OBJECT DAN ARRAY
# =========================

def akses_data(data, query):
    hasil = data

    if query == ".":
        return hasil

    pola = r'\.([a-zA-Z0-9_-]+)|\[(\d*)\]'
    bagian = re.findall(pola, query)

    if not bagian:
        raise ValueError("Query tidak valid")

    for key, index in bagian:

        if key:
            if isinstance(hasil, list):
                hasil = [
                    item[key]
                    for item in hasil
                    if isinstance(item, dict) and key in item
                ]

            elif isinstance(hasil, dict):
                if key not in hasil:
                    raise KeyError(f"Key '{key}' tidak ditemukan")

                hasil = hasil[key]

            else:
                raise TypeError(
                    f"Tidak bisa mengakses key '{key}'"
                )

        elif index == "":
            if not isinstance(hasil, list):
                raise TypeError("Data bukan array")

        else:
            if isinstance(hasil, list):
                posisi = int(index)

                try:
                    hasil = hasil[posisi]
                except IndexError:
                    raise IndexError(
                        f"Index [{posisi}] tidak ditemukan"
                    )

            else:
                raise TypeError("Data bukan array")

    return hasil


# =========================
# MENGHAPUS DATA
# =========================

def hapus_data(data, query):
    pola = r'del\((\w+)==(["\'])(.*?)\2\)'
    cocok = re.fullmatch(pola, query)

    if not cocok:
        raise ValueError("Format del() tidak valid")

    key, _, nilai = cocok.groups()

    if isinstance(data, list):
        return [
            item for item in data
            if not (
                isinstance(item, dict)
                and str(item.get(key)) == nilai
            )
        ]

    elif isinstance(data, dict):
        if str(data.get(key)) == nilai:
            return {}

        return data

    raise TypeError(
        "Data harus berupa object atau array"
    )


# =========================
# MENGHAPUS DUPLIKAT
# =========================

def unique_data(data, key):
    if not isinstance(data, list):
        raise TypeError("Data harus berupa array")

    hasil = []
    ditemukan = set()

    for item in data:
        if not isinstance(item, dict):
            continue

        nilai = json.dumps(
            item.get(key),
            sort_keys=True,
            ensure_ascii=False
        )

        if nilai not in ditemukan:
            ditemukan.add(nilai)
            hasil.append(item)

    return hasil


# =========================
# MENGAMBIL BEBERAPA KEY
# =========================

def pilih_key(data, query):
    keys = [
        key.strip()
        for key in query[1:-1].split(",")
    ]

    if not keys or any(not key for key in keys):
        raise ValueError("Daftar key tidak valid")

    def ambil(item):
        if not isinstance(item, dict):
            raise TypeError("Data bukan object")

        hasil = {}

        for key in keys:
            if key not in item:
                raise KeyError(
                    f"Key '{key}' tidak ditemukan"
                )

            hasil[key] = item[key]

        return hasil

    if isinstance(data, list):
        return [ambil(item) for item in data]

    return ambil(data)


# =========================
# MENGUBAH NILAI
# =========================

def update_data(data, query):
    isi = query[7:-1]
    perubahan = json.loads(isi)

    if not isinstance(perubahan, dict):
        raise TypeError(
            "Update harus berupa object JSON"
        )

    if isinstance(data, dict):
        data.update(perubahan)

    elif isinstance(data, list):
        for item in data:
            if isinstance(item, dict):
                item.update(perubahan)

    else:
        raise TypeError(
            "Data harus berupa object atau array"
        )

    return data


# =========================
# MENAMBAHKAN DATA
# =========================

def append_data(data, query):
    isi = query[7:-1]
    tambahan = json.loads(isi)

    if not isinstance(data, list):
        raise TypeError(
            "Append hanya mendukung array"
        )

    if not isinstance(tambahan, dict):
        raise TypeError(
            "Data tambahan harus berupa object"
        )

    data.append(tambahan)

    return data


# =========================
# MENGGANTI NILAI
# =========================

def replace_data(data, query):
    if not query.startswith("replace(") or not query.endswith(")"):
        raise ValueError("Format replace tidak valid")

    isi = query[8:-1]
    bagian = pisah_argumen(isi)

    if len(bagian) != 3:
        raise ValueError(
            "Replace membutuhkan 3 argumen"
        )

    key = bagian[0]

    try:
        nilai_lama = json.loads(bagian[1])
        nilai_baru = json.loads(bagian[2])

    except json.JSONDecodeError:
        raise ValueError(
            "Nilai replace harus menggunakan JSON string"
        )

    def ganti(item):
        if isinstance(item, dict):
            if item.get(key) == nilai_lama:
                item[key] = nilai_baru

        return item

    if isinstance(data, dict):
        ganti(data)

    elif isinstance(data, list):
        for item in data:
            ganti(item)

    else:
        raise TypeError(
            "Data harus berupa object atau array"
        )

    return data


# =========================
# MEMPROSES SATU QUERY
# =========================

def proses(data, query):

    if query.startswith("del("):
        return hapus_data(data, query)

    elif query.startswith("unique(") and query.endswith(")"):
        key = query[7:-1].strip()

        if not key:
            raise ValueError(
                "Key unique tidak boleh kosong"
            )

        return unique_data(data, key)

    elif query.startswith("update(") and query.endswith(")"):
        return update_data(data, query)

    elif query.startswith("append(") and query.endswith(")"):
        return append_data(data, query)

    elif query.startswith("replace("):
        return replace_data(data, query)

    elif query.startswith("{") and query.endswith("}"):
        return pilih_key(data, query)

    else:
        return akses_data(data, query)


# =========================
# MENJALANKAN PIPELINE
# =========================

def jalankan(data, query):
    bagian = pisah_pipeline(query)

    if not bagian:
        raise ValueError("Query kosong")

    hasil = data

    for operasi in bagian:
        hasil = proses(hasil, operasi)

    return hasil


# =========================
# MEMERIKSA MANIPULASI
# =========================

def cek_perubahan(query):
    fungsi = (
        "del(",
        "unique(",
        "update(",
        "append(",
        "replace("
    )

    bagian = pisah_pipeline(query)

    return any(
        operasi.startswith(fungsi)
        for operasi in bagian
    )


# =========================
# MEMBACA DAN MENYIMPAN
# =========================

def baca_json(file, query):

    try:
        with open(file, "r", encoding="utf-8") as f:
            data = json.load(f)

        hasil = jalankan(data, query)

        teks = json.dumps(
            hasil,
            indent=4,
            ensure_ascii=False
        )

        if cek_perubahan(query):
            with open(file, "w", encoding="utf-8") as f:
                f.write(teks + "\n")

            print(f"Berhasil menyimpan perubahan: {file}")

        else:
            print(teks)

    except FileNotFoundError:
        print("Error: File tidak ditemukan!")

    except json.JSONDecodeError as e:
        print("Error: Format JSON tidak valid:", e)

    except (KeyError, TypeError, ValueError, IndexError) as e:
        print("Error:", e)

    except OSError as e:
        print("Error file:", e)


# =========================
# HELP
# =========================

def tampilkan_help():

    print("""
JPy - JSON Processor
==================================
== Tools ini di kembangkan oleh ==
==       Bebey Raksabayha       ==
==       Bogor Indonesia        ==
==       Jawa Barat 1674        ==
==================================

PENGGUNAAN:
    jpy FILE [QUERY]

ARGUMEN:
    FILE
        Lokasi file JSON.
    QUERY
        Perintah untuk memproses JSON.
        Default: .

OPTIONS:
    -h, --help
        Menampilkan bantuan JPy.

DAFTAR FUNGSI:
==============

1. READ
   Membaca seluruh isi JSON.
       jpy films.json
       jpy films.json '.'

2. ACCESS
   Mengakses object berdasarkan key.
       jpy films.json '.data'
       jpy films.json '.data.judul'

3. ARRAY
   Mengakses array berdasarkan indeks.
       jpy films.json '.[0]'
       jpy films.json '.[0].judul'

4. PROJECTION
   Mengambil key dari setiap object.
       jpy films.json '.[].judul'
       jpy films.json '.[].tahun'

5. MULTIPLE KEY
   Mengambil beberapa key.
       jpy films.json '{judul,url,tahun}'

6. DELETE
   Menghapus object berdasarkan nilai key.
       jpy films.json 'del(judul=="Vibe")'
       jpy films.json 'del(url=="link123")'

7. UNIQUE
   Menghapus data duplikat berdasarkan key.
       jpy films.json 'unique(judul)'
       jpy films.json 'unique(url)'

8. UPDATE
   Mengubah atau menambahkan key.
       jpy films.json 'update({"judul":"Film Baru"})'
       jpy films.json 'update({"tahun":2027})'

9. APPEND
   Menambahkan object baru ke array.
       jpy films.json 'append({"judul":"Film Baru","tahun":2027})'

10. REPLACE
    Mengganti nilai berdasarkan key dan nilai lama.
        jpy films.json 'replace(judul,"Vibe","Vibe 2")'
        jpy films.json 'replace(tahun,"2025","2027")'

11. PIPELINE
    Menggabungkan beberapa fungsi menggunakan |.
        jpy films.json 'unique(judul) | {judul,url}'
        jpy films.json 'del(judul=="Vibe") | unique(url)'
        jpy films.json '.[0] | {judul,tahun}'

CATATAN:
========
- Gunakan tanda kutip pada QUERY.
- Nama key mengikuti isi file JSON.
- Indeks array dimulai dari 0.
- Pipeline diproses dari kiri ke kanan.
- Manipulasi data otomatis menyimpan ke file asli.
- Query pembacaan hanya menampilkan hasil.
- Belum semua sintaks jq didukung.
""")


# =========================
# PROGRAM UTAMA
# =========================

def main():

    args = sys.argv[1:]

    if not args or "-h" in args or "--help" in args:
        tampilkan_help()
        return

    file = args[0]

    if len(args) > 1:
        query = " ".join(args[1:])
    else:
        query = "."

    baca_json(file, query)


if __name__ == "__main__":
    main()
