REGIONS: list[tuple[str, str, str]] = [
    ("andijon", "Andijon", "Андижан"),
    ("buxoro", "Buxoro", "Бухара"),
    ("fargona", "Farg'ona", "Фергана"),
    ("jizzax", "Jizzax", "Джизак"),
    ("xorazm", "Xorazm", "Хорезм"),
    ("namangan", "Namangan", "Наманган"),
    ("toshkent", "Toshkent", "Ташкент"),
    ("navoiy", "Navoiy", "Навои"),
    ("qashqadaryo", "Qashqadaryo", "Кашкадарья"),
    ("qoraqalpogiston", "Qoraqalpog'iston Respublikasi", "Республика Каракалпакстан"),
    ("samarqand", "Samarqand", "Самарканд"),
    ("sirdaryo", "Sirdaryo", "Сырдарья"),
    ("surxondaryo", "Surxondaryo", "Сурхандарья"),
]

REGION_CHOICES = [(code, uz) for code, uz, _ in REGIONS]
_BY_CODE = {code: (uz, ru) for code, uz, ru in REGIONS}
EN: dict[str, str] = {
    'andijon': 'Andijan',
    'buxoro': 'Bukhara',
    'fargona': 'Fergana',
    'jizzax': 'Jizzakh',
    'xorazm': 'Khorezm',
    'namangan': 'Namangan',
    'toshkent': 'Tashkent',
    'navoiy': 'Navoi',
    'qashqadaryo': 'Kashkadarya',
    'qoraqalpogiston': 'Republic of Karakalpakstan',
    'samarqand': 'Samarkand',
    'sirdaryo': 'Syrdarya',
    'surxondaryo': 'Surkhandarya',
}


def region_label(code: str, lang: str) -> str:
    uz, ru = _BY_CODE.get(code, (code, code))
    if lang == "en":
        return EN.get(code, uz)
    return ru if lang == "ru" else uz
