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
    - "PostgreSQL yoki MySQL" bitta talab: ("PostgreSQL", "MySQL"). Nomzodda
      bittasi bo'lsa yetarli. "A, B yoki C" da faqat B va C muqobil sanaladi
      ("Python, Django yoki Flask" da Python baribir shart); butun ro'yxat
      muqobil bo'lishi uchun "A, B, or C", "biri", "one of" kabi belgi kerak.
"""

import re
from collections.abc import Iterable
from dataclasses import dataclass, field

from rezyume.kirill import cyrillic_to_latin
from rezyume.normalize import normalize_letters
from rezyume.skills import extract_skills, find_skills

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


# Ikki ko'nikma orasidagi matn: "Django'da yoki Flask", "Java tili yoki Python",
# "Django (yoki Flask)", "React and/or Vue". Orada boshqa tinish belgisi bo'lmasin.
_YOKI_SOZI = r"(?:va\s*/\s*yoki|and\s*/\s*or|yoki|yohud|or)"
_YOKI = re.compile(
    rf"'?\w*(?:\s+[\w']+){{0,2}}\s*(?P<vergul>,)?\s*\(?\b{_YOKI_SOZI}\s+(?:[\w']+\s+)?",
    re.IGNORECASE,
)
_VERGUL = re.compile(r"'?\w*\s*,\s*")

# Butun ro'yxat muqobil ekanini bildiradi. Belgi ro'yxatga tutash bo'lishi shart:
# "yetakchi kompaniyalardan biri Python, Django dasturchi qidiryapti" muqobil emas.
_BIRI_KEYIN = re.compile(  # "Go, Java, Rust tillaridan (kamida) biri"
    r"'?\w*(?:\s+[\w']+){0,3}?\s+(?:biri|bittasi|birortasi)(?:ni|da)?\b.*",
    re.IGNORECASE | re.DOTALL,
)
_BIRI_OLDIN = re.compile(  # "one of: Go, Java", "any of the following languages: Go, Java"
    r"\b(?:one|any|either)\s+of(?:\s+(?:the\s+following|these)(?:\s+\w+)?)?\s*:?\s*\(?$",
    re.IGNORECASE,
)

# Bitta talab: ko'nikma yoki muqobil ko'nikmalar (bittasi yetarli)
Talab = str | tuple[str, ...]


@dataclass
class Vakansiya:
    """Vakansiyada so'ralgan ko'nikmalar, matndagi tartibda."""

    majburiy: list[Talab] = field(default_factory=list)
    qoshimcha: list[Talab] = field(default_factory=list)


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


def _guruhlar(bolak: str) -> list[tuple[str, ...]]:
    """Bo'lakdagi talablar: "Python, Go yoki Rust" -> [("Python",), ("Go", "Rust")]."""
    orinlar = find_skills(bolak)
    if not orinlar:
        return []

    oraliqlar = [bolak[a[1]:b[0]] for a, b in zip(orinlar, orinlar[1:])]
    yokilar = [_YOKI.fullmatch(o) for o in oraliqlar]
    ulangan = [bool(m) for m in yokilar]

    def royxatni_ulash(indekslar: Iterable[int]) -> None:
        """Vergul yoki "yoki" bilan uzluksiz davom etgan ro'yxatni bog'laydi."""
        for i in indekslar:
            if not yokilar[i] and not _VERGUL.fullmatch(oraliqlar[i]):
                break
            ulangan[i] = True

    for i, m in enumerate(yokilar):
        if m and m["vergul"]:  # "A, B, or C"
            royxatni_ulash(range(i - 1, -1, -1))
    for i, (boshi, _, _) in enumerate(orinlar):
        if _BIRI_OLDIN.search(bolak[:boshi]):
            royxatni_ulash(range(i, len(oraliqlar)))
    if _BIRI_KEYIN.fullmatch(bolak[orinlar[-1][1]:]):
        royxatni_ulash(range(len(oraliqlar) - 1, -1, -1))

    guruhlar = [[orinlar[0][2]]]
    for (_, _, nom), bogliq in zip(orinlar[1:], ulangan):
        if not bogliq:
            guruhlar.append([nom])
        elif nom not in guruhlar[-1]:
            guruhlar[-1].append(nom)
    return [tuple(g) for g in guruhlar]


def _ixcham(
    guruhlar: list[tuple[str, ...]], tashqi: list[tuple[str, ...]]
) -> list[tuple[str, ...]]:
    """Takror va ortiqcha talablarni olib tashlaydi.

    Python alohida shart bo'lsa, "Python yoki Java" o'z-o'zidan bajariladi va
    alohida talab sanalmaydi. tashqi: ustunroq ro'yxat (qo'shimcha uchun majburiy).
    """
    natija: list[tuple[str, ...]] = []
    for g in guruhlar:
        qamragan = any(set(b) < set(g) for b in guruhlar) or any(
            set(b) <= set(g) for b in tashqi + natija
        )
        if not qamragan:
            natija.append(g)
    return natija


def analyze_vacancy(matn: str) -> Vakansiya:
    """Vakansiya matnidagi majburiy va qo'shimcha ko'nikmalarni qaytaradi."""
    matn = normalize_letters(cyrillic_to_latin(matn))
    topilgan: dict[str, list[tuple[str, ...]]] = {MAJBURIY: [], QOSHIMCHA: []}
    for tur, bolak in _bolaklar(matn):
        topilgan[tur] += _guruhlar(bolak)

    majburiy = _ixcham(topilgan[MAJBURIY], [])
    qoshimcha = _ixcham(topilgan[QOSHIMCHA], majburiy)
    return Vakansiya(
        majburiy=[g if len(g) > 1 else g[0] for g in majburiy],
        qoshimcha=[g if len(g) > 1 else g[0] for g in qoshimcha],
    )
