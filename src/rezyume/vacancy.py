"""Vakansiya matnidan majburiy va qo'shimcha ko'nikmalarni ajratish.

    "Python shart, Docker bo'lsa yaxshi"
        ->  majburiy=["Python"], qoshimcha=["Docker"]

Qoidalar:
    - Sarlavha o'zidan keyingi qatorlarga ta'sir qiladi: "Talablar:" ostidagi
      ko'nikma majburiy, "Afzalliklar:" ostidagisi qo'shimcha.
    - Gap ichidagi belgi ("shart", "is a plus") sarlavhadan ustun.
    - "Biz taklif qilamiz", "Biz haqimizda" kabi bo'limlar o'qilmaydi:
      ulardagi ko'nikma nomzodga qo'yilgan talab emas.
    - Belgisiz ko'nikma majburiy sanaladi (masalan, "Python dasturchi kerak").
    - Ko'nikma ikkala ro'yxatga ham tushsa, majburiyda qoladi.
"""

import re
from dataclasses import dataclass, field

from rezyume.kirill import cyrillic_to_latin
from rezyume.normalize import normalize_letters
from rezyume.skills import extract_skills

MAJBURIY, QOSHIMCHA, KERAKMAS = "majburiy", "qoshimcha", "kerakmas"

# Tur -> sarlavha variantlari (kichik harfda).
# Yangi variant uchrasa, faqat shu jadvalga qo'shiladi.
SARLAVHALAR = {
    MAJBURIY: [
        "talablar", "asosiy talablar", "majburiy talablar", "nomzodga talablar",
        "nomzodga qo'yiladigan talablar", "talab qilinadi", "majburiy",
        "vazifalar", "vazifalari", "majburiyatlar", "ish vazifalari",
        "ko'nikmalar", "kerakli ko'nikmalar", "texnologiyalar",
        "requirements", "required", "required skills", "must have", "must-have",
        "qualifications", "minimum qualifications", "skills", "tech stack", "stack",
        "responsibilities", "what you will do", "what you'll do",
    ],
    QOSHIMCHA: [
        "afzalliklar", "afzallik", "ustunliklar", "ustunlik", "qo'shimcha",
        "qo'shimcha talablar", "qo'shimcha ko'nikmalar", "qo'shimcha afzalliklar",
        "bo'lsa yaxshi", "plyus", "plyuslar", "plus", "bonus", "optional",
        "nice to have", "nice-to-have", "preferred", "preferred skills",
        "preferred qualifications", "good to have", "will be a plus",
        "would be a plus",
    ],
    KERAKMAS: [
        "biz taklif qilamiz", "taklif qilamiz", "biz taklif etamiz", "takliflar",
        "sharoitlar", "ish sharoiti", "ish sharoitlari", "shartlar",
        "ish shartlari", "qulayliklar", "biz haqimizda", "kompaniya haqida",
        "maosh", "ish haqi", "manzil", "ish vaqti", "ish jadvali", "aloqa",
        "murojaat uchun", "qo'shimcha ma'lumot",
        "we offer", "what we offer", "benefits", "conditions", "about us",
        "about the company", "salary", "location", "contact", "contacts",
    ],
}
_JADVAL = {s: tur for tur, royxat in SARLAVHALAR.items() for s in royxat}

# Gap ichidagi belgilar. Inkorlar ("shart emas") avval tekshirilishi uchun
# qo'shimcha belgilar majburiylardan oldin turadi.
_BELGI = re.compile(
    r"""
    (?P<qoshimcha>
        \b(?:shart|majburiy|zarur)\s+emas\b
      | \btalab\s+(?:qilinmaydi|etilmaydi)\b
      | \bnot\s+(?:required|mandatory|necessary)\b
      | \bafzal(?:lik|ligi|roq)?\b
      | \bustunlik\b | \bplyus\b | \bbonus\b
      | \bplus\b(?!\s+years?)
      | \bbo'lsa\s+(?:juda\s+)?yaxshi\b | \byaxshi\s+bo'lar(?:di|edi)\b
      | \b(?:nice|good)[\s-]to[\s-]have\b
      | \bprefer(?:red|able|ably)\b | \bdesirable\b | \boptional\b
      | \ban?\s+(?:advantage|asset)\b
    )
  | (?P<majburiy>
        \bshart\b | \bmajburiy\b | \bzarur\b | \bkerak\b
      | \btalab\s+(?:qilinadi|etiladi)\b
      | \bmust\b | \brequired\b | \bmandatory\b | \bnecessary\b
    )
    """,
    re.IGNORECASE | re.VERBOSE,
)

_ROYXAT_BELGISI = re.compile(r"^\s*(?:[-–—•*▪●◦+]|\d+[.)])\s+")
_QAVS = re.compile(r"\(([^()]*)\)")


@dataclass
class Vakansiya:
    """Vakansiyada so'ralgan ko'nikmalar, matndagi tartibda."""

    majburiy: list[str] = field(default_factory=list)
    qoshimcha: list[str] = field(default_factory=list)


def _sarlavha_turi(matn: str) -> str | None:
    """"📌 **Talablar:**" -> "majburiy"; sarlavha bo'lmasa None."""
    kalit = re.sub(r"^[^\w]+|[^\w]+$", "", matn)
    return _JADVAL.get(" ".join(kalit.lower().split()))


def _belgi_turi(matn: str) -> str | None:
    """Matndagi birinchi belgining turi; belgi bo'lmasa None."""
    m = _BELGI.search(matn)
    return m.lastgroup if m else None


def _qavslarni_ajratish(gap: str) -> tuple[str, list[tuple[str, str]]]:
    """Belgili qavslarni gapdan ajratadi: (qolgan gap, [(tur, bo'lak)]).

    "Python, Docker (plus)"      -> belgi faqat Docker'ga tegishli
    "Python (Docker is a plus)"  -> belgi faqat qavs ichiga tegishli
    """
    bolaklar = []
    # Oxiridan boshlaymiz: oldingi qavslarning o'rni siljimaydi.
    for m in reversed(list(_QAVS.finditer(gap))):
        tur = _belgi_turi(m[1])
        if not tur:
            continue
        boshi = m.start()
        if extract_skills(m[1]):
            bolak = m[1]
        else:
            boshi = gap.rfind(",", 0, boshi) + 1
            bolak = gap[boshi:m.start()]
        bolaklar.append((tur, bolak))
        gap = gap[:boshi] + " " + gap[m.end():]
    return gap, bolaklar


def _gapni_ajratish(gap: str, joriy: str) -> list[tuple[str, str]]:
    """Gapni (tur, bo'lak) juftlariga ajratadi.

    Bitta turdagi belgi butun gapga tegishli. Ikki xil belgi bo'lsa, har
    biri o'zigacha bo'lgan vergulli qismlarni oladi (o'zbekchada kesim oxirida):
    "Python, Django shart, Docker afzallik" -> 2 ta majburiy, 1 ta qo'shimcha.
    """
    gap, natija = _qavslarni_ajratish(gap)
    turlar = {m.lastgroup for m in _BELGI.finditer(gap)}
    if len(turlar) < 2:
        return natija + [(turlar.pop() if turlar else joriy, gap)]

    kutayotgan: list[str] = []
    tur = joriy
    for qism in re.split(r",\s+|\s+(?:lekin|ammo|but)\s+", gap):
        kutayotgan.append(qism)
        belgi = _belgi_turi(qism)
        if belgi:
            tur = belgi
            natija.append((tur, ", ".join(kutayotgan)))
            kutayotgan = []
    if kutayotgan:  # oxirgi belgidan keyingi qismlar
        natija.append((tur, ", ".join(kutayotgan)))
    return natija


def _bolaklar(matn: str) -> list[tuple[str, str]]:
    """Vakansiya matnini (tur, bo'lak) juftlariga ajratadi."""
    natija = []
    joriy = MAJBURIY

    for qator in matn.splitlines():
        tur = _sarlavha_turi(qator)
        if tur:
            joriy = tur
            continue

        qator_turi = joriy
        bosh, ikki_nuqta, qolgan = qator.partition(":")
        tur = _sarlavha_turi(bosh) if ikki_nuqta else None
        if tur:
            qator, qator_turi = qolgan, tur
            # "- Plus: Docker" va "Manzil: Toshkent" faqat o'z qatoriga tegishli
            if tur != KERAKMAS and not _ROYXAT_BELGISI.match(bosh):
                joriy = tur
        if qator_turi == KERAKMAS:
            continue

        for gap in re.split(r"(?<=[.;!?])\s+", qator):
            natija += _gapni_ajratish(gap, qator_turi)
    return natija


def analyze_vacancy(matn: str) -> Vakansiya:
    """Vakansiya matnidagi majburiy va qo'shimcha ko'nikmalarni qaytaradi."""
    matn = normalize_letters(cyrillic_to_latin(matn))
    topilgan: dict[str, set[str]] = {MAJBURIY: set(), QOSHIMCHA: set()}
    tartib: list[str] = []

    for tur, bolak in _bolaklar(matn):
        konikmalar = extract_skills(bolak)
        topilgan[tur].update(konikmalar)
        tartib += [k for k in konikmalar if k not in tartib]

    return Vakansiya(
        majburiy=[k for k in tartib if k in topilgan[MAJBURIY]],
        qoshimcha=[
            k for k in tartib
            if k in topilgan[QOSHIMCHA] and k not in topilgan[MAJBURIY]
        ],
    )
