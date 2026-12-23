
"""
Project Gutenberg Library Automation
Mengambil seluruh katalog dan menghitung jumlah buku
berdasarkan kategori Project Gutenberg.
"""

import json
import os
import time
from collections import Counter

import requests

API_URL = "https://gutendex.com/books/"

HEADERS = {
    "User-Agent": "ProjectGutenbergLibraryAutomation/1.0"
}

PROGRESS_FILE = "category_progress.json"
OUTPUT_FILE = "rekap_kategori.txt"

MAX_RETRIES = 5
REQUEST_DELAY = 0.3
TIMEOUT = 90


def get_session():
    """Membuat session HTTP."""

    session = requests.Session()
    session.headers.update(HEADERS)

    return session


def get_books(session, url):
    """Mengambil data katalog dengan retry otomatis."""

    for attempt in range(1, MAX_RETRIES + 1):

        try:
            response = session.get(
                url,
                timeout=TIMEOUT
            )

            response.raise_for_status()

            return response.json()

        except requests.exceptions.RequestException as error:

            print(
                f"\nKoneksi gagal ({attempt}/{MAX_RETRIES}): {error}"
            )

            if attempt == MAX_RETRIES:
                raise

            wait_time = attempt * 5

            print(f"Mencoba kembali dalam {wait_time} detik...")
            time.sleep(wait_time)


def load_progress():
    """Membaca progres sebelumnya."""

    if not os.path.exists(PROGRESS_FILE):
        return None

    try:
        with open(PROGRESS_FILE, "r", encoding="utf-8") as file:
            progress = json.load(file)

        print("Progres sebelumnya ditemukan.")
        print(f"Melanjutkan dari halaman {progress['next_page']}...")

        return progress

    except (json.JSONDecodeError, KeyError):
        print("File progres tidak valid. Memulai dari awal.")
        return None


def save_progress(page, total_books, category_counts, next_url):
    """Menyimpan progres pengambilan katalog."""

    progress = {
        "next_page": page + 1,
        "total_books": total_books,
        "category_counts": dict(category_counts),
        "next_url": next_url,
    }

    temporary_file = PROGRESS_FILE + ".tmp"

    with open(temporary_file, "w", encoding="utf-8") as file:
        json.dump(
            progress,
            file,
            ensure_ascii=False,
            indent=2
        )

    os.replace(temporary_file, PROGRESS_FILE)


def collect_category_summary():
    """Mengambil seluruh halaman dan menghitung kategori."""

    session = get_session()
    progress = load_progress()

    if progress:
        total_books = progress["total_books"]
        category_counts = Counter(progress["category_counts"])
        page = progress["next_page"]
        next_url = progress["next_url"]

    else:
        total_books = 0
        category_counts = Counter()
        page = 1
        next_url = API_URL

    print("\nMengambil seluruh katalog Project Gutenberg...")
    print("Mohon tunggu sampai proses selesai.\n")

    while next_url:

        data = get_books(session, next_url)
        books = data.get("results", [])

        for book in books:

            total_books += 1

            categories = set(book.get("bookshelves", []))

            for category in categories:
                category_counts[category] += 1

        next_url = data.get("next")

        save_progress(
            page,
            total_books,
            category_counts,
            next_url
        )

        print(
            f"Halaman {page} selesai | "
            f"Total buku: {total_books:,} | "
            f"Total kategori: {len(category_counts):,}"
        )

        page += 1

        if next_url:
            time.sleep(REQUEST_DELAY)

    session.close()

    return total_books, category_counts


def save_category_summary(total_books, category_counts):
    """Menampilkan dan menyimpan seluruh rekap kategori."""

    lines = []

    lines.append("=" * 75)
    lines.append("REKAP KATEGORI PROJECT GUTENBERG")
    lines.append("=" * 75)

    lines.append(f"Total buku katalog : {total_books:,}")
    lines.append(f"Total kategori     : {len(category_counts):,}")
    lines.append("")
    lines.append("DAFTAR KATEGORI DAN JUMLAH BUKU")
    lines.append("-" * 75)

    for number, (category, count) in enumerate(
        sorted(
            category_counts.items(),
            key=lambda item: item[0].lower()
        ),
        start=1
    ):
        lines.append(
            f"{number:>3}. {category:<55} : {count:,} buku"
        )

    lines.append("-" * 75)
    lines.append(
        "Catatan: Satu buku dapat masuk ke lebih dari satu kategori."
    )

    result = "\n".join(lines)

    # Tampilkan hasil di terminal
    print("\n" + result)

    # Simpan hasil ke file TXT
    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        file.write(result)

    print(f"\nRekap berhasil disimpan ke: {OUTPUT_FILE}")


def main():
    """Program utama."""

    try:
        total_books, category_counts = collect_category_summary()

        save_category_summary(
            total_books,
            category_counts
        )

        if os.path.exists(PROGRESS_FILE):
            os.remove(PROGRESS_FILE)

        print("\nSELESAI! Seluruh katalog berhasil diproses.")

    except requests.exceptions.RequestException as error:
        print(f"\nGagal mengambil katalog: {error}")
        print("Progres terakhir tetap tersimpan.")
        print("Jalankan kembali program untuk melanjutkan.")

    except KeyboardInterrupt:
        print("\nProses dihentikan.")
        print("Progres terakhir tetap tersimpan.")


if __name__ == "__main__":
    main()
