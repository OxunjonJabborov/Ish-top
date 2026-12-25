"""PDF rezyumedan matn va yashirin havolalarni olish.

MVP chegarasi (README): faqat matnli PDF, 5 MB gacha.
Skanerlangan (rasm ko'rinishidagi) PDF qo'llab-quvvatlanmaydi.
"""

import io
import re
from dataclasses import dataclass, field
from pathlib import Path

import pdfplumber
from pdfplumber.utils.exceptions import PdfminerException

MAKS_HAJM = 5 * 1024 * 1024  # 5 MB
MIN_BELGILAR = 20  # bundan kam matn bo'lsa, PDF skanerlangan deb hisoblaymiz

# "javascript:...", "file:..." kabi havolalar kerak emas
_SXEMA = re.compile(r"([a-z][a-z0-9+.\-]*):(?!\d)", re.IGNORECASE)
RUXSAT_SXEMALAR = {"http", "https", "mailto", "tel"}


@dataclass(frozen=True)
class PDFMazmun:
    """PDF'dan olingan matn va undagi havolalar (URI, tartib bilan)."""

    matn: str
    havolalar: list[str] = field(default_factory=list)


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


def _havolalarni_ol(sahifa) -> list[str]:
    """Sahifadagi havola annotatsiyalarining URI'lari, yuqoridan pastga."""
    havolalar = []
    for h in sorted(sahifa.hyperlinks, key=lambda h: (h["top"], h["x0"])):
        uri = (h.get("uri") or "").strip()
        sxema = _SXEMA.match(uri)
        if uri and (not sxema or sxema.group(1).lower() in RUXSAT_SXEMALAR):
            havolalar.append(uri)
    return havolalar


def read_pdf(manba: str | Path | bytes) -> PDFMazmun:
    """PDF'dan matn va havolalarni bir ochishda oladi.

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
        # Buzuq kodlangan havola butun rezyumeni o'qishga xalaqit bermasin.
        with pdfplumber.open(io.BytesIO(data), raise_unicode_errors=False) as pdf:
            sahifalar = [sahifa.extract_text() or "" for sahifa in pdf.pages]
            havolalar = [h for sahifa in pdf.pages for h in _havolalarni_ol(sahifa)]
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

    return PDFMazmun(matn, list(dict.fromkeys(havolalar)))


def extract_text(manba: str | Path | bytes) -> str:
    """PDF'dan faqat matnni oladi (xatolari read_pdf bilan bir xil)."""
    return read_pdf(manba).matn
