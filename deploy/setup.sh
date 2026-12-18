#!/bin/bash
# Nekton.uz — cPanel'da o'rnatish / yangilash skripti.
# Ishlatish (cPanel Terminal, virtual muhitga kirgandan keyin):
#     cd ~/nekton_web && bash deploy/setup.sh
# Qayta ishga tushirish xavfsiz: hech narsa ikki marta qo'shilmaydi.
set -e
cd "$(dirname "$0")/.."
PY=python

if [ ! -f .env ]; then
  cp .env.example .env
  KEY=$($PY -c "import secrets; print(secrets.token_urlsafe(50))")
  sed -i "s|^DJANGO_SECRET_KEY=.*|DJANGO_SECRET_KEY=$KEY|" .env
  sed -i "s|CPANELUSER|$USER|g" .env
  echo ""
  echo "==> .env yaratildi. Endi uni File Manager yoki 'nano .env' bilan oching va to'ldiring:"
  echo "    DATABASE_URL, TELEGRAM_BOT_TOKEN, TELEGRAM_GROUP_ID (va kerak bo'lsa SITE_URL, ALLOWED_HOSTS)."
  echo "    Keyin shu buyruqni yana bir marta ishga tushiring:  bash deploy/setup.sh"
  exit 0
fi
mkdir -p logs tmp media

echo "==> [1/6] Kutubxonalar o'rnatilmoqda..."
pip install --upgrade pip >/dev/null 2>&1 || true
pip install -r requirements.txt

echo "==> [2/6] Hosting tekshiruvi"
$PY manage.py check_server || true

echo "==> [3/6] Baza jadvallari (birinchi marta katalog ham yuklanadi)"
$PY manage.py migrate --noinput

echo "==> [4/6] CSS/JS fayllar"
$PY manage.py collectstatic --noinput -v0

echo "==> [5/6] Eski bot ma'lumotlari (promokod, mijozlar, eski buyurtmalar, bot obunachilari)"
$PY manage.py import_bot_data

echo "==> [6/6] Telegram bot saytga ulanmoqda (webhook, buyruqlar, Do'kon tugmasi)"
$PY manage.py setup_telegram || echo "!! Telegram ulanmadi. .env dagi TELEGRAM_BOT_TOKEN va SITE_URL ni tekshiring, keyin: python manage.py setup_telegram"

if ! $PY manage.py shell -c "import sys; from django.contrib.auth.models import User; sys.exit(0 if User.objects.filter(is_superuser=True).exists() else 3)" >/dev/null 2>&1; then
  echo ""
  echo "==> Admin panel uchun login va parol yarating:"
  $PY manage.py createsuperuser
fi

touch tmp/restart.txt
echo ""
echo "✅ Tayyor. Sayt qayta ishga tushirildi."
echo "   Sayt:        $(grep -E '^SITE_URL=' .env | cut -d= -f2)/"
echo "   Admin panel: $(grep -E '^SITE_URL=' .env | cut -d= -f2)/admin/"
