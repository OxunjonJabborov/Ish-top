"""Rezyumening vakansiyaga moslik balli (0–100) va uning tarkibiy qismlari.

    majburiy ko'nikmalar 70 + qo'shimcha 15 + bo'limlar 10 + kontaktlar 5

Qoidalar:
    - Har bir qism ulushga qarab ball beradi: 4 ta majburiydan 3 tasi bor -> 70 * 3/4.
    - Vaznlar shunday tanlanganki, hamma majburiy ko'nikmasi bor nomzod doim
      "yuqori" (70+), birortasi ham yo'q nomzod doim "past" (30 dan oshmaydi).
    - Vakansiyada qo'shimcha (yoki majburiy) ko'nikma bo'lmasa, uning vazni
      ikkinchisiga o'tadi: so'ralmagan narsa uchun ball berilmaydi ham, ayrilmaydi ham.
    - Muqobil talab ("PostgreSQL yoki MySQL") bitta talab sanaladi, bittasi yetarli.
    - Vakansiyada umuman ko'nikma topilmasa, ball hisoblanmaydi (KonikmaYoq).
"""

from dataclasses import dataclass

from rezyume.contacts import extract_contacts
from rezyume.sections import split_sections
from rezyume.skills import extract_skills
from rezyume.vacancy import Talab, Vakansiya

VAZNLAR = {"majburiy": 70, "qoshimcha": 15, "bolimlar": 10, "kontaktlar": 5}

KERAKLI_BOLIMLAR = ["summary", "experience", "education", "skills"]
KERAKLI_KONTAKTLAR = ["email", "phone"]

# (eng past ball, daraja), yuqoridan pastga
DARAJALAR = [(70, "yuqori"), (40, "o'rtacha"), (0, "past")]


class KonikmaYoq(ValueError):
    """Vakansiyada ko'nikma topilmadi, solishtiradigan narsa yo'q."""


@dataclass
class Qism:
    """Ballning bitta tarkibiy qismi: nima topildi, nima yetishmaydi."""

    nom: str
    maks: int
    topilgan: list[str]
    yetishmagan: list[str]

    @property
    def ball(self) -> float:
        jami = len(self.topilgan) + len(self.yetishmagan)
        return self.maks * len(self.topilgan) / jami if jami else 0.0


@dataclass
class Baho:
    """Yakuniy natija. Umumiy ball doim qismlar yig'indisiga teng."""

    qismlar: dict[str, Qism]

    @property
    def ball(self) -> int:
        # round() 62.5 ni 62 qiladi, foydalanuvchi esa 63 kutadi
        return int(sum(q.ball for q in self.qismlar.values()) + 0.5)

    @property
    def daraja(self) -> str:
        return next(nom for chegara, nom in DARAJALAR if self.ball >= chegara)


def _vaznlar(vakansiya: Vakansiya) -> dict[str, int]:
    """Vakansiyada yo'q turdagi ko'nikmalar vaznini boshqasiga o'tkazadi."""
    if not vakansiya.majburiy and not vakansiya.qoshimcha:
        raise KonikmaYoq("Vakansiya matnida ko'nikma topilmadi")
    vaznlar = dict(VAZNLAR)
    if not vakansiya.qoshimcha:
        vaznlar["majburiy"] += vaznlar["qoshimcha"]
        vaznlar["qoshimcha"] = 0
    elif not vakansiya.majburiy:
        vaznlar["qoshimcha"] += vaznlar["majburiy"]
        vaznlar["majburiy"] = 0
    return vaznlar


def _solishtirish(nom: str, maks: int, kerakli: list[Talab], bor: set[str]) -> Qism:
    """Talablarni nomzodda bor narsalar bilan solishtiradi.

    Muqobil talabdan topilganda faqat nomzodda bori, topilmaganda hammasi
    ("PostgreSQL yoki MySQL") yoziladi.
    """
    qism = Qism(nom, maks, topilgan=[], yetishmagan=[])
    for talab in kerakli:
        variantlar = (talab,) if isinstance(talab, str) else talab
        borlari = [v for v in variantlar if v in bor]
        if borlari:
            qism.topilgan.append(", ".join(borlari))
        else:
            qism.yetishmagan.append(" yoki ".join(variantlar))
    return qism


def score_resume(matn: str, vakansiya: Vakansiya) -> Baho:
    """Rezyume matnini vakansiya bilan solishtirib baho qaytaradi.

    vakansiya: analyze_vacancy natijasi. Ko'p rezyume saralanganda u bir marta
    tahlil qilinadi.
    """
    vaznlar = _vaznlar(vakansiya)
    konikmalar = set(extract_skills(matn))
    bolimlar = split_sections(matn)
    kontaktlar = extract_contacts(matn)

    solishtirish = {
        "majburiy": (vakansiya.majburiy, konikmalar),
        "qoshimcha": (vakansiya.qoshimcha, konikmalar),
        "bolimlar": (KERAKLI_BOLIMLAR, {b for b, m in bolimlar.items() if m.strip()}),
        "kontaktlar": (KERAKLI_KONTAKTLAR, {k for k, v in kontaktlar.items() if v}),
    }
    return Baho({
        nom: _solishtirish(nom, vaznlar[nom], kerakli, bor)
        for nom, (kerakli, bor) in solishtirish.items()
    })
