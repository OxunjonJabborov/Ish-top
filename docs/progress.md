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

## Keyingi qadam
Vakansiya matnini tahlil qilish (`vacancy.py`): vakansiyadan ko'nikmalarni ajratish va ularni majburiy / qo'shimcha ("afzallik", "nice to have", "plus") deb bo'lish.

## Savollar
- Golden'da "async Python" bir rezyumeda `asyncio` deb belgilangan, boshqasida yo'q. Qaysi biri to'g'ri? Hozircha `asyncio` faqat aynan yozilganda topiladi.
- "GitHub" faqat havola/yorliq bo'lib kelsa (ko'nikmalar ro'yxatida emas), ko'nikma hisoblanmaydimi? Hozircha hisoblanadi.
