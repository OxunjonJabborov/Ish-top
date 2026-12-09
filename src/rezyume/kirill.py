"""O'zbek kirill yozuvini lotin yozuviga o'girish.

Natija normalize_letters bilan bir xil ichki shaklda chiqadi:
    ў -> o',  ғ -> g',  ш -> sh,  ч -> ch
"""

from rezyume.normalize import _soz_katta_harflarda

# Kontekst talab qilmaydigan harflar (kichik harf ko'rinishida).
JADVAL = {
    "а": "a", "б": "b", "в": "v", "г": "g", "д": "d",
    "ё": "yo", "ж": "j", "з": "z", "и": "i", "й": "y",
    "к": "k", "л": "l", "м": "m", "н": "n", "о": "o",
    "п": "p", "р": "r", "с": "s", "т": "t", "у": "u",
    "ф": "f", "х": "x", "ч": "ch", "ш": "sh", "щ": "sh",
    "ъ": "'", "ь": "", "ы": "i", "э": "e", "ю": "yu",
    "я": "ya", "ў": "o'", "қ": "q", "ғ": "g'", "ҳ": "h",
}

UNLILAR = set("аеёиоуэюяў")


def _oldingi_harf(matn: str, i: int) -> str:
    """i dan oldingi belgi (kichik harfda); bo'lmasa ""."""
    return matn[i - 1].lower() if i > 0 else ""


def _lotin_kichik(matn: str, i: int) -> str:
    """i-belgining lotincha ko'rinishi (kichik harflarda)."""
    harf = matn[i].lower()
    oldingi = _oldingi_harf(matn, i)

    if harf == "е":
        # so'z boshida, unlidan yoki ъ/ь dan keyin: ye (Ер -> Yer)
        if not oldingi.isalpha() or oldingi in UNLILAR or oldingi in "ъь":
            return "ye"
        return "e"  # Темир -> Temir

    if harf == "ц":
        # unlidan keyin: ts (милиция -> militsiya), aks holda: s (цирк -> sirk)
        return "ts" if oldingi in UNLILAR else "s"

    return JADVAL.get(harf, matn[i])  # kirill bo'lmasa, o'zgarmaydi


def cyrillic_to_latin(matn: str) -> str:
    """O'zbek kirill matnini lotin yozuviga o'giradi.

    >>> cyrillic_to_latin("Ўзбекистон")
    "O'zbekiston"
    >>> cyrillic_to_latin("ТОШКЕНТ")
    'TOSHKENT'
    """
    natija = []
    for i, belgi in enumerate(matn):
        lotin = _lotin_kichik(matn, i)

        if belgi.isupper() and lotin:
            if len(lotin) > 1 and _soz_katta_harflarda(matn, i):
                lotin = lotin.upper()  # ШАҲАР -> SHAHAR
            else:
                lotin = lotin[0].upper() + lotin[1:]  # Шаҳар -> Shahar

        natija.append(lotin)

    return "".join(natija)
