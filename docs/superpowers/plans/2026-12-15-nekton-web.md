# Nekton.uz sotuv sayti — Amalga oshirish rejasi

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Nekton qush vitaminlari uchun bitta Django sayt quriladi: katalog, savat, promokod, buyurtma, admin panel; u kompyuterda, telefonda (PWA) va Telegram Mini App ichida bir xil ishlaydi, buyurtmalar Telegram guruhga tushadi.

**Architecture:** Bitta Django 5 loyihasi `nekton_web/`, sahifalar serverda chiziladi (Django shablonlar + Tailwind + HTMX/Alpine). Mahsulot bir marta yoziladi va guruhlarga ko'pga-ko'p bog'lanadi, narx turda (variantda). Xaridor Django `User` emas, alohida `Customer` modeli; kirish sessiya orqali (Telegram Login / Mini App initData). Admin panel — Django admin + `django-unfold` mavzusi.

**Tech Stack:** Python 3.11+, Django 5.x, PostgreSQL (psycopg 3), django-unfold, Pillow, openpyxl, requests, whitenoise, pytest + pytest-django, Tailwind standalone CLI (faqat build uchun), HTMX 2, Alpine.js 3.

**Spec:** TZ — "Nekton.uz sotuv sayti — Texnik topshiriq (TZ)" https://claude.ai/artifact/JJ5sXz5AShdyGvakJEr1mA (2026-12-15). Mavjud bot: `NektorUzbekiston_bot/` (aiogram 2), ma'lumotlar: `NektorUzbekiston_bot/data/EXEL/*.xlsx`.

## Global Constraints

- Kod `nekton_web/` papkasida, bot yonida; bot kodi o'zgartirilmaydi (faqat menu button Bot API orqali o'rnatiladi).
- Python 3.11+, Django 5.x, PostgreSQL. Testlarda SQLite ruxsat (`DATABASE_URL` env orqali).
- Barcha sirlar (bot tokeni, DB paroli, `SECRET_KEY`) faqat env o'zgaruvchilarda: `DJANGO_SECRET_KEY`, `DATABASE_URL`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_BOT_USERNAME`, `TELEGRAM_GROUP_ID`. Botning `data/config.py` dagi qiymatlar kodga ko'chirilmaydi.
- Tillar: `uz` (standart) va `ru`. Xaridor ko'radigan har bir matn ikkala tilda. Til cookie orqali saqlanadi (URL prefiksi yo'q, Mini App manzili o'zgarmasin).
- Narxlar AQSh dollarida, `Decimal(10,2)`, belgisi `$` (masalan `19 $`). Onlayn to'lov yo'q.
- Buyurtma holatlari: `new` Yangi / Новый, `confirmed` Tasdiqlandi / Подтверждён, `shipping` Yo'lda / В пути, `delivered` Yetkazildi / Доставлен, `cancelled` Bekor qilindi / Отменён.
- Manba: `site` Sayt, `telegram` Telegram (Mini App).
- Viloyatlar (13, botdagi tartibda): Andijon, Buxoro, Farg'ona, Jizzax, Xorazm, Namangan, Toshkent, Navoiy, Qashqadaryo, Qoraqalpog'iston Respublikasi, Samarqand, Sirdaryo, Surxondaryo.
- Promokod `NEKTONUZBEKISTAN10` — 10%.
- Kontaktlar (boshlang'ich): +998 99 880 64 46, @Nektonuzadminzakas.
- Savatdagi bitta qator soni: 1..99.
- Narx, chegirma va jami summa faqat serverda hisoblanadi; formadan kelgan narx ishlatilmaydi.
- HTTPS majburiy (prod), CSRF yoqilgan; Mini App initData imzosi serverda tekshiriladi.
- Rasmlar WebP: asosiy ≤1200px, kichik (thumb) ≤400px, sifat 82.
- Katalog sahifasi mobil internetda 3 soniyadan tez: bosh sahifa ≤ 6 ta SQL so'rov, rasmlar `loading="lazy"`, thumb ishlatiladi.

## Review Focus

1. **Promokod yozilishi:** `nektonuzbekistan10 ` (kichik harf, bo'sh joy) qabul qilinadi; `NEKTON` yoki bo'sh satr rad etiladi. Botda substring tekshiruvi bor edi (`in`), saytda aniq moslik bo'lsin. Test — Task 4.
2. **Savatdagi mahsulot o'zgarsa:** savatga qo'shilgandan keyin tur "mavjud emas" bo'lsa yoki narx o'zgarsa, checkout 500 bermaydi: mavjud bo'lmagan qator haqida xabar chiqadi, buyurtma joriy narx bilan tuziladi. Test — Task 11.
3. **Ikki marta bosish:** Mini App'da "Tasdiqlash" ikki marta bosilsa bitta buyurtma tuziladi (ikkinchi POST bo'sh savat bilan savatga qaytaradi). Test — Task 11.
4. **Telegram API ishlamasa:** buyurtma saqlanadi, xaridor muvaffaqiyat xabarini ko'radi, `telegram_notified=False`, admin "Guruhga qayta yuborish" amali bilan yuboradi. Test — Task 11 va Task 13.
5. **Excel importni qayta ishga tushirish:** ikkinchi marta yuklash hech narsa yaratmaydi (0 created), uz/ru fayllar qatorlari mos kelmasa xato ro'yxatda ko'rinadi va hech narsa saqlanmaydi. Test — Task 3.

---

## Fayl tuzilmasi

```
nekton_web/
  manage.py
  pyproject.toml              # pytest sozlamalari
  requirements.txt            # cPanel pip uchun
  passenger_wsgi.py
  config/settings.py, urls.py, wsgi.py
  core/        i18n.py (localized), regions.py, context_processors.py, templatetags/money.py
  catalog/     models.py, images.py, admin.py, views.py, urls.py, sitemaps.py, templates/catalog/
  importer/    excel.py, admin_views.py, management/commands/import_catalog.py, import_promos_clients.py
  customers/   models.py, phone.py, session.py, telegram_auth.py, views.py, urls.py, admin.py
  cart/        models.py, services.py, views.py, urls.py, templates/cart/
  orders/      models.py, pricing.py, services.py, telegram.py, forms.py, views.py, urls.py, admin.py, exports.py, stats.py
  pages/       models.py (SiteSettings), views.py, urls.py, admin.py
  templates/   base.html, partials/
  static/      css/app.css (build), js/htmx.min.js, js/alpine.min.js, js/tg.js, icons/, sw.js
  tailwind/    input.css, tailwind.config.js
  locale/ru/LC_MESSAGES/django.po
  tests/       har app uchun test_*.py, fixtures/ (kichik xlsx fayllar)
```

---

### Task 1: Loyiha poydevori

**Files:**
- Create: `nekton_web/manage.py`, `config/settings.py`, `config/urls.py`, `config/wsgi.py`, `pyproject.toml`, `requirements.txt`, `core/i18n.py`, `core/regions.py`, `tests/conftest.py`, `tests/test_core.py`

**Interfaces:**
- Produces: `core.i18n.localized(obj, field: str, lang: str | None = None) -> str` — `obj.<field>_<lang>` ni qaytaradi, ru bo'sh bo'lsa uz ga tushadi; `lang=None` bo'lsa `django.utils.translation.get_language()`.
- Produces: `core.regions.REGIONS: list[tuple[str, str, str]]` (code, uz, ru), `REGION_CHOICES` (code, uz label), `region_label(code: str, lang: str) -> str`.
- Produces: settings `LANGUAGES = [("uz", "O'zbekcha"), ("ru", "Русский")]`, `LANGUAGE_CODE = "uz"`, `TIME_ZONE = "Asia/Tashkent"`, `LocaleMiddleware`, `/health/` → `200 "ok"`.

- [ ] **Step 1: Write the failing tests** (`tests/test_core.py`)

```python
def test_health(client):
    assert client.get("/health/").content == b"ok"

def test_localized_falls_back_to_uz():
    obj = SimpleNamespace(name_uz="Stress", name_ru="")
    assert localized(obj, "name", "ru") == "Stress"
    obj.name_ru = "Стресс"
    assert localized(obj, "name", "ru") == "Стресс"

def test_regions():
    assert len(REGIONS) == 13
    assert region_label("toshkent", "ru") == "Ташкент"
```

- [ ] **Step 2:** Run `pytest tests/test_core.py -v` → FAIL (modullar yo'q).
- [ ] **Step 3:** Django loyihasini yarat. Settings: `DATABASE_URL` env (`dj-database-url`, standart `sqlite:///db.sqlite3`), `DEBUG` env, `ALLOWED_HOSTS` env, whitenoise, `MEDIA_ROOT=BASE_DIR/"media"`, `SESSION_COOKIE_AGE = 60*60*24*90`, prod'da `SECURE_SSL_REDIRECT`, `CSRF_TRUSTED_ORIGINS=["https://nekton.uz"]`. `requirements.txt`: Django>=5.1,<6, psycopg[binary], dj-database-url, django-unfold, Pillow, openpyxl, requests, whitenoise, pytest, pytest-django. Region kodlari: `andijon, buxoro, fargona, jizzax, xorazm, namangan, toshkent, navoiy, qashqadaryo, qoraqalpogiston, samarqand, sirdaryo, surxondaryo`.
- [ ] **Step 4:** Run `pytest -v` → PASS; `python manage.py check` → "no issues".
- [ ] **Step 5:** `git init` (agar yo'q bo'lsa), commit `"chore: django skeleton, i18n helpers, regions"`.

### Task 2: Katalog modellari va rasmlarni qayta ishlash

**Files:**
- Create: `catalog/models.py`, `catalog/images.py`, `tests/test_catalog_models.py`

**Interfaces:**
- Consumes: `localized` (Task 1).
- Produces:
  - `Category(name_uz, name_ru, slug unique, image ImageField null, position int=0, is_active bool=True)`; `Meta.ordering=["position", "id"]`; `Category.objects.visible()` → faol.
  - `Product(name_uz, name_ru, description_uz, description_ru, slug unique, import_key CharField unique null, is_active, categories M2M Category related_name="products", created_at)`; `min_price() -> Decimal | None` (faqat `is_available` turlar), `main_image() -> ProductImage | None` (`is_main`, bo'lmasa birinchisi). `Product.objects.visible()` → `is_active=True`.
  - `ProductVariant(product FK related_name="variants", size CharField(20), price_usd Decimal(10,2) >0, is_available=True, position=0)`; `unique_together(product, size)`; ordering `position, id`.
  - `ProductImage(product FK related_name="images", image, thumb, is_main=False, position=0)`; `save()` yangi rasmni WebP ga aylantiradi va `thumb` yaratadi; bitta mahsulotda faqat bitta `is_main` (yangisi True bo'lsa boshqalari False).
  - `catalog.images.to_webp(fp, max_side: int, quality: int = 82) -> ContentFile`.

- [ ] **Step 1: Write the failing tests**

```python
def test_min_price_ignores_unavailable(product_factory):
    p = product_factory(variants=[("30g", "7"), ("500g", "19", False)])
    assert p.min_price() == Decimal("7")

def test_product_in_two_categories(db):
    # bitta mahsulot ikki guruhda ko'rinadi (TZ qabul mezoni)
    a, b = Category.objects.create(...), Category.objects.create(...)
    p.categories.set([a, b])
    assert p in a.products.all() and p in b.products.all()

def test_image_converted_to_webp_and_resized(db, tmp_media, big_png):  # 3000x2000 png
    img = ProductImage.objects.create(product=p, image=big_png)
    assert img.image.name.endswith(".webp")
    assert max(Image.open(img.image).size) == 1200
    assert max(Image.open(img.thumb).size) == 400

def test_single_main_image(db, ...):
    i1 = ProductImage.objects.create(..., is_main=True)
    i2 = ProductImage.objects.create(..., is_main=True)
    i1.refresh_from_db(); assert not i1.is_main and p.main_image() == i2
```

- [ ] **Step 2:** `pytest tests/test_catalog_models.py -v` → FAIL.
- [ ] **Step 3:** Modellarni yoz, `makemigrations catalog`. `to_webp`: `Image.open → exif_transpose → convert("RGB") → thumbnail((max_side,max_side)) → save(format="WEBP", quality)`. Slug: `slugify(name_uz)`, takror bo'lsa `-2`, `-3`.
- [ ] **Step 4:** Testlar PASS.
- [ ] **Step 5:** Commit `"feat(catalog): models with many-to-many categories and webp images"`.

### Task 3: Excel'dan katalog importi

**Files:**
- Create: `importer/excel.py`, `importer/management/commands/import_catalog.py`, `tests/test_importer.py`, `tests/fixtures/tavarlar_uz.xlsx`, `tests/fixtures/tavarlar_ru.xlsx` (haqiqiy fayllardan 12 qatorlik kesim, "Calcium plus+" holatini ham o'z ichiga olsin)

**Interfaces:**
- Consumes: catalog modellari (Task 2).
- Produces:
  - `normalize_product_key(name: str) -> str`
  - `run_import(uz_file, ru_file, *, dry_run: bool) -> ImportReport`
  - `@dataclass ImportReport: categories_created: int, categories_updated: int, products_created: int, products_updated: int, variants_created: int, variants_updated: int, errors: list[str]`; `ok` property = `not errors`.

Fayl shakli (ikkala faylda bir xil, 1-qator sarlavha): A `Categoryasi` ("2 Stress"), B `Dori nomi` ("2.1 Nekton B-Komplex "), C `Turi` ("150g"), D `Dori haqida ma'lumot`, E `Narxi` (butun son, $). uz va ru fayl **qator raqami bo'yicha** juftlanadi.

Qoidalar (spec'dan va haqiqiy ma'lumotdan):
- Guruh: boshidagi raqam = `position`, qolgani nom (`"2 Stress"` → position 2, `name_uz="Stress"`); guruh kaliti = position.
- Mahsulot kaliti: boshidagi `\d+(\.\d+)*` raqamni olib tashla, bo'shliqlarni yig', kichik harf, boshidagi `"nekton "` ni olib tashla, so'ng `ALIASES = {"calcium plus+": "calcium plus"}` qo'lla. Natija: 18 ta mahsulot (TZ'dagi "19" ichida "Calcium plus+" va "Nekton Calcium Plus" bitta mahsulot — narx va turlari bir xil).
- Ko'rinadigan nom: raqamsiz, `"Nekton "` bilan boshlanadi (yo'q bo'lsa qo'shiladi), birinchi uchragan yozuv.
- Tur kaliti: (mahsulot, size). Bitta tur turli qatorlarda turli narx bilan kelsa → xato.
- uz/ru qatorlarida tur yoki narx mos kelmasa → `"Qator 217: uz/ru mos emas"` xatosi.
- Hech narsa o'chirilmaydi. Mavjud yozuv `import_key` bo'yicha yangilanadi.
- Hammasi `transaction.atomic()` ichida; `dry_run` yoki `errors` bo'lsa `transaction.set_rollback(True)`.

- [ ] **Step 1: Write the failing tests**

```python
def test_key_merges_duplicates():
    assert normalize_product_key("29.3 Calcium plus+") == normalize_product_key("23.3 Nekton Calcium Plus ")

def test_import_creates_merged_products(db, uz_xlsx, ru_xlsx):
    r = run_import(uz_xlsx, ru_xlsx, dry_run=False)
    assert r.ok and Product.objects.count() == <fixturedagi unikal mahsulotlar soni>
    msa = Product.objects.get(import_key="msa")
    assert msa.categories.count() == <fixturedagi MSA guruhlari soni>
    assert msa.name_ru and msa.description_ru

def test_dry_run_saves_nothing(db, uz_xlsx, ru_xlsx):
    r = run_import(uz_xlsx, ru_xlsx, dry_run=True)
    assert r.products_created > 0 and Product.objects.count() == 0

def test_second_run_is_idempotent(db, uz_xlsx, ru_xlsx):
    run_import(uz_xlsx, ru_xlsx, dry_run=False)
    r = run_import(uz_xlsx, ru_xlsx, dry_run=False)
    assert (r.products_created, r.variants_created, r.categories_created) == (0, 0, 0)

def test_misaligned_files_rollback(db, uz_xlsx, ru_xlsx_shifted):
    r = run_import(uz_xlsx, ru_xlsx_shifted, dry_run=False)
    assert not r.ok and Product.objects.count() == 0
```

- [ ] **Step 2:** `pytest tests/test_importer.py -v` → FAIL.
- [ ] **Step 3:** `excel.py` ni yoz; buyruq: `python manage.py import_catalog UZ.xlsx RU.xlsx [--dry-run]` hisobotni chiqaradi, xato bo'lsa exit code 1.
- [ ] **Step 4:** Testlar PASS. Qo'shimcha tekshiruv: `python manage.py import_catalog ../NektorUzbekiston_bot/data/EXEL/Tavarlar.xlsx ../NektorUzbekiston_bot/data/EXEL/Tavarlar_rus.xlsx --dry-run` → `categories_created=32, products_created=18, errors=[]`.
- [ ] **Step 5:** Commit `"feat(importer): excel catalog import with duplicate merge and dry run"`.

### Task 4: Mijoz, promokod va buyurtma modellari, narx hisobi

**Files:**
- Create: `customers/models.py`, `customers/phone.py`, `orders/models.py`, `orders/pricing.py`, `importer/management/commands/import_promos_clients.py`, `tests/test_pricing.py`, `tests/test_phone.py`

**Interfaces:**
- Produces:
  - `Customer(full_name, phone CharField unique null, telegram_id BigInteger unique null, username, language CharField(2)="uz", created_at)`.
  - `normalize_phone(raw: str) -> str` → `"+998901234567"`; 9 raqam bo'lsa `+998` qo'shiladi; 10–15 raqam bo'lsa `+` qo'shiladi; boshqasi `ValueError`.
  - `PromoCode(code unique, percent 1..100, is_active=True, valid_until DateField null, used_count=0)`; `save()` kodni `strip().upper()` qiladi.
  - `find_promo(code: str, today: date) -> PromoCode | None` — `strip().upper()` dan keyin **aniq** moslik, faol va muddati o'tmagan.
  - `apply_discount(subtotal: Decimal, percent: int) -> Decimal` — `ROUND_HALF_UP`, 2 xona.
  - `Order(customer FK null, full_name, phone, region choices, address, lat/lon Decimal(9,6) null, comment, promo_code, discount_percent=0, subtotal_usd, total_usd, status="new", source="site", admin_note, telegram_notified=False, created_at)`; `number` property → `f"{id:05d}"`.
  - `OrderItem(order FK related_name="items", variant FK null SET_NULL, product_name, size, quantity, price_usd)`; `line_total` property.
  - Buyruq `import_promos_clients PROMO.xlsx CLIENTS.xlsx`: promacod.xlsx (A kod, B foiz) va Clients.xlsx (B ism, C username, D telefon); telefon bo'yicha takrorlar birlashadi.

- [ ] **Step 1: Write the failing tests**

```python
@pytest.mark.parametrize("raw", ["NEKTONUZBEKISTAN10", " nektonuzbekistan10 "])
def test_promo_found(db, raw):
    PromoCode.objects.create(code="NEKTONUZBEKISTAN10", percent=10)
    assert find_promo(raw, date(2026, 12, 15)).percent == 10

@pytest.mark.parametrize("raw", ["", "NEKTON", "NEKTONUZBEKISTAN1", "XNEKTONUZBEKISTAN10"])
def test_promo_rejected(db, raw): ...  # None

def test_expired_and_inactive_rejected(db): ...

def test_apply_discount():
    assert apply_discount(Decimal("38"), 10) == Decimal("34.20")
    assert apply_discount(Decimal("0.05"), 50) == Decimal("0.03")

@pytest.mark.parametrize("raw,out", [("901234567", "+998901234567"), ("+998 (90) 123-45-67", "+998901234567"),
                                     ("998334030400", "+998334030400"), ("966541482945", "+966541482945")])
def test_normalize_phone(raw, out): ...

def test_normalize_phone_rejects_garbage():
    with pytest.raises(ValueError): normalize_phone("12345")
```

- [ ] **Step 2:** FAIL → **Step 3:** modellar, migratsiyalar, funksiyalar, buyruq → **Step 4:** PASS.
- [ ] **Step 5:** Commit `"feat(orders): customer, promo, order models and pricing"`.

### Task 5: Admin panel — katalog va promokodlar

**Files:**
- Create: `catalog/admin.py`, `orders/admin.py` (faqat PromoCode qismi), `config/settings.py` (UNFOLD sozlamalari), `tests/test_admin_catalog.py`

**Interfaces:**
- Consumes: Task 2, Task 4 modellari.
- Produces: admin URL'lar `/admin/catalog/product/` va h.k. Mahsulot admin amallari nomlari: `duplicate_products`, `hide_products`, `show_products`, `add_to_category` (oraliq forma bilan guruh tanlash).

Talablar (TZ 5.1, 5.2, 5.5): guruh ro'yxatida `position` `list_editable`, `is_active`, mahsulotlar soni (`annotate(Count)`); mahsulot ro'yxati: thumb, nomi, guruhlar, turlar soni, narx oralig'i, holati; qidiruv `name_uz, name_ru`; filtr `categories, is_active`; formada `filter_horizontal = ["categories"]`, `ProductVariant` va `ProductImage` tabular inline'lar. Duplicate: nom `" (nusxa)"`, yangi slug, turlar va guruhlar nusxalanadi, rasmlar yo'q, `is_active=False`, `import_key=None`. Promokod: kod, foiz, faol, muddat, `used_count` (readonly). Admin UI uzbek tilida (`verbose_name`lar).

- [ ] **Step 1: Write the failing tests** — `admin_client` bilan: ro'yxat sahifalari 200; `duplicate_products` amali yangi yashirin mahsulot va 2 turni yaratadi; `add_to_category` 2 mahsulotni tanlangan guruhga qo'shadi; mahsulot ro'yxati ≤ 8 SQL so'rov (`django_assert_max_num_queries(8)`).
- [ ] **Step 2:** FAIL → **Step 3:** admin klasslari → **Step 4:** PASS.
- [ ] **Step 5:** Commit `"feat(admin): catalog and promo admin"`.

### Task 6: Admin — Excel import sahifasi va eksport

**Files:**
- Create: `importer/admin_views.py`, `importer/templates/importer/import.html`, `catalog/exports.py`, `tests/test_admin_import.py`

**Interfaces:**
- Consumes: `run_import` (Task 3).
- Produces: `/admin/import/` (faqat `is_staff`), `catalog.exports.products_xlsx() -> bytes` (import bilan bir xil ustunlar: guruh, nomi, turi, ta'rif, narx; har (guruh, tur) bitta qator — ya'ni eksport qilingan faylni qayta import qilsa 0 created).

Oqim: 1) ikki fayl yuklanadi → `run_import(dry_run=True)` → "nima o'zgaradi" jadvali va xatolar; fayllar `MEDIA_ROOT/imports/<uuid>/` ga saqlanadi. 2) "Tasdiqlash" → shu fayllar bilan `dry_run=False`. Xato bo'lsa tasdiqlash tugmasi ko'rinmaydi.

- [ ] **Step 1: Write the failing tests** — staff bo'lmagan foydalanuvchi 302 login'ga; yuklash → sahifada "products_created" soni, bazada 0 mahsulot; tasdiqlash → mahsulotlar bor; `products_xlsx()` ni qayta `run_import` qilish → 0 created.
- [ ] **Step 2:** FAIL → **Step 3:** view + shablon, admin index'ga havola (UNFOLD sidebar) → **Step 4:** PASS.
- [ ] **Step 5:** Commit `"feat(admin): excel import with preview and product export"`.

### Task 7: Sayt qobig'i — layout, til, sozlamalar va ma'lumot sahifalari

**Files:**
- Create: `pages/models.py`, `pages/admin.py`, `pages/views.py`, `pages/urls.py`, `core/context_processors.py`, `core/templatetags/money.py`, `templates/base.html`, `templates/partials/header.html`, `templates/partials/bottom_nav.html`, `pages/templates/pages/{contact,dealers,about}.html`, `tailwind/input.css`, `tailwind/tailwind.config.js`, `static/js/{htmx.min.js,alpine.min.js}`, `locale/ru/LC_MESSAGES/django.po`, `tests/test_pages.py`

**Interfaces:**
- Produces:
  - `SiteSettings` (singleton, `pk=1`): `phone`, `telegram_username`, `dealers_text_uz/ru`, `about_text_uz/ru`, `banner_image`, `banner_text_uz/ru`, `banner_url`, `banner_active`, `telegram_group_id`; `SiteSettings.load() -> SiteSettings` (yo'q bo'lsa Global Constraints'dagi kontaktlar bilan yaratadi).
  - Context processor `site_context` → `settings_obj`, `cart_count` (Task 9 gacha 0), `current_customer` (Task 10 gacha None).
  - Template filter `{{ value|usd }}` → `"19 $"`, `"34.20 $"` (butun bo'lsa kasrsiz).
  - URL nomlari: `pages:contact` `/contact/`, `pages:dealers` `/dealers/`, `pages:about` `/about/`; Django `set_language` → `/i18n/setlang/`.
  - `base.html` bloklari: `title`, `meta_description`, `content`, `extra_head`; header: logo, qidiruv (`/search/?q=`), til tugmasi, savat belgisi + son; mobil (<768px) pastki panel: Katalog, Savat, Buyurtmalarim, Profil.

- [ ] **Step 1: Write the failing tests** — `/contact/` da "+998 99 880 64 46" va `tg://` yoki `https://t.me/Nektonuzadminzakas` havolasi; `set_language` ga `ru` POST qilingach `/contact/` ruscha sarlavha ("Контакты"); `usd` filtri: `Decimal("19.00")` → `"19 $"`, `Decimal("34.2")` → `"34.20 $"`.
- [ ] **Step 2:** FAIL → **Step 3:** Tailwind build: `tailwindcss -i tailwind/input.css -o static/css/app.css --minify` (standalone binary, faqat dev mashinada; `app.css` commit qilinadi). Ranglar Telegram mavzusi o'zgaruvchilaridan foydalansin (`--tg-theme-bg-color` va h.k., fallback oq/yashil). `django.po` ga barcha UI matnlarining ruscha tarjimasi, `compilemessages`.
- [ ] **Step 4:** PASS.
- [ ] **Step 5:** Commit `"feat(site): base layout, language switch, info pages"`.

### Task 8: Katalog sahifalari, qidiruv va SEO

**Files:**
- Create: `catalog/views.py`, `catalog/urls.py`, `catalog/sitemaps.py`, `catalog/templates/catalog/{home,category,product,search}.html`, `catalog/templates/catalog/_card.html`, `tests/test_catalog_views.py`

**Interfaces:**
- Consumes: Task 2 modellari, `localized`, `usd`.
- Produces: URL nomlari `catalog:home` `/`, `catalog:category` `/c/<slug>/`, `catalog:product` `/p/<slug>/`, `catalog:search` `/search/?q=`; `/sitemap.xml`. Mahsulot kartasi `_card.html` kontekst: `product` (prefetch qilingan `variants`, `images`). Mahsulot sahifasidagi forma `cart:add` ga `variant_id`, `quantity` yuboradi (Task 9).

Qoidalar: faqat faol guruhlar va faol mahsulotlar; turi bo'lmagan mahsulot ko'rinmaydi. Bosh sahifa: banner (faol bo'lsa), guruhlar tartibda, har biri ostida kartalar; kompyuterda chapda guruhlar ro'yxati. Karta: thumb (yo'q bo'lsa placeholder), nom, `"{min_price} $ dan"` / `"от {min_price} $"`, "Savatga" (mahsulot sahifasiga olib boradi, agar turi bitta bo'lsa to'g'ridan qo'shadi). Mahsulot sahifasi: galereya, nom, guruhlar, ta'rif, tur tugmalari (mavjud emas — o'chirilgan, "Mavjud emas"), tanlanganda narx Alpine bilan o'zgaradi, − / son / + (1..99). Qidiruv: `name_uz, name_ru, description_uz, description_ru` bo'yicha `icontains`, 2 belgidan kam bo'lsa bo'sh natija. `<title>` va `meta description` lokalizatsiya qilingan nom/ta'rifdan (160 belgi).

- [ ] **Step 1: Write the failing tests**

```python
def test_home_lists_product_under_each_category(client, catalog): ...  # 2 guruhli mahsulot 2 marta
def test_hidden_product_and_category_not_shown(client, catalog): ...
def test_home_query_count(client, catalog, django_assert_max_num_queries):
    with django_assert_max_num_queries(6): client.get("/")
def test_product_page_marks_unavailable_variant(client, catalog): ...  # "Mavjud emas", disabled
def test_search_ru(client, catalog):
    # fixture: MSA ning description_ru da "линьки" so'zi bor, uz ta'rifda yo'q
    client.cookies["django_language"] = "ru"; assert "Nekton MSA" in client.get("/search/?q=линьки").content.decode()
def test_search_short_query_empty(client, catalog): ...
def test_sitemap_has_products(client, catalog): ...
def test_inactive_product_404(client, catalog): ...
```

- [ ] **Step 2:** FAIL → **Step 3:** view'lar (`prefetch_related("variants", "images")`, `Prefetch` faqat faol mahsulotlar bilan) → **Step 4:** PASS.
- [ ] **Step 5:** Commit `"feat(catalog): storefront pages, search, sitemap"`.

### Task 9: Savat

**Files:**
- Create: `cart/models.py`, `cart/services.py`, `cart/views.py`, `cart/urls.py`, `cart/templates/cart/{cart.html,_lines.html,_badge.html}`, `tests/test_cart.py`
- Modify: `core/context_processors.py` (`cart_count`)

**Interfaces:**
- Consumes: `ProductVariant`, `Customer`.
- Produces:
  - `Cart(session_key CharField null unique, customer OneToOne null, updated_at)`, `CartItem(cart FK related_name="items", variant FK, quantity)`; `unique_together(cart, variant)`.
  - `get_cart(request, create: bool = False) -> Cart | None` — kirgan bo'lsa `customer` bo'yicha, aks holda `request.session.session_key` bo'yicha.
  - `add_item(cart, variant_id: int, quantity: int) -> CartItem` — mavjud qatorga qo'shadi, 99 bilan cheklaydi; tur `is_available=False` yoki mahsulot nofaol bo'lsa `CartError`.
  - `set_quantity(cart, item_id: int, quantity: int) -> None` — 0 → o'chiradi; 1..99.
  - `clear(cart) -> None`.
  - `@dataclass CartLine(item, product_name, size, quantity, price, line_total, available: bool)`; `@dataclass CartSummary(lines: list[CartLine], count: int, subtotal: Decimal, has_unavailable: bool)`; `summarize(cart) -> CartSummary` — joriy narxlar bilan; mavjud bo'lmagan qator `subtotal` ga kirmaydi.
  - `merge_carts(source: Cart, target: Cart) -> None` — sonlar qo'shiladi (≤99), `source` o'chiriladi.
  - URL'lar: `cart:detail` `/cart/`, `cart:add` POST `/cart/add/`, `cart:update` POST `/cart/item/<id>/`, `cart:clear` POST `/cart/clear/`. HTMX so'rovda `_lines.html` + `HX-Trigger: cartChanged` (header badge yangilanadi), oddiy so'rovda redirect.

- [ ] **Step 1: Write the failing tests** — guest qo'shadi va savat sessiyada qoladi; bir xil turni 2 marta qo'shish → bitta qator, son yig'indisi; 98+5 → 99; mavjud emas tur → 400 va xabar; `set_quantity(...,0)` o'chiradi; boshqa sessiyaning `item_id` si → 404; `summarize` mavjud emas qatorni `subtotal` dan chiqaradi; `merge_carts`; `cart_count` header'da.
- [ ] **Step 2:** FAIL → **Step 3:** → **Step 4:** PASS.
- [ ] **Step 5:** Commit `"feat(cart): session/customer cart with htmx updates"`.

### Task 10: Kirish — Telegram Login, Mini App initData, profil

**Files:**
- Create: `customers/telegram_auth.py`, `customers/session.py`, `customers/views.py`, `customers/urls.py`, `customers/templates/customers/{login,profile}.html`, `customers/admin.py` (keyin Task 13 to'ldiradi), `tests/test_telegram_auth.py`, `tests/test_login_flow.py`

**Interfaces:**
- Consumes: `Customer`, `normalize_phone`, `get_cart`, `merge_carts`.
- Produces:
  - `class InvalidTelegramData(Exception)`.
  - `verify_webapp_init_data(init_data: str, bot_token: str, max_age: int = 86400, now: int | None = None) -> dict` — Telegram WebApp algoritmi: `secret = HMAC_SHA256(key="WebAppData", msg=bot_token)`, `hash = HMAC_SHA256(secret, data_check_string)`, `hmac.compare_digest`; `auth_date` eskirgan bo'lsa xato; qaytaradi `user` dict (`id, first_name, last_name, username, language_code`).
  - `verify_login_widget(data: dict, bot_token: str, max_age: int = 86400, now: int | None = None) -> dict` — `secret = SHA256(bot_token)`.
  - `upsert_from_telegram(user: dict) -> Customer` — `telegram_id` bo'yicha; `full_name` bo'sh bo'lsa ism-familiyadan.
  - `get_current_customer(request) -> Customer | None`, `login_customer(request, customer) -> None` (sessiyaga `customer_id`, `cycle_key()`, guest savatini mijoz savatiga `merge_carts`, sessiyadagi `guest_order_ids` buyurtmalarini mijozga biriktiradi), `logout_customer(request) -> None`.
  - URL'lar: `customers:login` `/login/` (Telegram Login Widget, `data-auth-url` → `/auth/telegram/`), `customers:tg_widget` GET `/auth/telegram/`, `customers:tg_webapp` POST `/auth/webapp/` (body `init_data`, JSON `{"ok": true}`), `customers:logout` POST `/logout/`, `customers:profile` `/profile/` (ism, telefon, til tahrirlash; telefon `normalize_phone` orqali, band bo'lsa xato).
  - Mini App'da kirgan sessiya `request.session["source"] = "telegram"` belgilaydi (Task 11 buyurtma manbai uchun).

Eslatma: TZ "yoki telefon raqam bilan" kirishni ham aytadi. SMS tasdiqsiz telefon bilan kirish boshqa odamning buyurtmalarini ochib qo'yadi, shuning uchun bu rejada kirish faqat Telegram orqali; mehmon telefonni faqat buyurtma formasida yozadi va o'z buyurtmalarini sessiya orqali ko'radi. SMS (masalan Eskiz) bilan kirish — foydalanuvchi qaroriga qarab keyingi bosqich.

- [ ] **Step 1: Write the failing tests** — test ichida haqiqiy algoritm bilan imzolangan `init_data` yaratadigan helper; to'g'ri imzo → user; bitta belgi o'zgartirilgan hash → `InvalidTelegramData`; `auth_date` 2 kun oldin → xato; widget uchun ham shunday; `/auth/webapp/` yaroqli initData bilan → sessiyada mijoz, guest savati birlashgan; noto'g'ri initData → 403; profil telefoni `"90 123 45 67"` → `+998901234567`.
- [ ] **Step 2:** FAIL → **Step 3:** → **Step 4:** PASS.
- [ ] **Step 5:** Commit `"feat(customers): telegram login, mini app auth, profile"`.

### Task 11: Buyurtma berish (checkout) va Telegram guruhga xabar

**Files:**
- Create: `orders/forms.py`, `orders/services.py`, `orders/telegram.py`, `orders/views.py`, `orders/urls.py`, `orders/templates/orders/{checkout,_promo_result,success}.html`, `tests/test_checkout.py`, `tests/test_telegram_notify.py`

**Interfaces:**
- Consumes: `summarize`, `clear`, `get_cart`, `find_promo`, `apply_discount`, `normalize_phone`, `get_current_customer`, `SiteSettings.load`, `REGIONS`.
- Produces:
  - `CheckoutForm` maydonlari: `full_name` (2..100), `phone`, `promo_code` (ixtiyoriy), `region` (REGION_CHOICES), `address` (5..300), `lat`, `lon` (ixtiyoriy, ikkalasi birga), `comment` (≤500).
  - `class CheckoutError(Exception)`.
  - `place_order(*, cart: Cart, customer: Customer | None, data: dict, source: str) -> Order` — `transaction.atomic`, savatni `select_for_update`; savat bo'sh yoki `has_unavailable` → `CheckoutError`; narxlar DB'dan; promo yaroqsiz → `CheckoutError`; `OrderItem` larda o'sha paytdagi narx; `PromoCode.used_count = F("used_count") + 1`; mehmon bo'lsa telefon bo'yicha `Customer` topiladi yoki yaratiladi; savat tozalanadi; `transaction.on_commit(lambda: notify_new_order(order.id))`.
  - `format_order_message(order: Order) -> str` — HTML, botdagi format: `🙋🏻‍♂️Mijoz`, `📕Username`, `📲Nomer`, `⏱Vaqt` (Toshkent vaqti `HH:MM dd/mm/YYYY`), `📍Adress` (viloyat + manzil), har mahsulot `🛍{nom}   {tur}` / `Maxsulot soni` / `💵Narxi`, chegirma bo'lsa `Chegirma: {foiz} %`, oxirida `💵Umumiy summa`; qo'shimcha: `№{number}`, manba, izoh.
  - `notify_new_order(order_id: int) -> bool` — `sendMessage` (`parse_mode=HTML`), lat/lon bo'lsa `sendLocation`; `requests.post(timeout=5)`; muvaffaqiyatda `telegram_notified=True`; istisnolar log'ga yoziladi va `False`.
  - URL'lar: `orders:checkout` `/checkout/`, `orders:promo` POST `/checkout/promo/` (HTMX: chegirma va yangi summa yoki "Promokod topilmadi"), `orders:success` `/orders/<number>/done/`.
  - Muvaffaqiyat: "Buyurtmangiz qabul qilindi, operatorlarimiz siz bilan bog'lanishadi" + raqam; mehmon bo'lsa `request.session["guest_order_ids"]` ga qo'shiladi.

Checkout sahifasi: kirgan bo'lsa ism/telefon to'ldirilgan; "Joylashuvimni aniqlash" tugmasi (`navigator.geolocation`, Mini App'da `Telegram.WebApp.LocationManager` mavjud bo'lsa o'sha) yashirin `lat/lon` ga yozadi; xarita tanlash v1 da yo'q (TZ: ixtiyoriy). Yakuniy ko'rinish: mahsulotlar, chegirma, jami → "Buyurtmani tasdiqlash".

- [ ] **Step 1: Write the failing tests**

```python
def test_order_uses_current_db_price(client, cart_with_items):  # narx savatdan keyin o'zgardi
def test_promo_applied_and_counted(client, cart_with_items, promo10):  # 38 → total 34.20, used_count 1
def test_invalid_promo_blocks_order(client, cart_with_items): ...  # 0 ta buyurtma, forma xatosi
def test_unavailable_item_blocks_order_without_500(client, cart_with_items): ...  # 200, "Mavjud emas" xabari
def test_double_submit_creates_one_order(client, cart_with_items):
    client.post(url, data); r = client.post(url, data)
    assert Order.objects.count() == 1 and r.status_code == 302 and r.url == reverse("cart:detail")
def test_cart_cleared_after_order(...)
def test_guest_sees_success_and_order_in_session(...)
def test_telegram_failure_keeps_order(client, cart_with_items, requests_mock_raises):  # ConnectionError
    assert Order.objects.get().telegram_notified is False and response shows success
def test_message_format(order):
    text = format_order_message(order)
    assert "🛍Nekton MSA   500g" in text and "Chegirma: 10 %" in text and "34.20 $" in text
def test_location_sent_when_coords(order_with_coords, requests_mock): ...  # 2 ta POST: sendMessage, sendLocation
```

- [ ] **Step 2:** FAIL → **Step 3:** (testlarda `django_capture_on_commit_callbacks(execute=True)`) → **Step 4:** PASS.
- [ ] **Step 5:** Commit `"feat(orders): checkout, promo, telegram group notification"`.

### Task 12: Buyurtmalarim va qayta buyurtma

**Files:**
- Modify: `orders/views.py`, `orders/urls.py`
- Create: `orders/templates/orders/{list,detail}.html`, `tests/test_my_orders.py`

**Interfaces:**
- Consumes: `get_current_customer`, `add_item`, `get_cart`.
- Produces: `orders:list` `/orders/`, `orders:detail` `/orders/<number>/`, `orders:reorder` POST `/orders/<number>/reorder/`. Ko'rish huquqi: buyurtma joriy mijozniki yoki `id` sessiyadagi `guest_order_ids` da; aks holda 404.

Ro'yxat: raqam, sana, summa, holat (lokalizatsiya qilingan). Detail: tarkib, chegirma, viloyat, manzil, izoh. Reorder: har `OrderItem.variant` mavjud va sotuvda bo'lsa savatga qo'shiladi, qo'shilmaganlar soni xabarda ("2 ta mahsulot hozir mavjud emas"), keyin `/cart/` ga redirect.

- [ ] **Step 1: Write the failing tests** — mijoz faqat o'z buyurtmalarini ko'radi; begona buyurtma detail → 404; mehmon sessiyadagi buyurtmani ko'radi; reorder mavjud emas turni o'tkazib yuboradi va xabar chiqaradi; holat ruscha ("В пути").
- [ ] **Step 2:** FAIL → **Step 3:** → **Step 4:** PASS.
- [ ] **Step 5:** Commit `"feat(orders): my orders and reorder"`.

### Task 13: Admin — buyurtmalar, mijozlar, eksport, statistika

**Files:**
- Modify: `orders/admin.py`, `customers/admin.py`
- Create: `orders/exports.py`, `orders/stats.py`, `orders/templates/admin/orders/stats.html`, `tests/test_admin_orders.py`, `tests/test_stats.py`

**Interfaces:**
- Consumes: `Order`, `OrderItem`, `Customer`, `notify_new_order`.
- Produces:
  - Order admin: `list_display` (raqam, sana, mijoz, telefon, viloyat, jami, holat, manba, telegram_notified), `list_filter` (status, `created_at` sana oralig'i, region, source), `search_fields` (phone, full_name), `OrderItem` readonly inline, lat/lon bo'lsa Google/Yandex xarita havolasi, `list_editable = ["status"]`, `admin_note`; amallar `resend_to_telegram`, `export_orders_xlsx`.
  - Customer admin: ism, telefon, username, sana, buyurtmalar soni va summasi (`annotate`), mijoz sahifasida buyurtmalari inline; amal `export_customers_xlsx`.
  - `orders.exports.orders_xlsx(qs) -> bytes`, `customers_xlsx(qs) -> bytes`.
  - `orders.stats.summary(start: datetime, end: datetime) -> dict` → `{"count": int, "total": Decimal, "top_products": list[tuple[str, int]] (5 ta, son bo'yicha), "by_region": list[tuple[str, int, Decimal]]}`; `cancelled` hisobga olinmaydi.
  - `/admin/stats/` — Bugun / Hafta (oxirgi 7 kun) / Oy (oxirgi 30 kun), Toshkent vaqti bo'yicha.

- [ ] **Step 1: Write the failing tests** — `summary` bekor qilinganni chiqarib tashlaydi, top mahsulotlar tartibi; `resend_to_telegram` `telegram_notified=False` buyurtmani qayta yuboradi; holatni ro'yxatdan o'zgartirish; `orders_xlsx` sarlavha qatori va 2 buyurtma qatori; stats sahifasi staff uchun 200, boshqalarga 302.
- [ ] **Step 2:** FAIL → **Step 3:** → **Step 4:** PASS.
- [ ] **Step 5:** Commit `"feat(admin): orders, customers, exports, stats"`.

### Task 14: Telegram Mini App va PWA

**Files:**
- Create: `static/js/tg.js`, `pages/views.py` (`manifest`, `service_worker`), `static/sw.js`, `static/icons/icon-192.png`, `icon-512.png`, `customers/management/commands/set_menu_button.py`, `tests/test_miniapp_pwa.py`
- Modify: `templates/base.html`

**Interfaces:**
- Consumes: `customers:tg_webapp` (Task 10).
- Produces: `/manifest.webmanifest` (`name "Nekton.uz"`, `start_url "/"`, `display "standalone"`, ikonlar 192/512), `/sw.js` (root scope; faqat `/static/` ni cache-first, sahifalar network-first; savat/checkout cache qilinmaydi). Buyruq `python manage.py set_menu_button --url https://nekton.uz/` — Bot API `setChatMenuButton` (`type=web_app`, matn "Do'kon"), bot kodi o'zgarmaydi.

`tg.js` (faqat `window.Telegram?.WebApp?.initData` bo'sh bo'lmasa ishlaydi): `ready()`, `expand()`; sessiyada mijoz yo'q bo'lsa `initData` ni `/auth/webapp/` ga POST qiladi (CSRF header bilan) va sahifani yangilaydi; foydalanuvchi tili (`language_code` "ru" bo'lsa) birinchi kirishda `set_language` ga; `BackButton` — bosh sahifadan boshqa joyda ko'rinadi, `history.back()`; checkout sahifasida `MainButton` "Buyurtmani tasdiqlash" formani yuboradi va bosilgach `showProgress()` + disable (Review Focus 3); mavzu ranglari CSS o'zgaruvchilariga. `telegram-web-app.js` faqat `base.html` da `<script src="https://telegram.org/js/telegram-web-app.js">`.

- [ ] **Step 1: Write the failing tests** — manifest JSON kalitlari; `/sw.js` `Content-Type: application/javascript` va `Service-Worker-Allowed: /`; `base.html` da manifest havolasi va `telegram-web-app.js`; `set_menu_button` buyrug'i `requests` mock bilan to'g'ri payload yuboradi.
- [ ] **Step 2:** FAIL → **Step 3:** → **Step 4:** PASS.
- [ ] **Step 5: Qo'lda tekshirish** — ngrok/cloudflared HTTPS tunnel orqali test bot'da Mini App ochiladi: avtomatik kirish, ruscha Telegram'da ruscha sayt, BackButton, MainButton bilan buyurtma test guruhga tushadi. Android Chrome'da "Bosh ekranga qo'shish" ishlaydi.
- [ ] **Step 6:** Commit `"feat: telegram mini app integration and pwa"`.

### Task 15: cPanel'ga joylash va ishga tushirish

**Files:**
- Create: `passenger_wsgi.py`, `docs/DEPLOY.md`, `.env.example`
- Create: `customers/management/commands/import_bot_users.py`, `tests/test_import_bot_users.py`

**Interfaces:**
- Consumes: `import_catalog`, `import_promos_clients`, `set_menu_button`.
- Produces: `import_bot_users --db-url <url>` — bot bazasidagi `Users` jadvalidan (`user_id` → `telegram_id`, `user_name` → `username`, `name` → `full_name`, `phone_nomer` → `normalize_phone`, yaroqsiz telefon → `phone=None`) `Customer` yaratadi/yangilaydi (`telegram_id` bo'yicha); qayta ishga tushirilsa takror yaratmaydi.

- [ ] **Step 1: Write the failing test** — SQLite'da `Users` jadvali bilan vaqtinchalik baza: 3 qator → 3 mijoz; qayta ishga tushirish → hali 3; telefoni `"abc"` bo'lgan qator `phone=None` bilan.
- [ ] **Step 2:** FAIL → **Step 3:** buyruq → **Step 4:** PASS, to'liq `pytest` → hammasi PASS.
- [ ] **Step 5: DEPLOY.md bo'yicha joylash** (foydalanuvchi bilan birga, hosting kirishi kerak):
  1. cPanel → "Setup Python App": Python 3.11+ (yo'q bo'lsa — hosting bilan hal qilinadi, Django 5 uchun kamida 3.10), app root `nekton_web`, URL `nekton.uz`; `pip install -r requirements.txt`.
  2. Env: `DJANGO_SECRET_KEY`, `DATABASE_URL` (yangi `freecit3_` PostgreSQL bazasi, bot bazasidan alohida), `TELEGRAM_BOT_TOKEN`, `TELEGRAM_BOT_USERNAME`, `TELEGRAM_GROUP_ID`, `ALLOWED_HOSTS=nekton.uz,www.nekton.uz`, `DEBUG=0`.
  3. `migrate`, `collectstatic`, `compilemessages`, `createsuperuser`; `media/` `public_html/media` ga symlink.
  4. `import_catalog` (avval `--dry-run`), `import_promos_clients`, `import_bot_users`.
  5. AutoSSL bilan HTTPS; BotFather'da `/setdomain` → `nekton.uz` (Login Widget uchun); `set_menu_button`.
  6. Tekshiruv: `curl -I https://nekton.uz/health/` → `200`; TZ 8.4 qabul mezonlari bo'yicha 3 ta test buyurtma (kompyuter, telefon, Mini App) — guruhga tushadi, admin panelda ko'rinadi; test buyurtmalar o'chiriladi.
- [ ] **Step 6:** Commit `"chore: deploy config and bot users import"`.

---

## TZ qamrovi (self-review)

| TZ bo'limi | Task |
|---|---|
| 2. Bot ma'lumotlari (mahsulot, guruh, promokod, mijozlar, buyurtma) | 3, 4, 15 |
| 3. Platformalar, kirishsiz ko'rish va savat, birlashtirish, til | 7, 9, 10, 14 |
| 4.1–4.3 Katalog, mahsulot, savat | 8, 9 |
| 4.4 Checkout | 11 |
| 4.5 Buyurtmalarim | 12 |
| 4.6 Profil, Dillerlar, Aloqa, Biz haqimizda | 7, 10 |
| 5.1–5.2 Guruhlar, mahsulotlar admin | 5 |
| 5.3 Import / eksport | 6, 13 |
| 5.4 Buyurtmalar admin, Telegram xabar | 11, 13 |
| 5.5 Promokodlar | 4, 5 |
| 5.6 Mijozlar | 13 |
| 5.7 Sozlamalar, bir nechta admin | 7 (SiteSettings), Django `User` + `is_staff` |
| 5.8 Statistika | 13 |
| 7.2 Texnik talablar (HTTPS, WebP, SEO, tezlik, xavfsizlik) | 1, 2, 8, 10, 15 |
| 8.4 Qabul mezonlari | 11, 14, 15 |

TZ'dan ongli farqlar: (1) telefon bilan kirish v1 da yo'q — sabab Task 10 da; (2) xaritadan nuqta tanlash yo'q, faqat "Joylashuvimni aniqlash"; (3) importdan 18 mahsulot chiqadi (TZ'da 19), chunki "Calcium plus+" va "Nekton Calcium Plus" bitta mahsulot. 8.2 dagi ochiq savollar (so'm, Payme/Click, yetkazish narxi) javobsiz — reja TZ'dagi standart bo'yicha: dollar, to'lovsiz, yetkazish narxisiz.
