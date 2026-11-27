"""Cross-platform font loading.

The drawing engines used to hardcode Linux DejaVu paths, so on Windows/macOS
every ImageFont.truetype() lookup missed and Pillow silently fell back to its
tiny built-in bitmap font -- captions came out microscopic, and vm/cover.py
crashed outright.

Resolution order:
  1. fonts bundled with this project (assets/fonts/) -- identical output everywhere
  2. common system font paths / names for Linux, Windows and macOS
  3. Pillow's built-in font, but scaled up so text is at least legible

Set VM_FONT_BOLD / VM_FONT_REGULAR / VM_FONT_MONO to a .ttf path to override.
"""
import os, sys
from PIL import ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BUNDLED = os.path.join(ROOT, "assets", "fonts")

# Bare filenames work too: Pillow searches the platform font directories
# (C:\Windows\Fonts on Windows, /System/Library/Fonts on macOS).
_CANDIDATES = {
    "bold": [
        os.environ.get("VM_FONT_BOLD"),
        os.path.join(BUNDLED, "DejaVuSans-Bold.ttf"),
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        "C:/Windows/Fonts/seguisb.ttf",
        "C:/Windows/Fonts/verdanab.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/Library/Fonts/Arial Bold.ttf",
        "DejaVuSans-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf", "Helvetica.ttc",
    ],
    "regular": [
        os.environ.get("VM_FONT_REGULAR"),
        os.path.join(BUNDLED, "DejaVuSans.ttf"),
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/TTF/DejaVuSans.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
        "/System/Library/Fonts/Supplemental/Arial.ttf",
        "/Library/Fonts/Arial.ttf",
        "DejaVuSans.ttf", "arial.ttf", "Arial.ttf", "Helvetica.ttc",
    ],
    "mono": [
        os.environ.get("VM_FONT_MONO"),
        os.path.join(BUNDLED, "DejaVuSansMono-Bold.ttf"),
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf",
        "/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf",
        "C:/Windows/Fonts/consolab.ttf",
        "C:/Windows/Fonts/couri.ttf",
        "/System/Library/Fonts/Menlo.ttc",
        "DejaVuSansMono-Bold.ttf", "consolab.ttf", "Menlo.ttc",
    ],
}

_resolved = {}
_warned = set()


def _resolve(kind):
    """Return a usable .ttf path for `kind`, or None if nothing was found."""
    if kind in _resolved:
        return _resolved[kind]
    for path in _CANDIDATES[kind]:
        if not path:
            continue
        try:
            ImageFont.truetype(path, 12)   # the only reliable existence test
        except Exception:
            continue
        _resolved[kind] = path
        return path
    _resolved[kind] = None
    return None


_cache = {}


def get(size, kind="bold"):
    """A TrueType font of `size` px. `kind` is 'bold' | 'regular' | 'mono'."""
    size = max(1, int(size))
    key = (kind, size)
    if key in _cache:
        return _cache[key]
    path = _resolve(kind)
    if path:
        f = ImageFont.truetype(path, size)
    else:
        if kind not in _warned:
            _warned.add(kind)
            print(f"[fonts] WARNING: no '{kind}' TrueType font found - text will "
                  f"look wrong. Put a .ttf in {BUNDLED} or set VM_FONT_BOLD.",
                  file=sys.stderr)
        f = _fallback(size)
    _cache[key] = f
    return f


def _fallback(size):
    """Pillow's built-in font, scaled as close to `size` as the version allows."""
    try:                                  # Pillow >= 9.2 can scale the default font
        return ImageFont.load_default(size)
    except TypeError:
        return ImageFont.load_default()


def check(verbose=True):
    """Report which font files are in use. Returns True if all three resolved."""
    ok = True
    for kind in ("bold", "regular", "mono"):
        p = _resolve(kind)
        if verbose:
            print(f"      font[{kind:8}] -> {p or 'NOT FOUND (using fallback)'}")
        ok = ok and bool(p)
    return ok


if __name__ == "__main__":
    check()
