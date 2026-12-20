"""Rezyume matnini bo'limlarga ajratish.

Uch xil sarlavha taniladi:
    1. Alohida qatorda:              "WORK EXPERIENCE", "Ta'lim:"
    2. Matn bilan bir qatorda, KATTA: "SKILLS Python, Django"
    3. Matn bilan bir qatorda, ikki nuqta bilan: "Ko'nikmalar: Python"
"""

from rezyume.kirill import cyrillic_to_latin
from rezyume.normalize import normalize_letters

# Bo'lim -> sarlavha variantlari (kichik harfda, "&" o'rniga "and").
# Yangi variant uchrasa, faqat shu jadvalga qo'shiladi.
SARLAVHALAR = {
    "summary": [
        "summary", "professional summary", "career summary", "profile",
        "professional profile", "about", "about me", "objective",
        "career objective", "men haqimda", "o'zim haqimda", "haqimda",
        "qisqacha ma'lumot", "qisqacha",
    ],
    "experience": [
        "experience", "work experience", "professional experience",
        "employment", "employment history", "work history",
        "tajriba", "ish tajribasi", "ish tajribam", "mehnat faoliyati",
    ],
    "education": [
        "education", "education and training", "academic background",
        "education and certifications", "ta'lim", "ta'limi", "ma'lumoti",
        "o'qigan joylari",
    ],
    "skills": [
        "skills", "technical skills", "key skills", "core skills",
        "hard skills", "professional skills", "skills and tools",
        "skills and instruments", "skills and technologies",
        "tech stack", "technologies", "ko'nikmalar", "ko'nikmalarim",
        "texnik ko'nikmalar", "kasbiy ko'nikmalar", "texnologiyalar",
    ],
    "projects": [
        "projects", "personal projects", "pet projects", "key projects",
        "selected projects", "loyihalar", "loyihalarim",
    ],
    "languages": [
        "languages", "language skills", "tillar", "til bilish",
        "til ko'nikmalari", "chet tillari",
    ],
    # Golden formatda yo'q, lekin oldingi bo'limga qo'shilib ketmasligi kerak.
    "certificates": [
        "certificates", "certifications", "licenses and certifications",
        "courses", "sertifikatlar", "kurslar",
    ],
    "other": [
        "links", "contact", "contacts", "interests", "hobbies", "references",
        "awards", "achievements", "volunteering", "aloqa", "havolalar",
        "qiziqishlar", "yutuqlar",
    ],
}

_JADVAL = {s: bolim for bolim, royxat in SARLAVHALAR.items() for s in royxat}
# "S U M M A R Y" kabi oralab yozilgan sarlavhalar uchun
_JADVAL_ORALIQSIZ = {s.replace(" ", ""): bolim for s, bolim in _JADVAL.items()}
_MAKS_SOZ = max(len(s.split()) for s in _JADVAL)


def _kalit(sozlar: list[str]) -> str:
    """['Skills', '&', 'Tools:'] -> 'skills and tools'."""
    return " ".join(sozlar).rstrip(":").strip().lower().replace("&", "and")


def _sarlavhani_top(qator: str, joriy: str | None) -> tuple[str, str] | None:
    """Qator sarlavha bo'lsa (bo'lim, qatorning qolgan matni), aks holda None.

    joriy: hozir qaysi bo'lim ichidamiz.
    """
    sozlar = qator.split()
    # Kichik harf bilan boshlangan qator gap davomi: "... communication / skills"
    if not sozlar or not sozlar[0][0].isupper():
        return None

    # 1. Butun qator sarlavha
    bolim = _JADVAL.get(_kalit(sozlar))
    if bolim:
        return bolim, ""
    if len(sozlar) > 3 and all(len(s) == 1 for s in sozlar):
        bolim = _JADVAL_ORALIQSIZ.get("".join(sozlar).lower())
        if bolim:
            return bolim, ""

    # 2-3. Sarlavha qator boshida. Uzun variantdan boshlaymiz.
    for n in range(min(_MAKS_SOZ, len(sozlar) - 1), 0, -1):
        bosh, qolgan = sozlar[:n], " ".join(sozlar[n:])
        bolim = _JADVAL.get(_kalit(bosh))
        if not bolim:
            continue
        if bosh[-1].endswith(":"):
            # Skills ichidagi "Languages: Python, C++" dasturlash tillari,
            # yangi bo'lim emas.
            if joriy == "skills" and bolim in ("languages", "skills"):
                return None
            return bolim, qolgan
        # "EDUCATION CENTER" kabi nomlar sarlavha emas: qolgan matnda
        # kichik harf yoki vergul bo'lishi kerak.
        if " ".join(bosh).isupper() and (not qolgan.isupper() or "," in qolgan):
            return bolim, qolgan
    return None


def split_sections(matn: str) -> dict[str, str]:
    """Matnni bo'limlarga ajratadi: {"summary": "...", "skills": "..."}.

    Faqat topilgan bo'limlar qaytadi, rezyumedagi tartibda. Birinchi
    sarlavhagacha bo'lgan qism (ism, kontaktlar) natijaga kirmaydi.
    Bir bo'lim ikki marta uchrasa, matnlari birlashtiriladi.
    """
    matn = normalize_letters(cyrillic_to_latin(matn))
    bolimlar: dict[str, list[str]] = {}
    joriy = None

    for qator in matn.splitlines():
        qator = qator.strip()
        topildi = _sarlavhani_top(qator, joriy)
        if topildi:
            joriy, qator = topildi
            bolimlar.setdefault(joriy, [])
        if joriy and qator:
            bolimlar[joriy].append(qator)

    return {bolim: "\n".join(qatorlar) for bolim, qatorlar in bolimlar.items()}
