# Nekton.uz — ahost cPanel'ga joylash (qadamma-qadam)

Hammasi **bitta Django ilova** va **bitta baza**da ishlaydi:

- **Sayt** (kompyuter va telefon) va **Telegram Mini App** — bir xil sayt. Katalog, savat, buyurtma, profil,
  "Buyurtmalarim", dillerlar, aloqa — hammasi shu yerda.
- **Telegram bot** alohida dastur emas — saytning ichida ishlaydi (webhook). U faqat:
  - buyurtmalar guruhiga **yangi buyurtma** va **yangi mijoz** haqida xabar yuboradi;
  - mijozga **"buyurtmangiz qabul qilindi"** va **holat o'zgardi** (tasdiqlandi, yo'lda, yetkazildi, bekor) xabarlarini yuboradi;
  - `/start` (Do'konni ochish tugmasi), `/orders`, `/contact`, `/lang`, `/id` — shu xolos.
- **Admin panel** (`/admin/`): mahsulotlar, rasmlar, narxlar, buyurtmalar, mijozlar, promokodlar,
  Excel eksport, statistika va **Reklama yuborish** (eski botdagi `//reklama` o'rniga).

Eski botdagi ma'lumotlar (promokod, mijozlar, 11 ta eski buyurtma, 97 ta bot obunachisi) o'rnatishda
avtomatik ko'chiriladi (`bot_data/` papkasidan).

---

## 0. Kerak bo'ladigan narsalar

- cPanel login/paroli (ahost bergan).
- Domen (masalan `nekton.uz`) shu hostingga ulangan bo'lishi.
- Bot tokeni (@BotFather → `/mybots` → bot → *API Token*). Eski bot tokenini ishlatsangiz, mijozlar o'sha botda qoladi.
- Buyurtmalar guruhi ID (eski botda `-1002699201429` edi). Bot shu guruhda a'zo bo'lishi kerak.

## 1. Eski botni to'xtatish (muhim!)

Bitta token bilan ikki dastur ishlay olmaydi. Yangi sayt botni o'zi boshqaradi.

1. cPanel → **Setup Python App** → eski bot ilovasi (`NektorUzbekiston_bot`) bo'lsa → **Stop**.
2. cPanel → **Terminal** → eski bot jarayoni qolgan-qolmaganini tekshiring:
   ```bash
   ps aux | grep "app.py" | grep -v grep
   ```
   Chiqsa, ikkinchi ustundagi raqam (PID) bilan to'xtating: `kill PID`.
3. Eski botning cron vazifasi bo'lsa (cPanel → **Cron Jobs**), uni o'chiring.

Eski bot papkasini o'chirmang — kerak bo'lsa qaytish mumkin (pastda "Orqaga qaytish").

## 2. Fayllarni yuklash

1. cPanel → **File Manager** → uy papkangiz (`/home/FOYDALANUVCHI/`).
2. `nekton_web_cpanel.zip` ni yuklang (*Upload*), keyin ustiga o'ng tugma → **Extract**.
   Natijada `/home/FOYDALANUVCHI/nekton_web/` papkasi paydo bo'ladi (ichida `manage.py`, `passenger_wsgi.py`).
   `public_html` ichiga **qo'ymang**.

## 3. Baza yaratish

**Variant A — PostgreSQL** (eski bot ham shuni ishlatgan):
cPanel → **PostgreSQL Databases** → yangi baza (masalan `nekton_site`) va foydalanuvchi yarating,
foydalanuvchini bazaga qo'shing (*Add User to Database*, barcha huquqlar).
Manzil: `postgresql://FOYDALANUVCHI_user:PAROL@localhost:5432/FOYDALANUVCHI_nekton_site`

**Variant B — MySQL** (agar PostgreSQL versiyasi 14 dan past bo'lsa — 5-qadamdagi tekshiruv aytadi):
cPanel → **MySQL Databases** → baza + foydalanuvchi → *All privileges*.
Manzil: `mysql://FOYDALANUVCHI_user:PAROL@localhost:3306/FOYDALANUVCHI_nekton_site`

> Parolda `@ : / ?` belgilarini ishlatmang (manzilni buzadi).

## 4. Python ilova yaratish

cPanel → **Setup Python App** → **Create Application**:

| Maydon | Qiymat |
|---|---|
| Python version | **3.11** (yoki 3.10 / 3.12 — eng yangisini tanlang; 3.9 ishlamaydi) |
| Application root | `nekton_web` |
| Application URL | `nekton.uz` (bo'sh yo'l bilan) |
| Application startup file | `passenger_wsgi.py` |
| Application Entry point | `application` |

**Create** bosing. Sahifa tepasida *"Enter to the virtual environment"* buyrug'i chiqadi — uni nusxalang
(masalan `source /home/FOYDALANUVCHI/virtualenv/nekton_web/3.11/bin/activate && cd /home/FOYDALANUVCHI/nekton_web`).

> cPanel o'zining `passenger_wsgi.py` faylini yaratib qo'ysa, zip'dagi fayl bilan almashtiring (File Manager → qayta Extract).

## 5. O'rnatish skripti

cPanel → **Terminal**:

```bash
# 4-qadamda nusxalangan buyruq (virtual muhitga kirish):
source /home/FOYDALANUVCHI/virtualenv/nekton_web/3.11/bin/activate && cd /home/FOYDALANUVCHI/nekton_web

bash deploy/setup.sh
```

Birinchi marta skript `.env` faylini yaratadi va to'xtaydi. `.env` ni oching (`nano .env` yoki File Manager → Edit)
va to'ldiring:

- `DATABASE_URL` — 3-qadamdagi manzil;
- `TELEGRAM_BOT_TOKEN`, `TELEGRAM_BOT_USERNAME`, `TELEGRAM_GROUP_ID`;
- domen boshqa bo'lsa `SITE_URL`, `ALLOWED_HOSTS`, `CSRF_TRUSTED_ORIGINS`.

Keyin yana:

```bash
bash deploy/setup.sh
```

Skript o'zi: kutubxonalarni o'rnatadi → hostingni tekshiradi (✔/✘) → jadvallarni yaratadi va katalogni
(32 guruh, 18 mahsulot) yuklaydi → eski bot ma'lumotlarini ko'chiradi → botni saytga ulaydi → admin login
so'raydi → saytni qayta ishga tushiradi.

✘ chiqsa — xabarni o'qing: odatda `.env` dagi bitta qiymat noto'g'ri bo'ladi. Tuzatib, skriptni qayta ishga tushiring.

## 6. HTTPS va BotFather

1. cPanel → **SSL/TLS Status** → domen uchun **Run AutoSSL** (Mini App va webhook faqat https bilan ishlaydi).
   SSL keyinroq yoqilgan bo'lsa: `python manage.py setup_telegram` ni qayta ishga tushiring.
2. @BotFather → `/setdomain` → botni tanlang → `nekton.uz` (saytdagi "Telegram orqali kirish" tugmasi uchun).

## 7. Cron (har daqiqada)

cPanel → **Cron Jobs** → *Common settings*: **Once Per Minute** → Command:

```
cd /home/FOYDALANUVCHI/nekton_web && /home/FOYDALANUVCHI/virtualenv/nekton_web/3.11/bin/python manage.py run_bot_tasks >/dev/null 2>&1
```

U guruhga yetib bormagan buyurtmalarni qayta yuboradi va reklama xabarlarini bosqichma-bosqich tarqatadi.

## 8. Tekshiruv

- `https://nekton.uz/health/` → `ok`.
- Botda `/start` → "🛍 Do'konni ochish" tugmasi saytni Telegram ichida ochadi.
- Buyurtmalar guruhida `/id` → guruh ID (`.env` dagi bilan bir xil bo'lsin).
- Saytdan, telefondan va Mini App'dan bittadan test buyurtma: guruhga xabar keladi, Mini App'dan buyurtma
  bergan mijozga bot "qabul qilindi" deb yozadi. Admin panelda holatni "Tasdiqlandi" qiling — mijozga xabar boradi.
- `NEKTONUZBEKISTAN10` promokodi 10% chegirma beradi.
- Admin → **Reklama xabarlari** → yangi xabar → "Sinov: guruhga yuborish" → ko'rinishi to'g'ri bo'lsa
  "Mijozlarga yuborishni boshlash".
- Test buyurtmalarni admin panelda o'chiring.

## Admin panel qisqacha

| Eski botda | Endi |
|---|---|
| `/Exelni Almashtirish` | Admin → Mahsulotlar (qo'shish, narx, rasm, mavjudlik); Promokodlar |
| `/Barcha_Zakazlar` | Admin → Buyurtmalar → belgilash → "Excel'ga eksport" |
| `/Barcha_Mijozlar` | Admin → Mijozlar → "Excel'ga eksport" |
| `//reklama`, `//count` | Admin → Reklama xabarlari (qabul qiluvchilar soni ko'rinadi) |
| `/rasm_yuklash` | Mahsulot sahifasida rasmni to'g'ridan yuklash |
| Dillerlar, Aloqa matni | Admin → Sayt sozlamalari |
| Guruh ID | Admin → Sayt sozlamalari → Telegram (`.env` dagidan ustun) |

Sayt sozlamalarida mijozga holat xabarlari va "yangi mijoz" xabarlarini yoqish/o'chirish mumkin.

## Yangilash (keyingi versiyalar)

Yangi zip'ni yuklab `nekton_web` ustiga Extract qiling (`.env`, `media/` va baza saqlanib qoladi), keyin Terminal'da:
```bash
source /home/FOYDALANUVCHI/virtualenv/nekton_web/3.11/bin/activate && cd ~/nekton_web && bash deploy/setup.sh
```

## Orqaga qaytish (eski botga)

```bash
python manage.py setup_telegram --delete
```
keyin eski botni avvalgidek ishga tushiring.

## Muammolar

| Belgi | Sabab va yechim |
|---|---|
| Sayt o'rniga "Incorrect configuration" / 500 | `.env` yo'q yoki `DJANGO_SECRET_KEY` bo'sh. `bash deploy/setup.sh` |
| `DisallowedHost` | `.env` → `ALLOWED_HOSTS` ga domenni qo'shing, Restart |
| CSS yo'q, sahifa "yalang'och" | `python manage.py collectstatic --noinput`, Restart |
| Bot javob bermaydi | eski bot hali ishlayapti (1-qadam) yoki SSL yo'q. `python manage.py check_server` |
| Guruhga xabar kelmaydi | botni guruhga qo'shing, guruhda `/id`, ID ni `.env` yoki Sayt sozlamalariga yozing |
| "PostgreSQL 14 or later is required" | MySQL yoki SQLite manzilini `DATABASE_URL` ga yozing (3-qadam, Variant B) |
| Xatoni ko'rish | `logs/site.log` faylini oching |

Saytni qayta ishga tushirish: Setup Python App → **Restart**, yoki `touch ~/nekton_web/tmp/restart.txt`.

## Kompyuterda sinash

Loyiha papkasidagi `start.bat` ni ikki marta bosing (SQLite baza, `http://127.0.0.1:8000/`).
Dasturchilar uchun testlar: `pip install -r requirements-dev.txt && pytest -q`.
