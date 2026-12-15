import re


def normalize_phone(raw: str) -> str:
    """Normalize a phone number to +<digits>. 9 digits are treated as a local Uzbek number."""
    digits = re.sub(r"\D", "", raw or "")
    if len(digits) == 9:
        return "+998" + digits
    if 10 <= len(digits) <= 15:
        return "+" + digits
    raise ValueError("Telefon raqami noto'g'ri")
