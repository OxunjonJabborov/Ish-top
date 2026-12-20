"""PDF rezyumedan matn olish.

MVP chegarasi (README): faqat matnli PDF, 5 MB gacha.
Skanerlangan (rasm ko'rinishidagi) PDF qo'llab-quvvatlanmaydi.
"""

import io
import re
from pathlib import Path

import pdfplumber
from pdfplumber.utils.exceptions import PdfminerException

MAKS_HAJM = 5 * 1024 * 1024  # 5 MB
MIN_BELGILAR = 20  # bundan kam matn bo'lsa, PDF skanerlangan deb hisoblaymiz


class PDFXatosi(Exception):
    """PDF bilan bog'liq barcha xatolar uchun asosiy sinf.

    Xabar foydalanuvchiga ko'rsatiladigan o'zbekcha matn.
    """


class FaylJudaKatta(PDFXatosi):
    pass


class PDFOqilmadi(PDFXatosi):
    pass


class MatnTopilmadi(PDFXatosi):
    pass


def _baytlarni_ol(manba: str | Path | bytes) -> bytes:
    """Fayl yo'li yoki tayyor baytlardan PDF baytlarini qaytaradi."""
    if isinstance(manba, bytes):
        return manba
    return Path(manba).read_bytes()


def _cid_tozala(matn: str) -> str:
    """Shrift jadvalida yo'q belgilarni ("(cid:127)") tozalaydi.

    Qator boshida bu odatda ro'yxat nuqtasi, shuning uchun "•" ga aylanadi.
    """
    matn = re.sub(r"^\s*\(cid:\d+\)", "•", matn, flags=re.MULTILINE)
    return re.sub(r"\(cid:\d+\)", "", matn)


def extract_text(manba: str | Path | bytes) -> str:
    """PDF'dan matnni sahifama-sahifa oladi.

    manba: fayl yo'li yoki baytlar (API orqali yuklangan fayl uchun).
    Sahifalar orasiga bo'sh qator qo'yiladi.
    Xatoda PDFXatosi'ning bitta turi ko'tariladi.
    """
    data = _baytlarni_ol(manba)

    # 1. Hajmni PDF'ni ochishdan OLDIN tekshiramiz: katta faylni
    #    o'qishga vaqt sarflamaslik uchun.
    if len(data) > MAKS_HAJM:
        raise FaylJudaKatta("Fayl hajmi 5 MB dan oshmasligi kerak.")

    # 2. PDF'ni ochib, har bir sahifadan matn olamiz.
    try:
        with pdfplumber.open(io.BytesIO(data)) as pdf:
            sahifalar = [sahifa.extract_text() or "" for sahifa in pdf.pages]
    except PdfminerException as xato:
        raise PDFOqilmadi("Fayl PDF emas yoki buzilgan.") from xato

    matn = "\n\n".join(s.strip() for s in sahifalar if s.strip())
    matn = _cid_tozala(matn)

    # 3. Matn juda kam bo'lsa, PDF rasmlardan iborat (skaner).
    if len(matn) < MIN_BELGILAR:
        raise MatnTopilmadi(
            "PDF'dan matn topilmadi. Ehtimol, u skanerlangan. "
            "Iltimos, matnli PDF yuklang."
        )

    return matn
