# Rezyume Tekshiruvchi

HR mutaxassislari uchun rezyume saralash vositasi: vakansiyaga kelgan PDF rezyumelarni talablar bilan solishtirib, har biriga moslik ballini (0–100) beradi, nomzodlarni saralaydi, topilgan va yetishmayotgan ko'nikmalarni hamda o'zbek tilida tushuntirishlarni ko'rsatadi. Tashqi AI API'larsiz, qoidalar va matematik algoritmlar asosida ishlaydi.

## Muammo

**Kim uchun:**
- **Asosiy mijoz (pullik): HR mutaxassislari va kompaniyalar** (birinchi navbatda IT vakansiyalari).
- **Keyinroq (bepul): ish izlovchilar**, o'z rezyumesini vakansiyaga tekshirish uchun.

**Hozirgi holat:** bitta vakansiyaga o'nlab-yuzlab rezyume keladi va HR ularni qo'lda ko'rib chiqadi yoki oddiy kalit so'z qidiruvidan foydalanadi. Bu sekin, va o'zbekcha yoki kirillcha yozilgan kuchli nomzod tushib qolishi mumkin. Nomzod esa rezyumesi nega rad etilganini bilmaydi.

**Nega mavjud yechimlar yetarli emas:** mashhur rezyume tekshirish servislari ingliz tiliga mo'ljallangan va asosan pullik. Ular o'zbek tilining xususiyatlarini hisobga olmaydi:
- qo'shimchalar: `Python'da`, `loyihalarni`, `ma'lumotlar bazasida`;
- ikki yozuv: lotin va kirill;
- `o'` va `g'` harflarining turli yozilishi: `o'`, `o‘`, `oʻ`, `` o` ``.

**Yechim:** o'zbek tilini tushunadigan va natijasini tushuntirib bera oladigan (har bir ball qayerdan kelganini ko'rsatadigan) saralash vositasi. Ish e'lonlari platformalari (hh.uz, LinkedIn) bilan raqobat emas, ularni to'ldiradi: rezyume qayerdan kelganidan qat'i nazar, HR uni shu yerda tez va tushunarli saralaydi.

## MVP chegarasi

### Kiradi
- Matnli PDF rezyume (5 MB gacha) va vakansiya matnini qabul qilish
- Bitta vakansiyaga bir nechta rezyume yuklash (50 tagacha) va nomzodlarni ball bo'yicha saralash
- Natijani CSV faylga eksport qilish
- Ko'nikmalarni lug'at va sinonimlar orqali aniqlash, vakansiya bilan solishtirish
- Kontaktlarni tekshirish: email, telefon (`+998`), LinkedIn/GitHub, manzil; havola faqat yorliq bo'lib qolgan bo'lsa ("GitHub" deb yozilgan, URL yo'q) — tavsiya
- Bo'limlarni tekshirish: Summary, Experience, Education, Skills
- Sana formati, so'zlar soni va o'lchanadigan natijalar (raqam, foiz) tekshiruvi
- 0–100 ball va uning tarkibiy qismlari
- O'zbek tilidagi tushuntirish va tavsiyalar
- REST API va bitta sahifali web interfeys

### Kirmaydi (keyingi versiyalarda)
- Skanerlangan (rasm ko'rinishidagi) PDF va OCR
- DOCX va boshqa formatlar
- Tashqi AI API'lar (ChatGPT, Gemini va h.k.)
- Ro'yxatdan o'tish, HR kabineti va natijalarni saqlash (2-versiya)
- To'lov va tariflar (2-versiya)
- Nomzodlar uchun bepul versiya (3-versiya)
- hh.uz va boshqa platformalardan rezyumelarni avtomatik olish
- Rezyumeni avtomatik tuzatish yoki qayta yozish
- Bitta rezyumeni bir vaqtda bir nechta vakansiyaga solishtirish
- Rezyumeni saqlash (MVP'da rezyumelar tahlildan keyin o'chiriladi)
- Rus tilidagi rezyumelarni to'liq tahlil qilish

## Tillar

| Til | MVP'da | Izoh |
|---|---|---|
| O'zbek (lotin) | ✅ To'liq | Asosiy til |
| O'zbek (kirill) | ✅ To'liq | Ichkarida lotin yozuviga o'giriladi |
| Ingliz | ✅ Texnik atamalar | `Python`, `Docker`, `REST API` kabi atamalar rezyumelarda deyarli doim inglizcha yoziladi |
| Rus | ❌ | Keyingi versiyada |

Foydalanuvchi interfeysi va tavsiyalar o'zbek tilida bo'ladi.

## Shaxsiy ma'lumotlar

Rezyumelarda shaxsiy ma'lumot bor, va HR uchun pullik xizmatda bu muhim talab:
- MVP rezyumeni diskka saqlamaydi: tahlil xotirada bajariladi va natija qaytgach o'chiriladi.
- Rezyumelarni saqlash boshlanganda (2-versiya) O'zbekistonning shaxsiy ma'lumotlar haqidagi qonuniga muvofiq, fuqarolar ma'lumotlari O'zbekistondagi serverlarda saqlanadi.
- Test to'plamidagi haqiqiy rezyumelar repozitoriyga qo'shilmaydi.

## Muvaffaqiyat mezonlari

Tizim qo'lda belgilangan test to'plamida (golden dataset: 20+ rezyume, 10+ vakansiya) quyidagi natijalarni ko'rsatsa, MVP tayyor hisoblanadi:

| Nimani o'lchaymiz | Metrika | Maqsad | Nega shu raqam |
|---|---|---|---|
| Ko'nikmalarni topish | Precision | ≥ 0.95 | Noto'g'ri topilgan ko'nikma ballni sun'iy oshiradi va foydalanuvchini aldaydi |
| Ko'nikmalarni topish | Recall | ≥ 0.90 | Topilmay qolgan ko'nikma nomzodga nohaq past ball beradi |
| Email va telefonni topish | Aniqlik | ≥ 0.99 | Format qat'iy belgilangan, xato deyarli bo'lmasligi kerak |
| Bo'limlarni topish | Aniqlik | ≥ 0.90 | Sarlavhalar har xil yoziladi, biroz xatoga yo'l qo'yiladi |
| Tezlik | 2 sahifali PDF tahlili (p95) | < 300 ms | Foydalanuvchi natijani darhol ko'rishi kerak |
| Tezlik | 50 ta rezyumeni saralash | < 10 s | HR bir vakansiyaga kelganlarni bir yo'la ko'radi |

## Natijani talqin qilish

| Ball | Daraja | Ma'nosi |
|---|---|---|
| 0–39 | Past moslik | Rezyume vakansiyaga jiddiy moslashtirilishi kerak |
| 40–69 | O'rtacha moslik | Asosiy talablar bor, lekin muhim kamchiliklar mavjud |
| 70–100 | Yuqori moslik | Rezyume vakansiyaga yaxshi mos keladi |

## Yo'l xaritasi

**1-versiya (MVP, HR uchun):**
1. ✅ Matnni normallashtirish (lotin/kirill, `o'`/`g'` variantlari)
2. ✅ PDF'dan matn olish
3. ✅ Kontaktlar va bo'limlarni topish
4. ✅ Ko'nikmalarni topish (lug'at, sinonimlar, o'zbekcha qo'shimchalar)
5. ✅ PDF'dagi yashirin havolalarni o'qish (yorliq ortidagi URL)
6. ✅ Vakansiya tahlili: majburiy va qo'shimcha talablar
7. ✅ Ball (0–100) va uning tarkibiy qismlari
8. ✅ O'zbekcha tushuntirish va tavsiyalar
9. PDF o'qishni tezlashtirish (< 300 ms)
10. REST API (FastAPI): bitta va ko'p rezyume
11. Saralash va CSV eksport
12. Bir sahifali web interfeys (HR uchun: vakansiya + ko'p rezyume -> saralangan jadval)

**2-versiya:** HR kabineti, vakansiya va natijalarni saqlash, tariflar.
**3-versiya:** nomzodlar uchun bepul tekshiruv sahifasi va CV tayyorlash (FlowCV kabi: bo'limlarni to'ldirish, shablon tanlash, PDF yuklab olish).

## Holat

🚧 Loyiha ishlab chiqilmoqda. Joriy qadam: **9. PDF o'qishni tezlashtirish (< 300 ms)**.