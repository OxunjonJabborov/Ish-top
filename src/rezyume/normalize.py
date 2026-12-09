"""O'zbek matnini yagona ichki shaklga keltirish.

Ichki shakl sifatida eski lotin yozuvi olinadi:
    o‘ oʻ o` ö  -> o'
    g‘ ğ        -> g'
    ş           -> sh
    ç           -> ch

Nega eski yozuv: yangidan eskiga o'tishda ma'lumot yo'qolmaydi,
teskarisida esa yo'qoladi (Is'hoq, Bash, Chef kabi so'zlar buziladi).
"""

import unicodedata

# 2-bosqich: apostrofga o'xshash barcha belgilar -> oddiy "'"
APOSTROFLAR = {
    "‘": "'",  # ‘  chap tirnoq
    "’": "'",  # ’  o'ng tirnoq
    "ʻ": "'",  # ʻ  rasmiy o'zbek belgisi (o‘ va g‘ uchun)
    "ʼ": "'",  # ʼ  tutuq belgisi
    "`": "'",  # `  backtick
    "´": "'",  # ´  akut
}

# 3-bosqich: kontekst talab qilmaydigan almashtirishlar
YANGI_HARFLAR = {
    "ö": "o'",
    "Ö": "O'",
    "ğ": "g'",
    "Ğ": "G'",
    "ş": "sh",
    "ç": "ch",
}

# 4-bosqich: katta Ş va Ç -> "Sh"/"SH" yoki "Ch"/"CH"
KATTA_IKKI_HARFLI = {
    "Ş": "S",
    "Ç": "C",
}


def _soz_katta_harflarda(matn: str, i: int) -> bool:
    """i-o'rindagi harf to'liq katta harfli so'z ichidami?

    ŞAHAR -> True,  Şahar -> False,  yolg'iz Ş -> False
    """
    oldingi = _qoshni_belgi(matn, i, -1)
    keyingi = _qoshni_belgi(matn, i, +1)

    if keyingi.isalpha() and keyingi.isupper():
        return True  # ŞA...
    if oldingi.isalpha() and oldingi.isupper() and not keyingi.islower():
        return True  # ...AŞ, TO'Ş
    return False


def _qoshni_belgi(matn: str, i: int, qadam: int) -> str:
    """i dan qadam (-1 chapga, +1 o'ngga) yo'nalishida birinchi
    apostrof bo'lmagan belgini qaytaradi; topilmasa "".

    TO'Ş da Ş ning chap qo'shnisi "'" emas, "O" bo'lishi kerak.
    """
    j = i + qadam
    # matn[-1] xato bermaydi (oxirgi belgini qaytaradi),
    # shuning uchun chegarani o'zimiz tekshiramiz.
    while 0 <= j < len(matn) and matn[j] == "'":
        j += qadam
    return matn[j] if 0 <= j < len(matn) else ""


def normalize_letters(matn: str) -> str:
    """O'zbek matnidagi harflarni yagona shaklga keltiradi.

    >>> normalize_letters("Özbekiston")
    "O'zbekiston"
    >>> normalize_letters("ŞAHAR va Şahar")
    'SHAHAR va Shahar'
    """
    # 1-bosqich: "O" + "̈" (ikki belgi) -> "Ö" (bitta belgi).
    # PDF'lardan olingan matnda ajratilgan shakl ko'p uchraydi.
    matn = unicodedata.normalize("NFC", matn)

    # 2-bosqich: apostrof variantlari.
    # str.translate faqat bitta belgini bitta satrga almashtira oladi,
    # bu yerda aynan shu kerak.
    matn = matn.translate(str.maketrans(APOSTROFLAR))

    # 3-bosqich: yangi alifbo harflari (kichik ş/ç va ö/ğ).
    matn = matn.translate(str.maketrans(YANGI_HARFLAR))

    # 4-bosqich: katta Ş va Ç - natija qo'shni harflarga bog'liq,
    # shuning uchun belgima-belgi yuramiz.
    natija = []
    for i, belgi in enumerate(matn):
        if belgi in KATTA_IKKI_HARFLI:
            bosh = KATTA_IKKI_HARFLI[belgi]
            if _soz_katta_harflarda(matn, i):
                natija.append(bosh + "H")
            else:
                natija.append(bosh + "h")
        else:
            natija.append(belgi)

    return "".join(natija)
