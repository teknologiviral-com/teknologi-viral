#!/usr/bin/env python3
"""
buat-banner.py — Pembuat banner.png (1280x440) untuk repo promosi GitHub Teknologi Viral.

Desain: kolase 6 cover artikel (grid 3x2) sebagai latar, overlay gradasi gelap,
logo TV + teks besar "TEKNOLOGI VIRAL" + slogan + pil domain di tengah.
Dibangun pada skala 2x (2560x880) lalu diperkecil agar teks tajam.

Jalankan:  python3 buat-banner.py
Keluaran:  banner.png di folder yang sama dengan skrip ini.
"""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageFont

BASE = Path(__file__).resolve().parent
ROOT = BASE.parent  # folder teknologiviral-seo/

# ---------- Sumber gambar ----------
# Kolase: baris 1 lalu baris 2 (urut kiri -> kanan). Crop bias ke atas agar
# pill logo "TEKNOLOGI VIRAL" di kiri-bawah tiap cover tidak ikut tampil.
TILES = [
    ROOT / "artikel-batch-1/covers/refresh-rate-layar-hp.jpg",                    # gaming warna-warni
    ROOT / "artikel-batch-1/covers/apa-itu-ai-agent.jpg",                         # kantor + laptop AI
    BASE / "assets/gta-vi-rilis.jpg",                                             # logo GTA VI (gelap)
    ROOT / "artikel-batch-1/covers/cara-menghapus-akun-instagram-permanen.jpg",   # ponsel moody
    BASE / "assets/bitcoin-rebound.jpg",                                          # bitcoin emas
    ROOT / "artikel-batch-2/covers/cara-memulihkan-akun-google-yang-ditangguhkan.jpg",  # ponsel terkunci
]
LOGO = ROOT / "backup-2026-11-30/assets/logo-tv-black.png"

FONT_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"

# ---------- Kanvas ----------
S = 2                       # skala supersample
W, H = 1280 * S, 440 * S    # 2560 x 880
COLS, ROWS = 3, 2
BLUE = (37, 99, 235)        # biru merek (garis aksen pada lockup resmi)
WHITE = (255, 255, 255)
SOFT = (232, 236, 244)


def cover_tile(src_path: Path, tw: int, th: int) -> Image.Image:
    """Potong cover 1200x600 menjadi tile rasio tw:th, bias ke bagian atas
    (menghindari pill logo di kiri bawah), lalu resize ke ukuran tile."""
    im = Image.open(src_path).convert("RGB")
    ratio = tw / th
    # Kotak crop: tinggi dibatasi 495px dari atas (pill mulai ~y=500),
    # lebar mengikuti rasio tile.
    ch = 495
    cw = int(ch * ratio)
    x0 = (im.width - cw) // 2
    tile = im.crop((x0, 5, x0 + cw, 5 + ch))
    tile = tile.resize((tw, th), Image.LANCZOS)
    return ImageEnhance.Brightness(tile).enhance(0.94)


def tracked_width(draw: ImageDraw.ImageDraw, text: str, font, tracking: int) -> float:
    w = sum(draw.textlength(ch, font=font) for ch in text)
    return w + tracking * (len(text) - 1)


def draw_tracked(draw, cx, y, text, font, fill, tracking):
    """Gambar teks di tengah (cx) dengan jarak antarhuruf (tracking)."""
    total = tracked_width(draw, text, font, tracking)
    x = cx - total / 2
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + tracking
    return total


def main() -> None:
    canvas = Image.new("RGB", (W, H), (10, 10, 14))

    # ----- Kolase latar -----
    tile_w = W // COLS
    tile_h = H // ROWS
    for i, path in enumerate(TILES):
        r, c = divmod(i, COLS)
        x = c * tile_w
        y = r * tile_h
        w = tile_w if c < COLS - 1 else W - x
        canvas.paste(cover_tile(path, w, tile_h), (x, y))

    # ----- Overlay gelap -----
    # 1) Penggelapan merata
    canvas = Image.blend(canvas, Image.new("RGB", (W, H), (0, 0, 0)), 0.38)
    # 2) Gradasi vertikal: lebih gelap di pita tengah tempat teks berada
    grad = Image.new("L", (1, H))
    for yy in range(H):
        d = abs(yy - H / 2) / (H / 2)          # 0 di tengah, 1 di tepi
        grad.putpixel((0, yy), int(150 * (1 - d) ** 1.6))
    grad = grad.resize((W, H))
    canvas = Image.composite(Image.new("RGB", (W, H), (0, 0, 0)), canvas, grad)
    # 3) Panel lembut di belakang blok teks
    panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pd = ImageDraw.Draw(panel)
    pd.rounded_rectangle([W // 2 - 790, 78, W // 2 + 790, H - 62], radius=56, fill=(0, 0, 0, 74))
    panel = panel.filter(ImageFilter.GaussianBlur(28))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), panel)

    draw = ImageDraw.Draw(canvas)
    cx = W // 2

    # ----- Logo -----
    logo_size = 172
    logo = Image.open(LOGO).convert("RGB").resize((logo_size, logo_size), Image.LANCZOS)
    lx, ly = cx - logo_size // 2, 104
    draw.rounded_rectangle([lx - 5, ly - 5, lx + logo_size + 5, ly + logo_size + 5],
                           radius=30, outline=(255, 255, 255, 150), width=3)
    canvas.paste(logo, (lx, ly))
    draw = ImageDraw.Draw(canvas)

    # ----- Judul -----
    title = "TEKNOLOGI VIRAL"
    size = 216
    while size > 40:
        font = ImageFont.truetype(FONT_BOLD, size)
        if tracked_width(draw, title, font, 10) <= 2260:
            break
        size -= 6
    draw_tracked(draw, cx, 306, title, font, WHITE, 10)

    # ----- Garis aksen biru -----
    lw = 380
    draw.rounded_rectangle([cx - lw // 2, 306 + size + 34, cx + lw // 2, 306 + size + 46],
                           radius=6, fill=BLUE + (255,))

    # ----- Slogan -----
    slogan = "Mengabarkan Teknologi yang Mengubah Dunia"
    fslogan = ImageFont.truetype(FONT_REG, 63)
    sw = draw.textlength(slogan, font=fslogan)
    draw.text((cx - sw / 2, 306 + size + 66), slogan, font=fslogan, fill=SOFT)

    # ----- Pil domain -----
    dom = "www.teknologiviral.com"
    fdom = ImageFont.truetype(FONT_BOLD, 45)
    dw = draw.textlength(dom, font=fdom)
    pw, ph = dw + 92, 84
    px, py = cx - pw / 2, H - 168
    draw.rounded_rectangle([px, py, px + pw, py + ph], radius=ph // 2, fill=BLUE + (255,))
    draw.text((cx - dw / 2, py + (ph - 52) / 2), dom, font=fdom, fill=WHITE)

    # ----- Simpan -----
    out = canvas.convert("RGB").resize((1280, 440), Image.LANCZOS)
    out_path = BASE / "banner.png"
    out.save(out_path, optimize=True)
    print(f"OK -> {out_path}  ({out.size[0]}x{out.size[1]}, {out_path.stat().st_size/1024:.0f} KB)")


if __name__ == "__main__":
    main()
