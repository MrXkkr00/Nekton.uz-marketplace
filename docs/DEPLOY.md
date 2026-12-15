# Nekton.uz saytini cPanel'ga joylash

Sayt Django loyihasi, hozirgi bot turgan cPanel hostingda "Setup Python App" (Passenger) orqali ishlaydi.
Bot kodi o'zgartirilmaydi.

## 1. Python ilova
1. cPanel → **Setup Python App** → *Create application*.
   - Python versiyasi: **3.11 yoki yuqori** (Django 5 kamida 3.10 talab qiladi). Ro'yxatda bo'lmasa — hosting qo'llab-quvvatlashiga yozing.
   - Application root: `nekton_web`, Application URL: `nekton.uz`, Startup file: `passenger_wsgi.py`, Entry point: `application`.
2. `nekton_web/` papkasiga kodni yuklang (git yoki File Manager).
3. Ilova sahifasidagi "Enter to the virtual environment" buyrug'i bilan terminalda:
   ```bash
   pip install -r requirements.txt
   ```

## 2. Baza va sozlamalar
1. cPanel → **PostgreSQL Databases**: yangi baza va foydalanuvchi (bot bazasidan alohida).
2. `.env.example` dan `.env` yarating va to'ldiring (`DJANGO_SECRET_KEY` — uzun tasodifiy satr; `TELEGRAM_BOT_TOKEN` — botning tokeni; `TELEGRAM_GROUP_ID` — buyurtmalar guruhi).
   `.env` ni hech qachon gitga qo'shmang.

## 3. Birinchi ishga tushirish
```bash
python manage.py migrate            # jadvallar + katalog: catalog/seed/*.xlsx dan 32 guruh va 18 mahsulot (faqat birinchi marta)
python manage.py collectstatic --noinput
python manage.py createsuperuser    # har bir admin uchun alohida login
python manage.py import_promos_clients ../NektorUzbekiston_bot/data/EXEL/promacod.xlsx ../NektorUzbekiston_bot/data/EXEL/Clients.xlsx
python manage.py import_bot_users --db-url "postgresql://BOTDBUSER:BOTDBPASS@localhost/BOTDBNAME"
```
`migrate` keyingi safar katalogga tegmaydi: mahsulot bor bo'lsa Excel yuklanmaydi. Keyin mahsulotlar faqat admin panelda kiritiladi.

Rasmlar: `MEDIA_ROOT` ni `public_html/media` qiling (yoki `media/` ni `public_html/media` ga symlink qiling), shunda Apache ularni to'g'ridan beradi.
Ilovani qayta ishga tushirish: cPanel'da **Restart** yoki `touch tmp/restart.txt`.

## 4. HTTPS va Telegram
1. cPanel → **SSL/TLS Status** → AutoSSL bilan nekton.uz uchun sertifikat (Mini App faqat HTTPS bilan ishlaydi).
2. @BotFather → `/setdomain` → botni tanlang → `nekton.uz` (saytdagi "Telegram orqali kirish" tugmasi uchun).
3. Botga "Do'kon" tugmasi:
   ```bash
   python manage.py set_menu_button --url https://nekton.uz/
   ```

## Cron (guruhga yetmagan buyurtmalar)
cPanel → **Cron Jobs** → har 5 daqiqada:
```
cd ~/nekton_web && ~/virtualenv/nekton_web/3.11/bin/python manage.py resend_unnotified
```
(virtualenv yo'li "Setup Python App" sahifasida ko'rsatiladi.) Telegram vaqtincha ishlamasa, buyurtma baribir saqlanadi va shu buyruq uni keyin guruhga yuboradi.

## 5. Tekshiruv
- `curl -I https://nekton.uz/health/` → `200`.
- Kompyuter, telefon va Telegram Mini App orqali bittadan test buyurtma: guruhga xabar tushadi, admin panelda (`/admin/`) ko'rinadi.
- `NEKTONUZBEKISTAN10` promokodi 10% beradi, noto'g'ri kod rad etiladi.
- Test buyurtmalarni admin panelda o'chiring.

## Mahalliy ishlab chiqish
`.env` ga `DEBUG=1` yozing, keyin `python manage.py migrate && python manage.py runserver`. Testlar: `pytest -q`.

## CSS
`static/css/app.css` qo'lda yozilgan oddiy CSS (Tailwind va yig'ish bosqichi yo'q). Ranglar, shriftlar va o'lchamlar fayl boshidagi `:root` o'zgaruvchilarida. Shriftlar (Onest, Unbounded) Google Fonts'dan yuklanadi.
