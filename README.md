# JPy - JSON Processor

JPy is a lightweight command-line JSON processor written in Python. It allows you to read, access, modify, filter, and manipulate JSON data directly from your terminal.

Developed by: 
# Bebey Raksabayha
Bogor, West Java, Indonesia.

---

Features

- Read JSON files.
- Access object keys and nested data.
- Access array elements using indexes.
- Project values from arrays.
- Select multiple object keys.
- Delete objects by key and value.
- Remove duplicate objects.
- Update or add object keys.
- Append new objects to arrays.
- Replace existing values.
- Combine multiple operations using pipelines.
- Automatically save modified JSON files.

---

Requirements

- Python 3
- Git
- AndroidIDE or Termux (for Android users)

---

# Installation

Clone the repository:
```bash
git clone https://github.com/Bey297/jpy.git
```
Enter the project directory:

cd jpy

Run the installer:

sh install.sh

After installation, jpy can be used from any directory.

Check the installation:

jpy --help

---

# Usage

Basic syntax:

jpy FILE [QUERY]

Example:

jpy films.json

Display help:

jpy --help

---

# Supported Functions

1. READ

Read the entire JSON file.

jpy films.json

2. ACCESS

Access object keys.

jpy films.json '.data'
jpy films.json '.data.judul'

3. ARRAY

Access array elements using indexes.

jpy films.json '.[0]'
jpy films.json '.[0].judul'

4. PROJECTION

Extract a key from every object in an array.

jpy films.json '.[].judul'
jpy films.json '.[].tahun'

5. MULTIPLE KEY

Select multiple keys from objects.

jpy films.json '{judul,url,tahun}'

6. DELETE

Delete objects based on key and value.

jpy films.json 'del(judul=="Vibe")'

jpy films.json 'del(url=="link123")'

7. UNIQUE

Remove duplicate objects based on a specific key.

The first occurrence is preserved.

jpy films.json 'unique(judul)'

jpy films.json 'unique(url)'

8. UPDATE

Modify or add object keys.

jpy films.json 'update({"judul":"Film Baru"})'

jpy films.json 'update({"tahun":2027})'

9. APPEND

Add a new object to an array.

jpy films.json 'append({"judul":"Film Baru","tahun":2027})'

10. REPLACE

Replace an existing value using its key and old value.

jpy films.json 'replace(judul,"Vibe","Vibe 2")'

jpy films.json 'replace(tahun,"2025","2027")'

11. PIPELINE

Combine multiple operations using the pipe operator "|".

jpy films.json 'unique(judul) | {judul,url}'

jpy films.json 'del(judul=="Vibe") | unique(url)'

jpy films.json '.[0] | {judul,tahun}'

---

Automatic Saving

jpy automatically saves changes to the original JSON file when using modification functions.

Operation| Behavior
READ| Display data
ACCESS| Display data
ARRAY| Display data
PROJECTION| Display data
MULTIPLE KEY| Display data
DELETE| Save changes
UNIQUE| Save changes
UPDATE| Save changes
APPEND| Save changes
REPLACE| Save changes

Warning: Modification operations overwrite the original JSON file. Always create a backup before processing important data.

---

Uninstallation

Run:

sh uninstall.sh

This removes the installed JPy program and its launcher.

---

Limitations

JPy is a lightweight JSON processor inspired by jq. It does not support all jq syntax and features.

---

# Author

Bebey Raksabayha

Bogor, West Java, Indonesia.

---

License

MIT License (if you choose to release this project under the MIT License).
