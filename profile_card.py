
    
  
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
