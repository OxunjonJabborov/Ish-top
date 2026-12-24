# Loyiha holati

## Tayyor
- `normalize.py` — yangi alifbo va apostroflarni yagona shaklga keltirish
- `kirill.py` — kirill -> lotin
- `pdf.py` — `extract_text`, `(cid:N)` tozalash
- `contacts.py` — `extract_contacts` (golden: 5/5 hamma maydonda)
- `sections.py` — `split_sections` (golden: precision 100%, recall 100%)
- `skills.py` — `extract_skills`: lug'at + sinonimlar (DRF -> Django REST Framework), o'zbekcha qo'shimchalar (Python'da, Djangoni), kirill, havolalarni chiqarib tashlash

## Kundalik

### 2026-12-24 — skills.py
- `src/rezyume/skills.py`: ~95 ko'nikma lug'ati, uzun variant birinchi (GitHub Actions ichidagi GitHub sanalmaydi), qisqa/umumiy so'zlar (C, SOLID, Click) faqat aynan yozilganda.
- `tests/test_skills.py`: 15 ta test (to'qima ma'lumot). Jami: 103 test o'tdi.
- `scripts/check_golden.py` endi ko'nikmalarni ham o'lchaydi (chiqish kodiga hali ta'sir qilmaydi).
- Golden (5 rezyume): skills precision **97%** (maqsad ≥95%), recall **99%** (maqsad ≥90%). Kontakt va bo'limlar o'zgarmadi (100%).
- Qolgan xatolar: "GitHub" havola yorlig'i sifatida ("LINKS ... GitHub", loyiha sarlavhasidagi "GitHub") ko'nikma deb topiladi; "exported to Excel/CSV" -> Excel; "algorithms and SQL" -> SQL; "async Python" -> asyncio topilmaydi.
- Tezlik: `extract_skills` ~19 ms (4 KB matn). Eng sekin rezyume ~0.5–1.2 s — asosan PDF o'qish.

### 2026-12-24 (2) — foydalanuvchi javobidan keyin
- "async Python" -> `asyncio` (Python ham alohida sanaladi).
- GitHub va Excel ko'nikmalar bo'limi bo'lsa faqat shu bo'limda sanaladi (havola yorlig'i / "Excel'ga eksport" ko'nikma emas).
- Golden: skills precision **98%**, recall **100%**, 106 test o'tdi.
- Qolgan xato: bitta golden JSON'da "async Python" `asyncio` deb belgilanmagan (golden noaniqligi, JSON o'zgartirilmadi).

## Kelishilgan qarorlar
- asyncio / BackgroundTasks kerak emas: tahlil CPU ishi, < 300 ms, sinxron. FastAPI sinxron endpoint'ni o'zi thread pool'da yurgizadi.
- Rezyume avtomatik o'zgartirilmaydi (MVP'dan tashqari). Buning o'rniga tavsiya: PDF'da faqat "GitHub"/"LinkedIn" yorlig'i bo'lib, to'liq URL matnda yo'q bo'lsa -> "havolani to'liq yozing (github.com/...), ATS yashirin havolani o'qimasligi mumkin".
- Buning uchun pdf.py PDF ichidagi havola annotatsiyalarini (URI) ham o'qishi kerak: yorliq ortida havola bor-yo'qligini bilish uchun.

## Keyingi qadam
README'dagi "Yo'l xaritasi" bo'yicha: **5. PDF'dagi yashirin havolalar** (pdf.py annotatsiyalardan URI o'qiydi). Keyin 6. vakansiya tahlili.
2026-12-24: loyiha HR yo'nalishiga o'tkazildi (asosiy mijoz HR, ko'p rezyume + saralash + CSV MVP'ga kirdi).

## Savollar
(hozircha yo'q)
