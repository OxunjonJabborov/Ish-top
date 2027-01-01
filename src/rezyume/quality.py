"""Rezyume matni sifati: hajmi, sana formati va o'lchanadigan natijalar.

    check_quality(matn) -> Sifat(sozlar, sana_formatlari, sanasiz, natijalar)

Bu tekshiruv ballga ta'sir qilmaydi, undan faqat tavsiyalar chiqadi
(advice.recommend_quality). Sana formati ish tajribasi va loyihalarda
tekshiriladi: ta'limda faqat yil yozish odatiy hol.
"""

import re
from dataclasses import dataclass

from rezyume.kirill import cyrillic_to_latin
from rezyume.normalize import normalize_letters
from rezyume.sections import split_sections
from rezyume.skills import extract_skills

_YIL = r"(?:19|20)\d\d"
_OY_RAQAM = r"(?:0?[1-9]|1[0-2])"
_CHIZIQ = r"\s*[-–—]\s*"
_OY_NOMI = (
    r"(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|june?|july?|"
    r"aug(?:ust)?|sept?(?:ember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?|"
    r"yanvar|fevral|mart|aprel|iyun|iyul|avgust|senty?abr|okty?abr|"
    r"noyabr|dekabr)"
)

# Tartib muhim: topilgan sana matndan olib tashlanadi, shuning uchun
# "12.03.2024" ichidagi "03.2024" ikkinchi marta sanalmaydi.
_SANALAR = [
    ("oy nomi", rf"\b{_OY_NOMI}\b\.?,?\s*{_YIL}\b(?:\s*-?\s*yil\b)?"),
    ("oy nomi", rf"\b{_YIL}(?:\s*-?\s*yil)?\s+{_OY_NOMI}\b"),
    ("kun.oy.yil", rf"\b\d{{1,2}}[./]\d{{1,2}}[./]{_YIL}\b"),
    ("oy.yil", rf"\b{_OY_RAQAM}[./]{_YIL}\b"),
    ("yil-oy", rf"\b{_YIL}-(?:0[1-9]|1[0-2])\b(?!-?\d)"),
    (
        "faqat yil",
        rf"\b{_YIL}{_CHIZIQ}(?:{_YIL}\b|present\b|now\b|current\b|hozir)",
    ),
]
_SANALAR = [(nom, re.compile(andoza, re.I)) for nom, andoza in _SANALAR]
_YIL_RE = re.compile(rf"\b{_YIL}\b(?!\s*[+%])")

# Natija bo'lolmaydigan raqamlar: havolalar, telefonlar, "24/7", ish muddati
_SHOVQIN = re.compile(
    r"(?:https?://|www\.)\S+|\+\d[\d\s()-]{7,}\d|\b\d+/\d+\b|"
    r"\b\d+\+?\s*-?\s*(?:(?:years?|yrs?|months?|mos?)\b|(?:yil|oy(?!na))\w*)",
    re.I,
)
# "40%", "1000+", "10x", "$500", "20 users", "12 ta". "Python3", "v2.1" va
# "2-bosqich" olinmaydi.
_NATIJA = re.compile(
    r"(?<![^\s(~$])(?P<son>\d+(?:[.,\s]\d{3})*(?:[.,]\d+)?)"
    r"(?P<belgi>\s?%|\+|[kmx]\b|\s+(?=[^\W\d_]{2}))?",
    re.I,
)


@dataclass(frozen=True)
class Sifat:
    """Rezyume matni haqidagi o'lchovlar.

    sozlar: matndagi so'zlar soni (raqam va belgilar sanalmaydi).
    sana_formatlari: tajriba va loyihalarda uchragan formatlar, _SANALAR tartibida.
    sanasiz: ish tajribasi bor, lekin unda bitta ham yil yo'q.
    natijalar: tajriba va loyihalardagi raqamli natijalar; None bo'lsa,
        ikkala bo'lim ham yo'q va tekshiradigan narsa yo'q.
    """

    sozlar: int
    sana_formatlari: list[str]
    sanasiz: bool
    natijalar: list[str] | None


def _sanalarni_ajrat(matn: str) -> tuple[list[str], str]:
    """Topilgan sana formatlari va sanalardan tozalangan matn."""
    formatlar = []
    for nom, andoza in _SANALAR:
        matn, soni = andoza.subn(" ; ", matn)
        if soni and nom not in formatlar:
            formatlar.append(nom)
    return formatlar, _YIL_RE.sub(" ; ", matn)


def _natijalarni_top(matn: str) -> list[str]:
    """Raqamli natijalar: ["40%", "1000+", "20 users"]."""
    _, matn = _sanalarni_ajrat(matn)
    matn = " ".join(_SHOVQIN.sub(" ; ", matn).split())
    natijalar = []
    for m in _NATIJA.finditer(matn):
        belgi = m["belgi"] or ""
        pul = "$" if matn[: m.start()].endswith("$") else ""
        birlik = ""
        if belgi.isspace():
            # "Python 3 loyihasi" dagi 3 versiya raqami, natija emas
            oldingi = matn[: m.start()].split()[-1:]
            if oldingi and extract_skills(oldingi[0]):
                continue
            birlik = " " + matn[m.end() :].split()[0].rstrip(".,;:)")
        elif not (belgi or pul):
            continue
        natijalar.append(pul + m["son"] + belgi.strip() + birlik)
    return natijalar


def check_quality(matn: str) -> Sifat:
    """Rezyume matnini tekshiradi. Kirill matn avval lotinga o'giriladi."""
    matn = normalize_letters(cyrillic_to_latin(matn))
    bolimlar = split_sections(matn)
    tajriba = bolimlar.get("experience", "")
    amaliy = "\n".join(bolimlar.get(b, "") for b in ("experience", "projects")).strip()

    formatlar, _ = _sanalarni_ajrat(amaliy)
    return Sifat(
        sozlar=sum(any(b.isalpha() for b in soz) for soz in matn.split()),
        sana_formatlari=formatlar,
        sanasiz=bool(tajriba) and not re.search(rf"\b{_YIL}\b", tajriba),
        natijalar=_natijalarni_top(amaliy) if amaliy else None,
    )
