# Golden dataset

Qo'lda tekshirilgan "to'g'ri javoblar" to'plami. Kod sifati (precision, recall) shu ma'lumotda o'lchanadi.

**Maxfiylik:** PDF va JSON fayllarda haqiqiy shaxsiy ma'lumot bor, shuning uchun ular `.gitignore` orqali GitHub'ga chiqarilmaydi. Repoga faqat shu README tushadi.

## Fayllar

Har bir `ism.pdf` uchun yonida xuddi shu nomli `ism.json` bo'ladi.

## JSON formati

| Maydon | Ma'nosi |
|---|---|
| `fayl` | PDF fayl nomi |
| `holat` | `qoralama` (hali tekshirilmagan) yoki `tekshirilgan` |
| `izoh` | Alohida holatlar haqida eslatma |
| `contacts.email`, `contacts.phone` | Ro'yxat; telefon `+998XXXXXXXXX` ko'rinishida, bo'sh joysiz |
| `contacts.linkedin`, `github`, `telegram` | Matnda bo'lsa, qiymati; bo'lmasa `null` |
| `contacts.location` | Rezyume sarlavhasida (boshidagi qatorlarda) yozilgan manzil; ta'lim yoki ish joyidagi shahar hisobga olinmaydi |
| `sections` | Topilgan bo'limlar: `summary`, `experience`, `education`, `skills`, `projects`, `languages` |
| `skills` | Rezyumening istalgan joyida tilga olingan ko'nikmalar, kanonik nomda |
| `languages` | Rezyumeda ko'rsatilgan tillar |

## Qoidalar
- Faqat matnda **haqiqatan yozilgan** narsani belgilang, taxmin qilmang.
- Ko'nikmalar kanonik nomda yoziladi: `DRF` → `Django REST Framework`, `async Python` → `asyncio`.
- JSON'ni tekshirib bo'lgach, `holat` qiymatini `tekshirilgan` ga o'zgartiring.
