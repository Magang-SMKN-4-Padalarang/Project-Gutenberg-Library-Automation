
"""
Project Gutenberg Library Automation
Mengambil katalog buku dan metadata dari Gutendex API.
"""

import requests

API_URL = "https://gutendex.com/books/"

HEADERS = {
    "User-Agent": "ProjectGutenbergLibraryAutomation/1.0"
}


def get_books(search=None, page=1):
    """Mengambil daftar buku dari katalog Gutendex."""

    params = {"page": page}

    if search:
        params["search"] = search

    response = requests.get(
        API_URL,
        params=params,
        headers=HEADERS,
        timeout=30,
    )

    response.raise_for_status()

    return response.json()


def show_books(search=None, limit=10):
    """Menampilkan buku beserta metadata kategorinya."""

    data = get_books(search=search)

    print("\n=== PROJECT GUTENBERG BOOKS ===")
    print(f"Total hasil katalog: {data['count']}\n")

    for book in data["results"][:limit]:

        authors = ", ".join(
            author["name"]
            for author in book.get("authors", [])
        )

        languages = ", ".join(book.get("languages", []))

        print(f"ID       : {book['id']}")
        print(f"Judul    : {book['title']}")
        print(f"Penulis  : {authors or 'Tidak diketahui'}")
        print(f"Bahasa   : {languages or 'Tidak diketahui'}")

        print("\nKategori:")

        categories = book.get("bookshelves", [])

        if categories:
            for category in categories:
                print(f"  - {category}")
        else:
            print("  - Tidak tersedia")

        print("\nSubjek:")

        subjects = book.get("subjects", [])

        if subjects:
            for subject in subjects:
                print(f"  - {subject}")
        else:
            print("  - Tidak tersedia")

        print(f"\nJumlah unduhan: {book.get('download_count', 0)}")

        print("\nFormat tersedia:")

        formats = book.get("formats", {})

        for file_type, url in formats.items():
            print(f"  - {file_type}: {url}")

        print("-" * 70)


def main():
    """Program utama."""

    try:
        show_books(limit=10)

    except requests.exceptions.RequestException as error:
        print(f"\nGagal mengambil data katalog: {error}")


if __name__ == "__main__":
    main()
