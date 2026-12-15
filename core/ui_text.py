"""UI strings: source text is Uzbek, RU maps it to Russian.

Use {% t "..." %} in templates and t("...") in Python. Missing entries fall back to Uzbek;
tests/test_pages.py fails when a template string has no Russian entry.
"""
from .i18n import current_lang

RU: dict[str, str] = {
    # layout
    "Katalog": "Каталог",
    "Savat": "Корзина",
    "Buyurtmalarim": "Мои заказы",
    "Profil": "Профиль",
    "Qidirish": "Поиск",
    "Mahsulot qidirish...": "Поиск товаров...",
    "Aloqa": "Контакты",
    "Dillerlar": "Дилерам",
    "Biz haqimizda": "О нас",
    "Qush vitaminlari": "Витамины для птиц",
    "Barcha huquqlar himoyalangan": "Все права защищены",
    "Tilni tanlash": "Выбор языка",
    "Kirish": "Войти",
    "Chiqish": "Выйти",
    # contact
    "Qo'ng'iroq qilish": "Позвонить",
    "Telegram'da yozish": "Написать в Telegram",
    "Savollaringiz bo'lsa, biz bilan bog'laning": "Если у вас есть вопросы, свяжитесь с нами",
    "Ma'lumot hali kiritilmagan.": "Информация пока не добавлена.",
}

RU.update({
    # catalog
    "Guruhlar": "Категории",
    "Barchasi": "Все",
    "dan": "",
    "Savatga": "В корзину",
    "Batafsil": "Подробнее",
    "Mavjud emas": "Нет в наличии",
    "Hajm": "Объём",
    "Soni": "Количество",
    "Savatga qo'shish": "Добавить в корзину",
    "Savatga o'tish": "Перейти в корзину",
    "Savatga qo'shildi": "Добавлено в корзину",
    "Qidiruv natijalari": "Результаты поиска",
    "Hech narsa topilmadi": "Ничего не найдено",
    "Kamida 2 ta harf kiriting": "Введите минимум 2 буквы",
    "Bu guruhda hozircha mahsulot yo'q": "В этой категории пока нет товаров",
    "Ta'rif": "Описание",
    "Ta'rif tez orada qo'shiladi": "Описание скоро появится",
    "Bosh sahifa": "Главная",
    "dan boshlab": "от",
    # cart
    "Savat bo'sh": "Корзина пуста",
    "Jami": "Итого",
    "Buyurtma berish": "Оформить заказ",
    "Xaridni davom ettirish": "Продолжить покупки",
    "Savatni tozalash": "Очистить корзину",
    "O'chirish": "Удалить",
    "Bu mahsulot hozir mavjud emas, savatdan o'chiring": "Этого товара сейчас нет в наличии, удалите его из корзины",
    "Mahsulotlar": "Товары",
    # checkout
    "Buyurtmani rasmiylashtirish": "Оформление заказа",
    "Ism familiya": "Имя и фамилия",
    "Telefon raqam": "Номер телефона",
    "Promokod": "Промокод",
    "Qo'llash": "Применить",
    "Promokod topilmadi": "Промокод не найден",
    "Chegirma": "Скидка",
    "Yangi summa": "Новая сумма",
    "Viloyat": "Область",
    "Viloyatni tanlang": "Выберите область",
    "Aniq manzil": "Точный адрес",
    "Ko'cha, uy, mo'ljal": "Улица, дом, ориентир",
    "Joylashuvimni aniqlash": "Определить моё местоположение",
    "Joylashuv aniqlandi": "Местоположение определено",
    "Joylashuvni aniqlab bo'lmadi": "Не удалось определить местоположение",
    "Izoh": "Комментарий",
    "Buyurtmani tasdiqlash": "Подтвердить заказ",
    "Summa": "Сумма",
    "To'lov buyurtma yetkazilganda operator bilan kelishiladi": "Оплата согласуется с оператором при доставке",
    "Buyurtmangiz qabul qilindi, operatorlarimiz siz bilan bog'lanishadi": "Ваш заказ принят, наши операторы свяжутся с вами",
    "Buyurtma raqami": "Номер заказа",
    "Ixtiyoriy": "Необязательно",
    # orders
    "Sizda hali buyurtma yo'q": "У вас пока нет заказов",
    "Buyurtma": "Заказ",
    "Sana": "Дата",
    "Holat": "Статус",
    "Manzil": "Адрес",
    "Qayta buyurtma": "Повторить заказ",
    "Yangi": "Новый",
    "Tasdiqlandi": "Подтверждён",
    "Yo'lda": "В пути",
    "Yetkazildi": "Доставлен",
    "Bekor qilindi": "Отменён",
    "Sayt": "Сайт",
    "Telegram": "Telegram",
    # profile / login
    "Telegram orqali kiring": "Войдите через Telegram",
    "Kirsangiz, savatingiz va buyurtmalaringiz Telegram bilan bir xil bo'ladi": "После входа корзина и заказы будут общими с Telegram",
    "Saqlash": "Сохранить",
    "Saqlandi": "Сохранено",
    "Til": "Язык",
    "Bu telefon raqami boshqa mijozga tegishli": "Этот номер телефона принадлежит другому клиенту",
    "Telefon raqami noto'g'ri": "Неверный номер телефона",
})


def t(text: str, lang: str | None = None) -> str:
    lang = lang or current_lang()
    if lang == "ru":
        return RU.get(text, text)
    return text

RU.update({
    "ta mahsulot hozir mavjud emas": "товар(а) сейчас нет в наличии",
    "Savatga qo'shildi": "Добавлено в корзину",
})

RU.update({
    # storefront redesign
    "Kabinet": "Кабинет",
    "Menyu": "Меню",
    "Buyurtmalar": "Заказы",
    "Xaridorlarga": "Покупателям",
    "Kompaniya": "Компания",
    "Uy qushlari uchun Nekton vitaminlari va mineral qo'shimchalari": "Витамины и минеральные добавки Nekton для домашних птиц",
    "Qushingiz sog'lom va quvnoq bo'lsin": "Здоровая и весёлая птица",
    "Nekton vitaminlari: tullash, stress, ko'payish va har kungi parvarish uchun": "Витамины Nekton: для линьки, при стрессе, для размножения и каждого дня",
    "Mahsulotlarni ko'rish": "Смотреть товары",
    "Qushingizga nima kerak?": "Что нужно вашей птице?",
    "ta mahsulot": "товаров",
    "Barcha mahsulotlar": "Все товары",
    "Hajmni tanlash": "Выбрать объём",
    "Saralash": "Сортировка",
    "Ommabop": "Популярные",
    "Arzonroq": "Дешевле",
    "Qimmatroq": "Дороже",
    "Nomi bo'yicha": "По названию",
    "Buyurtmalar O'zbekistonning barcha viloyatlariga qabul qilinadi": "Заказы принимаются во все области Узбекистана",
    "Savollar bo'yicha": "По вопросам",
    "O'xshash mahsulotlar": "Похожие товары",
    "Buyurtmangiz": "Ваш заказ",
    "Katalogdan kerakli mahsulotni tanlang": "Выберите нужный товар в каталоге",
    "Qabul qiluvchi": "Получатель",
    "Yetkazib berish": "Доставка",
})
