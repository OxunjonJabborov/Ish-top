# Loyiha holati

## Tayyor
- `normalize.py` — yangi alifbo va apostroflarni yagona shaklga keltirish
- `kirill.py` — kirill -> lotin
- `pdf.py` — `read_pdf` (matn + havolalar, pypdfium2), `extract_text`, `(cid:N)` tozalash
- `contacts.py` — `extract_contacts` (golden: 5/5 hamma maydonda), `hidden_contacts` (faqat havola ortidagi kontaktlar)
- `sections.py` — `split_sections` (golden: precision 100%, recall 100%)
- `skills.py` — `extract_skills`: lug'at + sinonimlar (DRF -> Django REST Framework), o'zbekcha qo'shimchalar (Python'da, Djangoni), kirill, havolalarni chiqarib tashlash
- `vacancy.py` — `analyze_vacancy`: vakansiyadagi majburiy va qo'shimcha ko'nikmalar, muqobil talablar ("X yoki Y")
- `scoring.py` — `score_resume`: 0–100 ball, daraja va tarkibiy qismlar (topilgan / yetishmagan)
- `advice.py` — `explain_score` (HR uchun ball tushuntirishi), `recommend` (nomzod uchun tavsiyalar), `recommend_quality` (matn sifati)
- `quality.py` — `check_quality`: so'zlar soni, sana formati, o'lchanadigan natijalar (ballga ta'sir qilmaydi)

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

### 2026-12-25 — yashirin havolalar
- `read_pdf` PDF'ni bir marta ochib matn va havolalarni (http/https/mailto/tel) qaytaradi; `extract_text` o'zgarmagan holda ishlaydi.
- `hidden_contacts(kontaktlar, havolalar)`: matnda yo'q, faqat yorliq ortida turgan email/telefon/LinkedIn/GitHub/Telegram. `github.com/ism/loyiha` profil deb olinmaydi (boshqa odamniki bo'lishi mumkin).
- Jami 121 test o'tdi. Golden o'zgarmadi: kontakt va bo'limlar 100%, skills precision 98%, recall 100%. 5 ta golden rezyumening hech birida yashirin kontakt topilmadi, ya'ni bu qism faqat to'qima PDF'larda sinalgan.
- Eng sekin rezyume: 392 ms (o'zgarishdan oldin 360 ms, bittadan o'lchov).

### 2026-12-27 — vakansiya tahlili
- `src/rezyume/vacancy.py`: `analyze_vacancy(matn)` -> `Vakansiya(majburiy, qoshimcha)`. Sarlavhalar (Talablar / Afzalliklar / Nice to have), gap ichidagi belgilar ("shart", "bo'lsa yaxshi", "is a plus", "shart emas"), qavsdagi belgi ("Docker (plus)"). "Biz taklif qilamiz", "Biz haqimizda" bo'limlari o'qilmaydi. Belgisiz ko'nikma majburiy sanaladi.
- `tests/test_vacancy.py`: 21 ta test. Jami 142 test o'tdi.
- Golden rezyumelar o'zgarmadi: kontakt va bo'limlar 100%, skills precision 98%, recall 100%. Vakansiya tahlili golden'da **o'lchanmagan** (golden'da vakansiya yo'q), faqat to'qima matnlarda sinalgan.
- Ma'lum cheklovlar: "PostgreSQL yoki MySQL" ikkalasi ham majburiy bo'lib chiqadi (muqobil deb tushunilmaydi); "Python, Django, Docker is a plus" gapida belgi uchalasiga ham tegadi; tajriba yili hali o'qilmaydi.
- Eng sekin rezyume: 859 ms (oldingi o'lchov 392 ms; rezyume tahlili kodi o'zgarmagan, bittadan o'lchov).

### 2026-12-28 — ball (0–100)
- `src/rezyume/scoring.py`: `score_resume(matn, vakansiya)` -> `Baho(ball, daraja, qismlar)`. Vaznlar: majburiy 70, qo'shimcha 15, bo'limlar 10, kontaktlar (email, telefon) 5. Hamma majburiysi bor nomzod doim 70+, birortasi ham yo'q nomzod 30 dan oshmaydi. Qo'shimcha so'ralmagan bo'lsa, vazni majburiyga o'tadi. Vakansiyada ko'nikma topilmasa `KonikmaYoq` xatosi.
- `tests/test_scoring.py`: 17 ta test. Jami 159 test o'tdi.
- Golden o'zgarmadi: kontakt va bo'limlar 100%, skills precision 98%, recall 100%. Eng sekin rezyume 492 ms (maqsad < 300 ms hali bajarilmagan).
- Ball sifati golden'da **o'lchanmagan** (vakansiya va kutilgan ball yo'q). Vaznlar mulohaza bilan tanlangan. 5 ta rezyume 2 ta to'qima vakansiyada qo'lda ko'rildi: Python vakansiyasida 57–100, Java vakansiyasida 13–30.
- Ma'lum cheklovlar: lug'atda yo'q ko'nikma (masalan, Kafka) vakansiyadan jimgina tushib qoladi va ball asossiz yuqori chiqishi mumkin; "X yoki Y" ikkalasini ham talab qiladi; bog'liq ko'nikmalar hisobga olinmaydi (PostgreSQL bor, lekin "SQL" yozilmagan bo'lsa, SQL yetishmagan sanaladi).

### 2026-12-28 (2) — Telegram va lug'at
- Golden yangilandi: 6 ta rezyume, hammasi tekshirilgan (muallifning eski rezyumesi o'rniga inglizcha va o'zbekcha yangisi).
- `contacts.py`: yorliqsiz `@nom` (faqat ikonka yonida yozilgan) ham Telegram deb olinadi. Faqat dastlabki 8 qatordan, "Instagram:" kabi boshqa tarmoq yorlig'i bo'lsa olinmaydi, `t.me/` va "Telegram:" ustun turadi.
- `skills.py`: lug'atga 25 ga yaqin ko'nikma qo'shildi (Postman, Windows, Kafka, RabbitMQ, Node.js, Angular, .NET, Azure, Terraform va boshqalar).
- 14 ta yangi test, jami 173 test o'tdi. Golden: Telegram 4/6 -> **6/6**, skills recall 97% -> **100%**, precision 98%. Kontakt va bo'limlar 100%.
- Lug'atda yo'q ko'nikma vakansiyadan hali ham jimgina tushib qoladi, faqat bunday holat kamaydi.

### 2026-12-29 — muqobil talablar ("X yoki Y")
- `vacancy.py`: "PostgreSQL yoki MySQL" endi bitta talab: `("PostgreSQL", "MySQL")`. Tushunadi: yoki, ёки, or, and/or, "A, B, or C", "A, B, C dan biri", "one of: A, B". Biri alohida ham shart bo'lsa, muqobil talab olib tashlanadi.
- `scoring.py`: muqobildan bittasi bo'lsa talab to'liq bajarilgan; hech biri bo'lmasa bitta kamchilik ("Java yoki Go").
- `skills.py`: `find_skills` ko'nikmalarning matndagi o'rnini ham qaytaradi.
- 22 ta yangi test, jami 195 test o'tdi. Golden o'zgarmadi: kontakt va bo'limlar 100%, skills precision 98%, recall 100%. Eng sekin rezyume 365 ms. Muqobil talablar faqat to'qima matnlarda sinalgan.
- Ma'lum cheklovlar: "Django, Flask yoki FastAPI" (belgisiz) da faqat oxirgi ikkitasi muqobil, Django shart sanaladi ("Python, Django yoki Flask" dan farqlab bo'lmaydi); "Docker/Kubernetes" ikkalasi ham talab; "Python va Django yoki Java va Spring" kabi juftliklar noto'g'ri guruhlanadi.

### 2026-12-31 — tushuntirish va tavsiyalar (1-bo'lak)
- `src/rezyume/advice.py`: `explain_score(baho)` har bir qism bo'yicha bittadan qator ("Majburiy ko'nikmalar: 2 tadan 1 tasi bor, 35/70 ball. Bor: ... Topilmadi: ..."). `recommend(baho, yashirin)` yetishmagan har bir narsa uchun tavsiya va u necha ball qo'shishini (`foyda`) qaytaradi; yashirin havolalar uchun "matnda to'liq yozing".
- 11 ta yangi test, jami 206 test o'tdi. Golden o'zgarmadi: kontakt va bo'limlar 100%, skills precision 98%, recall 100%. Eng sekin rezyume 195 ms (bittadan o'lchov, oldingisi 365 ms; tahlil kodi o'zgarmagan).
- Tavsiya matnlari faqat to'qima rezyumelarda sinalgan.

### 2027-01-01 — matn sifati (8-qadamning 2-bo'lagi)
- `src/rezyume/quality.py`: `check_quality(matn)` -> so'zlar soni, tajriba va loyihalardagi sana formatlari, sanasiz tajriba, raqamli natijalar ("40%", "1000+", "20 users"). Versiya, sana, telefon, ish muddati natija sanalmaydi.
- `advice.py`: `recommend_quality(sifat)`: har xil sana formati, faqat yil, sanasiz tajriba, raqamsiz natijalar, 150 dan kam yoki 1000 dan ko'p so'z. Chegaralar mulohaza bilan tanlangan. Ballga ta'sir qilmaydi.
- 47 ta yangi test, jami 253 test o'tdi. Golden o'zgarmadi: kontakt va bo'limlar 100%, skills precision 98%, recall 100%. Eng sekin rezyume 346 ms (bittadan o'lchov).
- Sifat golden'da belgilanmagan, shuning uchun aniqligi **o'lchanmagan**; 6 ta rezyume natijasi qo'lda ko'rildi, natija 3 tasida topildi.
- Ma'lum cheklovlar: yakka yil ("Loyiha 2026") format deb sanalmaydi; "33 security tests" kabi har qanday "son + so'z" natija sanaladi; so'z bilan yozilgan son ("besh foiz") topilmaydi.

### 2027-01-02 — PDF o'qish tezligi (9-qadam)
- `pdf.py`: pdfplumber o'rniga pypdfium2. PDFium'ning tayyor matni ustunli rezyumelarda sanani ish joyidan ajratgani uchun faqat belgilar va o'rni olinadi, qatorlar koordinata bo'yicha yig'iladi. PDFium oqimlarga (thread) chidamsiz, shuning uchun o'qish qulf (`_QULF`) ostida.
- `requirements.txt` dan pdfplumber va unga tegishli paketlar olib tashlandi.
- `check_golden.py`: har rezyume 20 marta tahlil qilinadi, eng sekin rezyumening p95 vaqti chiqadi.
- Tezlik (to'liq tahlil): p95 **38 ms** (maqsad < 300 ms). Faqat PDF o'qish, 2 sahifali 2 ta rezyume: mediana ~190-200 ms -> ~14-19 ms.
- 6 ta yangi test, jami 259 test o'tdi. Golden o'zgarmadi: kontakt va bo'limlar 100%, skills precision 98%, recall 100%. Havolalar 6 tasida ham eskisi bilan bir xil, matn 5 tasida aynan bir xil; 6-sida eski kod "yönalişi" ni "yöna lişi" deb bo'lib yuborardi, endi to'g'ri.
- Ma'lum cheklovlar: so'z oralig'i chegaralari (0.1, "f" dan keyin 0.03) shu 6 ta rezyumeda tanlangan; harflari ataylab siyrak yozilgan sarlavha ("S K I L L S") harflarga bo'linib ketishi mumkin; burilgan sahifada PDFium tartibi ishlatiladi; 50 ta rezyume tezligi hali o'lchanmagan.

## Kelishilgan qarorlar
- Keyinroq (3-versiya, MVP'dan keyin): oddiy foydalanuvchilar uchun FlowCV kabi CV tayyorlash funksiyalari qo'shiladi (2026-12-28).
- Ball vaznlari 70/15/10/5 tasdiqlandi (2026-12-28). Haqiqiy vakansiyalar yig'ilgach, HR bahosi bilan solishtirib qayta ko'riladi.
- asyncio / BackgroundTasks kerak emas: tahlil CPU ishi, < 300 ms, sinxron. FastAPI sinxron endpoint'ni o'zi thread pool'da yurgizadi.
- Rezyume avtomatik o'zgartirilmaydi (MVP'dan tashqari). Buning o'rniga tavsiya: PDF'da faqat "GitHub"/"LinkedIn" yorlig'i bo'lib, to'liq URL matnda yo'q bo'lsa -> "havolani to'liq yozing (github.com/...), ATS yashirin havolani o'qimasligi mumkin".
- Buning uchun pdf.py PDF ichidagi havola annotatsiyalarini (URI) ham o'qishi kerak: yorliq ortida havola bor-yo'qligini bilish uchun.

## Keyingi qadam
10-qadam: REST API. Avval bitta rezyume + vakansiya matni uchun FastAPI endpoint (sinxron, xatolar o'zbekcha), keyin ko'p rezyume (50 tagacha) va uning tezligini o'lchash (< 10 s).
2026-12-24: loyiha HR yo'nalishiga o'tkazildi (asosiy mijoz HR, ko'p rezyume + saralash + CSV MVP'ga kirdi).

## Savollar
- Golden uchun haqiqiy vakansiya matnlari kerak (maqsad 10+): har biriga majburiy va qo'shimcha ko'nikmalar qo'lda belgilansin. Shunda vakansiya tahlili va ball sifatini o'lchash mumkin.
