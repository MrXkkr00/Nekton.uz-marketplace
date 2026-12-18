"""Texts the bot sends. Keys: uz (default), ru, en."""

TEXTS = {
    "welcome": {
        "uz": "Assalomu alaykum, <b>{name}</b>! 👋\n\nNekton — qushlar uchun vitaminlar va ozuqalar.\n"
              "Katalog, savat va buyurtma — barchasi do'konimizda. Pastdagi tugmani bosing 👇",
        "ru": "Здравствуйте, <b>{name}</b>! 👋\n\nNekton — витамины и корма для птиц.\n"
              "Каталог, корзина и заказ — всё в нашем магазине. Нажмите кнопку ниже 👇",
        "en": "Hello, <b>{name}</b>! 👋\n\nNekton — vitamins and food for birds.\n"
              "Catalog, cart and checkout are all in our shop. Tap the button below 👇",
    },
    "open_shop": {"uz": "🛍 Do'konni ochish", "ru": "🛍 Открыть магазин", "en": "🛍 Open the shop"},
    "my_orders_btn": {"uz": "📦 Buyurtmalarim", "ru": "📦 Мои заказы", "en": "📦 My orders"},
    "use_shop": {
        "uz": "Buyurtma berish, katalog va profil do'konimizda 👇",
        "ru": "Заказы, каталог и профиль — в нашем магазине 👇",
        "en": "Orders, catalog and profile are in our shop 👇",
    },
    "lang_set": {"uz": "Til: O'zbekcha ✅", "ru": "Язык: Русский ✅", "en": "Language: English ✅"},
    "help": {
        "uz": "Bot sizga buyurtmangiz holati haqida xabar beradi.\n\n/start — do'konni ochish\n"
              "/orders — oxirgi buyurtmalarim\n/contact — aloqa\n/lang — tilni o'zgartirish",
        "ru": "Бот сообщает о статусе ваших заказов.\n\n/start — открыть магазин\n"
              "/orders — мои последние заказы\n/contact — контакты\n/lang — сменить язык",
        "en": "The bot notifies you about your orders.\n\n/start — open the shop\n"
              "/orders — my recent orders\n/contact — contacts\n/lang — change language",
    },
    "choose_lang": {"uz": "Tilni tanlang:", "ru": "Выберите язык:", "en": "Choose a language:"},
    "no_orders": {
        "uz": "Sizda hali buyurtma yo'q.", "ru": "У вас пока нет заказов.", "en": "You have no orders yet.",
    },
    "orders_title": {"uz": "📦 Oxirgi buyurtmalaringiz:", "ru": "📦 Ваши последние заказы:", "en": "📦 Your recent orders:"},
    "contact": {
        "uz": "☎️ Telefon: {phone}\n💬 Telegram: @{tg}\n🏢 Dillerlik bo'yicha ham shu raqamga murojaat qiling.",
        "ru": "☎️ Телефон: {phone}\n💬 Телеграм: @{tg}\n🏢 По вопросам дилерства — по этому же номеру.",
        "en": "☎️ Phone: {phone}\n💬 Telegram: @{tg}\n🏢 Dealership enquiries — same number.",
    },
    "order_created": {
        "uz": "✅ Buyurtmangiz №{number} qabul qilindi!\nJami: <b>{total} $</b>\nOperatorimiz tez orada siz bilan bog'lanadi.",
        "ru": "✅ Ваш заказ №{number} принят!\nИтого: <b>{total} $</b>\nОператор скоро свяжется с вами.",
        "en": "✅ Your order #{number} has been received!\nTotal: <b>{total} $</b>\nOur operator will contact you soon.",
    },
    "order_status": {
        "uz": "📦 Buyurtma №{number}: <b>{status}</b>",
        "ru": "📦 Заказ №{number}: <b>{status}</b>",
        "en": "📦 Order #{number}: <b>{status}</b>",
    },
}

STATUS = {
    "new": {"uz": "Yangi", "ru": "Новый", "en": "New"},
    "confirmed": {"uz": "Tasdiqlandi ✅", "ru": "Подтверждён ✅", "en": "Confirmed ✅"},
    "shipping": {"uz": "Yo'lda 🚚", "ru": "В пути 🚚", "en": "On the way 🚚"},
    "delivered": {"uz": "Yetkazildi 🎉", "ru": "Доставлен 🎉", "en": "Delivered 🎉"},
    "cancelled": {"uz": "Bekor qilindi ❌", "ru": "Отменён ❌", "en": "Cancelled ❌"},
}

COMMANDS = {
    "uz": [("start", "Do'konni ochish"), ("orders", "Buyurtmalarim"), ("contact", "Aloqa"), ("lang", "Til")],
    "ru": [("start", "Открыть магазин"), ("orders", "Мои заказы"), ("contact", "Контакты"), ("lang", "Язык")],
    "en": [("start", "Open the shop"), ("orders", "My orders"), ("contact", "Contacts"), ("lang", "Language")],
}


def t(key: str, lang: str, **kw) -> str:
    variants = TEXTS[key]
    text = variants.get(lang) or variants["uz"]
    return text.format(**kw) if kw else text


def status_label(status: str, lang: str) -> str:
    v = STATUS.get(status, {})
    return v.get(lang) or v.get("uz") or status
