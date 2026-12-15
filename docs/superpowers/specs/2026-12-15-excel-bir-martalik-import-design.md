# Excel'dan bir martalik yuklash va default qiymatlar — qisqa dizayn

Sana: 2026-12-15. Holat: Rasulbek tasdiqlashini kutmoqda.

## Maqsad va nima uchun
Sayt rasmlar va to'liq matnlar tayyor bo'lishini kutmasdan ishga tushsin. Boshlang'ich 18 mahsulot va 32 guruh botdagi `Tavarlar.xlsx` / `Tavarlar_rus.xlsx` dan **bir marta** bazaga kiradi. Excel'da yo'q narsalar default qiymat oladi. Keyin hamma kartochkalarni admin o'zi kiritadi va tahrirlaydi; Excel qayta yuklanmaydi.

## Maqsadlar
- Birinchi joylashda katalog avtomatik to'ladi: Rasulbek hech qanday buyruq yoki fayl yuklamaydi ("birinchi marta o'zing yukla").
- Bo'sh joylar uchun default qiymatlar:
  - **Rasm yo'q** → mahsulot rangidagi chizma bankacha + qisqa belgi (prototipdagi kabi). Admin rasm yuklasa, rasm chiqadi.
  - **Rang va qisqa belgi** → prototipdagi 18 mahsulot jadvalidan (MSA `#3E9E57`, C+ `#6F8FA3`, R `#C8102E`, ...). Ro'yxatda yo'q mahsulot: rang brend palitrasidan nom bo'yicha tanlanadi, belgi nomning bosh harflaridan (Nekton so'zisiz, ≤3 belgi).
  - **Ruscha nom/ta'rif bo'sh** → saytda o'zbekchasi ko'rsatiladi (bazaga ko'chirilmaydi).
  - **Ta'rif umuman yo'q** → "Ta'rif tez orada qo'shiladi" / "Описание скоро появится".
  - Mavjud = ha, tartib = Excel tartibi, faol = ha.
- Admin mahsulot formasida yangi maydonlar: **Rang** (rang tanlagich) va **Qisqa belgi**; rasm, nom, ta'rif, hajm, narx, guruhlar avvalgidek tahrirlanadi. Yangi mahsulotni admin noldan qo'shadi; rang/belgi bo'sh qolsa yuqoridagi qoida bilan to'ladi.

## Maqsad emas
- Excel'ni keyinchalik qayta yuklash (admin sahifasi ham, buyruq ham kerak emas).
- Guruhlarni 6 ta yo'nalishga jamlash (`Category.parent`) — alohida ish.

## Anti-maqsad
- Boshlang'ich yuklash admin tahrirlarini qachondir qayta yozib yuborishi. Yuklash faqat katalog bo'sh bo'lganda ishlaydi; mahsulot bor bo'lsa hech narsa qilmaydi.

## Yondashuvlar
1. **Tanlandi:** mavjud import kodi bilan bir marta yuklash, admindagi "Excel yuklash" sahifasi olib tashlanadi. Import kodi tayyor va testlangan; uni qayta yozish shart emas.
2. Ma'lumotni Excel'siz kodga qo'lda joylash — import kodi tashlanadi, Excel'ni tuzatib qayta kiritib bo'lmaydi. Rad etildi.
3. (Avvalgi reja) Excel har doim admindan qayta yuklanadi — Rasulbek kerak emas dedi.

## Qanday bo'ladi
- Ikki Excel fayl repoga `catalog/seed/` ga ko'chiriladi.
- Ma'lumot migratsiyasi `catalog` uchun: `Product` jadvali bo'sh bo'lsa, shu fayllardan import qiladi va default rang/belgini qo'yadi; bo'sh bo'lmasa o'tkazib yuboradi. Shunda cPanel'da `migrate` (joylashning oddiy qadami) katalogni to'ldiradi.
- `Product` ga `rang` (CharField 7, `#RRGGBB`) va `qisqa_belgi` (CharField 4) qo'shiladi; `save()` bo'sh bo'lsa default qo'yadi.
- Olib tashlanadi: `/admin/import/` sahifasi, uning shabloni, admin menyusidagi havola, `import_catalog` buyrug'i, `test_admin_import.py` dagi import testlari. Mahsulotlarni Excel'ga **eksport** qilish (`/admin/import/export/`) hisobot sifatida qoladi, manzili `/admin/export/` ga o'zgaradi.
- Kartochka shabloni (`_card.html`, Task 8): `main_image` bo'lsa thumb, bo'lmasa bankacha SVG (`rang`, `qisqa_belgi`).

## Testlar
- Bo'sh bazada migratsiya → 18 mahsulot, 32 guruh, har birida `rang` va `qisqa_belgi` bor.
- Mahsulot bor bazada qayta ishlatish → hech narsa o'zgarmaydi (admin tahriri saqlanadi).
- `/admin/import/` → 404.
- Rasm yo'q kartochkada SVG bankacha, rasm bor bo'lsa `<img>`.
- Ruscha ta'rif bo'sh → ruscha sahifada o'zbekcha ta'rif.

## Quruvchiga qoldirildi
- Palitradan rang tanlash usuli (nom hash'i yetadi).
- Migratsiyada import kodini qanday chaqirish (tarixiy modellar bilan ishlaydigan qilib).
