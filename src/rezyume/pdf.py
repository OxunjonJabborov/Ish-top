"""PDF rezyumedan matn va yashirin havolalarni olish.

MVP chegarasi (README): faqat matnli PDF, 5 MB gacha.
Skanerlangan (rasm ko'rinishidagi) PDF qo'llab-quvvatlanmaydi.

PDF'ni pypdfium2 o'qiydi (pdfplumber'dan ancha tez). Uning tayyor matni
ustunli rezyumelarda sanani ish joyidan ajratib yuboradi, shuning uchun
faqat belgilar va ularning o'rni olinadi, qatorlarni o'zimiz yig'amiz.
"""

import ctypes
import re
import threading
from dataclasses import dataclass, field
from pathlib import Path

import pypdfium2 as pdfium
import pypdfium2.raw as pdfium_c

MAKS_HAJM = 5 * 1024 * 1024  # 5 MB
MIN_BELGILAR = 20  # bundan kam matn bo'lsa, PDF skanerlangan deb hisoblaymiz

QATOR_FARQI = 3  # asos chiziqlari shuncha punktgacha farq qilsa, bitta qator
SOZ_ORALIGI = 0.1  # belgilar orasi harf balandligining shu qismidan katta bo'lsa, bo'sh joy
F_ORALIGI = 0.03  # "f" ning uchi o'ngga chiqib turadi, undan keyingi oraliq kichik ko'rinadi

# PDFium bir vaqtda bir nechta oqimdan (thread) chaqirilishi mumkin emas,
# API esa so'rovlarni alohida oqimlarda yurgizadi.
_QULF = threading.Lock()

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


def _belgilarni_ol(sahifa) -> list[tuple[float, float, float, float, str]]:
    """Sahifadagi belgilar: (asos chizig'i, chap, o'ng, balandlik, belgi)."""
    matn_sahifa = sahifa.get_textpage()
    asos_x, asos_y = ctypes.c_double(), ctypes.c_double()
    belgilar = []
    try:
        for i in range(matn_sahifa.count_chars()):
            # PDFium o'zi qo'shgan bo'sh joy va qator oxirlari kerak emas
            if pdfium_c.FPDFText_IsGenerated(matn_sahifa, i) == 1:
                continue
            kod = pdfium_c.FPDFText_GetUnicode(matn_sahifa, i)
            if kod in (0, 0xFFFE, 0xFFFF):
                belgi = "(cid:0)"  # shrift jadvalida yo'q, _cid_tozala hal qiladi
            elif kod == 2:
                belgi = "-"  # PDFium qator oxiridagi defisni shunday belgilaydi
            elif kod < 32:
                continue
            else:
                belgi = chr(kod)
            _, past, ong, tepa = matn_sahifa.get_charbox(i, loose=True)
            pdfium_c.FPDFText_GetCharOrigin(matn_sahifa, i, asos_x, asos_y)
            belgilar.append((asos_y.value, asos_x.value, ong, tepa - past, belgi))
    finally:
        matn_sahifa.close()
    return belgilar


def _qatorlarga_yig(belgilar: list[tuple[float, float, float, float, str]]) -> str:
    """Belgilarni o'rniga qarab qatorlarga yig'adi: yuqoridan pastga, chapdan o'ngga."""
    qatorlar = []
    oldingi_asos = None
    for belgi in sorted(belgilar, key=lambda b: -b[0]):
        if oldingi_asos is None or oldingi_asos - belgi[0] > QATOR_FARQI:
            qatorlar.append([])
        qatorlar[-1].append(belgi)
        oldingi_asos = belgi[0]

    natija = []
    for qator in qatorlar:
        bolaklar = []
        oldingi_ong, chegara = None, SOZ_ORALIGI
        for _, chap, ong, balandlik, belgi in sorted(qator, key=lambda b: b[1]):
            if oldingi_ong is not None and chap - oldingi_ong > chegara * balandlik:
                bolaklar.append(" ")
            bolaklar.append(belgi)
            oldingi_ong = ong
            chegara = F_ORALIGI if belgi == "f" else SOZ_ORALIGI
        # UTF-16 juftlari (emoji) ikkita belgi bo'lib keladi, birlashtiramiz
        matn = "".join(bolaklar).encode("utf-16", "surrogatepass").decode("utf-16", "ignore")
        natija.append(" ".join(matn.split()))
    return "\n".join(q for q in natija if q)


def _sahifa_matni(sahifa) -> str:
    """Bitta sahifaning matni."""
    if sahifa.get_rotation():
        # Burilgan sahifada koordinatalar boshqacha, PDFium tartibiga ishonamiz
        matn_sahifa = sahifa.get_textpage()
        try:
            return matn_sahifa.get_text_bounded().replace("\r\n", "\n")
        finally:
            matn_sahifa.close()
    return _qatorlarga_yig(_belgilarni_ol(sahifa))


def _havola_uri(hujjat, havola) -> str:
    """Havola annotatsiyasining URI'si (ichki havolada bo'sh satr)."""
    amal = pdfium_c.FPDFLink_GetAction(havola)
    if not amal:
        return ""
    uzunlik = pdfium_c.FPDFAction_GetURIPath(hujjat, amal, None, 0)
    bufer = ctypes.create_string_buffer(max(uzunlik, 1))
    pdfium_c.FPDFAction_GetURIPath(hujjat, amal, bufer, uzunlik)
    # Buzuq kodlangan havola butun rezyumeni o'qishga xalaqit bermasin.
    return bufer.value.decode("utf-8", "replace").strip()


def _havolalarni_ol(hujjat, sahifa) -> list[str]:
    """Sahifadagi havola annotatsiyalarining URI'lari, yuqoridan pastga."""
    topilgan = []
    orin = ctypes.c_int(0)
    havola = pdfium_c.FPDF_LINK()
    while pdfium_c.FPDFLink_Enumerate(sahifa, orin, havola):
        uri = _havola_uri(hujjat, havola)
        sxema = _SXEMA.match(uri)
        if uri and (not sxema or sxema.group(1).lower() in RUXSAT_SXEMALAR):
            joy = pdfium_c.FS_RECTF()
            pdfium_c.FPDFLink_GetAnnotRect(havola, joy)
            topilgan.append((-joy.top, joy.left, uri))
    return [uri for _, _, uri in sorted(topilgan)]


def _sahifalarni_oqi(data: bytes) -> tuple[list[str], list[str]]:
    """Hamma sahifalarning matnlari va havolalari."""
    matnlar, havolalar = [], []
    with _QULF:
        hujjat = pdfium.PdfDocument(data)
        try:
            for sahifa in hujjat:
                matnlar.append(_sahifa_matni(sahifa))
                havolalar.extend(_havolalarni_ol(hujjat, sahifa))
                sahifa.close()
        finally:
            hujjat.close()
    return matnlar, havolalar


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
        sahifalar, havolalar = _sahifalarni_oqi(data)
    except pdfium.PdfiumError as xato:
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
