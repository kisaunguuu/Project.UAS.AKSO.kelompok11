"""Modul tugas proyek SO. Fungsi di file ini di-import oleh process worker."""
import hashlib
import random
import urllib.request


# ================= W1: unduh satu file =================
def unduh(i, port):
    """Unduh file ke-i dari server lokal, kembalikan hash SHA-256 isinya."""
    with urllib.request.urlopen(f"http://127.0.0.1:{port}/file/{i}", timeout=60) as resp:
        data = resp.read()
    return hashlib.sha256(data).hexdigest()


# ================= W2: olah satu gambar =================
def buat_gambar(i, seed, sisi):
    """ Gambar RGB sintetis yang deterministik: list baris berisi tuple (r, g, b)."""
    rng = random.Random(seed * 100_003 + i)
    cx, cy = rng.randrange(sisi), rng.randrange(sisi)
    skala = 255 / sisi
    gambar = []
    for y in range(sisi):
        baris = []
        for x in range(sisi):
            v = max(0, 255 - int((abs(x - cx) + abs(y - cy)) * skala))
            baris.append(((v + rng.randrange(48)) % 256,
                          (v // 2 + rng.randrange(48)) % 256,
                          (255 - v + rng.randrange(48)) % 256))
        gambar.append(baris)
    return gambar


def grayscale(gambar):
    """[TODO] Ubah gambar RGB menjadi grayscale (list baris berisi int 0-255).

    return [
        [(299 * r + 587 * g + 114 *b) // 1000 for (r,g,b) in baris]
            for baris in gambar]


def operasi_tambahan(gray):
    """Blur rata-rata 3 kali 3."""
    tinggi = len(gray)
    lebar = len(gray[0]) if tinggi > 0 else 0
    hasil = []

    for y in range(tinggi):
        baris_baru = []
        for x in range(lebar):
            total = 0
            for dy in (-1, 0, 1):
                ny = max(0, min(tinggi - 1, y + dy))
                for dx in (-1, 0, 1):
                    nx = max(0, min(lebar - 1, x + dx))
                    total += gray[ny][nx]
            baris_baru.append(total // 9)
        hasil.append(baris_baru)

    return hasil  

def threshold(gray, ambang):
    """[TODO] Ubah setiap piksel menjadi 0 atau 255 berdasarkan ambang."""
   return [
        [255 if piksel >= ambang else 0 for piksel in baris]
        for baris in gray
    ]

def olah_gambar(i, seed, sisi, ambang):
    """[DISEDIAKAN] Pipeline lengkap W2. Mengembalikan hash hasil agar keluaran antarvarian bisa dibandingkan."""
    g = grayscale(buat_gambar(i, seed, sisi))
    g = operasi_tambahan(g)
    biner = threshold(g, ambang)
    return hashlib.sha256(bytes(v for baris in biner for v in baris)).hexdigest()
