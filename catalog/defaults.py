"""Default colour and short label for products without a picture (drawn jar)."""
import hashlib
import re

# From the approved prototype (/mnt/project-files/frontend/nekton-prototip.html, const P), keyed by import key.
PROTOTYPE: dict[str, tuple[str, str]] = {
    "babybird": ("#E8A33D", "BB"),
    "b-komplex": ("#C0392B", "B"),
    "biotin": ("#2A7AB8", "Bi"),
    "calcium": ("#7B8794", "Ca"),
    "msa": ("#3E9E57", "MSA"),
    "algae-duo": ("#1F8A7A", "AD"),
    "s": ("#D9432A", "S"),
    "fly": ("#4A63C9", "F"),
    "e": ("#C9A227", "E"),
    "pollen-power": ("#E08E1B", "PP"),
    "pre-vital+": ("#8E5BB5", "PV"),
    "biotic": ("#2E9BB0", "Bt"),
    "booster": ("#E2572C", "Bo"),
    "breedstar": ("#B83C7A", "BS"),
    "electrolyte": ("#3BA3D9", "El"),
    "q": ("#5D7A2E", "Q"),
    "r": ("#C8102E", "R"),
    "calcium plus": ("#6F8FA3", "C+"),
}

PALETTE = [p[0] for p in PROTOTYPE.values()]


def _words(name: str) -> list[str]:
    words = [w for w in re.split(r"[\s\-–]+", name or "") if w]
    return [w for w in words if w.lower() != "nekton"] or words


def default_label(name: str) -> str:
    words = [w for w in _words(name) if re.match(r"\w", w)]
    if not words:
        return "N"
    if len(words) == 1:
        w = words[0]
        if w.isupper() and len(w) <= 3:
            return w
        return (w[0].upper() + w[1:2].lower()) if len(w) > 1 else w.upper()
    return "".join(w[0].upper() for w in words[:3])


def default_color(name: str) -> str:
    digest = hashlib.md5((name or "").strip().lower().encode()).digest()
    return PALETTE[digest[0] % len(PALETTE)]


def defaults_for(import_key: str | None, name: str) -> tuple[str, str]:
    if import_key and import_key in PROTOTYPE:
        return PROTOTYPE[import_key]
    return default_color(name), default_label(name)
