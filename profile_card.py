"""Generate Expressive Profile-compatible cards without changing the original."""
import base64
import math
import re
from functools import lru_cache
from urllib.request import urlopen
from html import escape

@lru_cache(maxsize=1)
def profile_font():
    # Извлекаем только WOFF2, без посторонних стилей и разметки.
    for name in ("stack-dark", "about-dark"):
        try:
            url = f"https://raw.githubusercontent.com/clustix/clustix/main/assets/{name}.svg"
            with urlopen(url, timeout=10) as response:
                svg = response.read(2000000).decode("utf-8")
            fonts = re.findall(r"data:font/woff2;base64,([a-zA-Z0-9+/=]+)", svg)
            for data in fonts:
                if base64.b64decode(data, validate=True).startswith(b"wOF2"):
                    return "@font-face{font-family:G;src:url(data:font/woff2;base64," + data + ") format('woff2');font-weight:100 900;}"
        except (OSError, ValueError) as exc:
            print(f"Profile font: {exc}")
    print("::warning::Profile font unavailable, using system fallback")
    return ""

def badge():
    points = []
    for i in range(120):
        a = i * math.pi / 60
        r = 18.6 + 1.4 * math.cos(10*a)
        points.append(f"{48+r*math.cos(a):.2f},{46+r*math.sin(a):.2f}")
    return " ".join(points)

from pathlib import Path
from colors import image_to_base64

THEMES = {
    "dark":  dict(bg="#1b1b1e", panel="#292a2c", text="#e4e2e5",
                  muted="#b3b8c8", chip="#444956", accent="#bccaef", onaccent="#26324b"),
    "light": dict(bg="#f5f3f6", panel="#eae7ea", text="#1b1b1e",
                  muted="#5d6270", chip="#dbdff0", accent="#475574", onaccent="#ffffff"),
}

def short(value, n):
    value = str(value or "")
    return escape(value if len(value) <= n else value[:n-1] + "…")

def render(artist, title, cover_b64, playing, theme):
    c = THEMES[theme]
    status = "Now playing" if playing else ("Last played" if title else "Not playing")
    artist_text = short(artist, 55)
    title_text = short(title or "No track available", 48)
    cover = (
        f'<image href="{escape(cover_b64, quote=True)}" x="44" y="102" width="96" height="96" '
        'clip-path="url(#cover)" preserveAspectRatio="xMidYMid slice"/>'
        if cover_b64 else
        f'<rect x="44" y="102" width="96" height="96" rx="20" fill="{c["chip"]}"/>'
        f'<path d="M85 163V129l30-7v32a8 8 0 1 1-5-7v-14l-20 5v25a8 8 0 1 1-5-7z" fill="{c["accent"]}"/>'
    )
    bars = "".join(
        f'<rect class="bar b{i}" x="{x}" y="{y}" width="5" height="{h}" rx="2.5" fill="{c["accent"]}"/>'
        for i,(x,y,h) in enumerate([(746,143,14),(756,135,30),(767,140,20),(777,133,34)])
    ) if playing else f'<path d="M757 136l20 14-20 14z" fill="{c["muted"]}"/>'
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="840" height="228" viewBox="0 0 840 228" role="img" aria-label="{escape(status, quote=True)}: {title_text} — {artist_text}">
<title>{status}: {title_text} — {artist_text}</title>
<defs>
  <clipPath id="cover"><rect x="44" y="102" width="96" height="96" rx="20"/></clipPath>
  <clipPath id="track"><rect x="160" y="102" width="550" height="96"/></clipPath>
</defs>
<style>
  {profile_font()}
  text {{ font-family: G, system-ui, -apple-system, "Segoe UI", sans-serif; }}
  .bar {{transform-box: fill-box; transform-origin: center; animation: equalize 1.1s ease-in-out infinite alternate;}}
  .b1 {{animation-delay: -.35s;}} .b2 {{animation-delay: -.7s;}} .b3 {{animation-delay: -.15s;}}
  @keyframes equalize {{from {{transform:scaleY(.38)}} to {{transform:scaleY(1)}}}}
  @media (prefers-reduced-motion: reduce) {{.bar {{animation:none}}}}
</style>
<rect width="840" height="228" rx="32" fill="{c["bg"]}"/>
<polygon points="{badge()}" fill="{c["chip"]}"/>
<path d="M43 54V36l13-3v17a4 4 0 1 1-3-4V38l-7 2v14a4 4 0 1 1-3-4z" fill="{c["accent"]}"/>
<text x="82" y="54" font-size="24" font-weight="600" fill="{c["text"]}">Music</text>
<rect x="28" y="86" width="784" height="128" rx="16" fill="{c["panel"]}"/>
{cover}
<g clip-path="url(#track)">
<text x="160" y="121" font-size="15" font-weight="600" fill="{c["accent"]}">{status}</text>
<text x="160" y="155" font-size="23" font-weight="600" fill="{c["text"]}">{title_text}</text>
<text x="160" y="182" font-size="17" font-weight="500" fill="{c["muted"]}">{artist_text}</text>
</g>
<circle cx="764" cy="150" r="32" fill="{c["chip"]}"/>
{bars}
</svg>'''

def generate_profile_cards(artist, title, cover_url, is_now_playing=True):
    cover_b64 = image_to_base64(cover_url) if cover_url else None
    for theme in THEMES:
        Path(f"music-card-{theme}.svg").write_text(
            render(artist, title, cover_b64, is_now_playing, theme), encoding="utf-8"
        )
