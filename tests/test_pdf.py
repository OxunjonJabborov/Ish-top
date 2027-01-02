from concurrent.futures import ThreadPoolExecutor

import pytest
from fpdf import FPDF

from rezyume.pdf import (
    MAKS_HAJM,
    FaylJudaKatta,
    MatnTopilmadi,
    PDFOqilmadi,
    PDFXatosi,
    _cid_tozala,
    _qatorlarga_yig,
    extract_text,
    read_pdf,
)


def pdf_yarat(*sahifalar: str) -> bytes:
    """Test uchun berilgan matnli sahifalardan PDF yasaydi."""
    pdf = FPDF()
    pdf.set_font("Helvetica", size=12)
    for matn in sahifalar:
        pdf.add_page()
        if matn:
            pdf.multi_cell(0, 10, matn)
    return bytes(pdf.output())


def test_bir_sahifali_pdf():
    data = pdf_yarat("Botir Hakimov\nPython, Docker, PostgreSQL")
    matn = extract_text(data)
    assert "Botir Hakimov" in matn
    assert "Python, Docker, PostgreSQL" in matn


def test_bir_necha_sahifa_tartibi_saqlanadi():
    data = pdf_yarat("Birinchi sahifa matni", "Ikkinchi sahifa matni")
    matn = extract_text(data)
    assert matn.index("Birinchi") < matn.index("Ikkinchi")


def test_fayl_yolidan_oqish(tmp_path):
    fayl = tmp_path / "rezyume.pdf"
    fayl.write_bytes(pdf_yarat("Fayl yo'lidan o'qilgan rezyume"))
    assert "Fayl yo'lidan" in extract_text(fayl)


def test_bosh_sahifa_skaner_deb_topiladi():
    with pytest.raises(MatnTopilmadi):
        extract_text(pdf_yarat(""))


def test_pdf_bolmagan_fayl():
    with pytest.raises(PDFOqilmadi):
        extract_text(b"bu PDF emas, oddiy matn")


def test_katta_fayl_rad_etiladi():
    with pytest.raises(FaylJudaKatta):
        extract_text(b"0" * (MAKS_HAJM + 1))


def test_cid_belgilari_tozalanadi():
    matn = "Loyiha\n(cid:127) Birinchi ish\n(cid:127) Ikkinchi(cid:3) ish"
    assert _cid_tozala(matn) == "Loyiha\n• Birinchi ish\n• Ikkinchi ish"


def test_hamma_xatolar_bitta_sinfdan():
    # API'da bitta except bilan ushlash uchun
    assert issubclass(FaylJudaKatta, PDFXatosi)
    assert issubclass(PDFOqilmadi, PDFXatosi)
    assert issubclass(MatnTopilmadi, PDFXatosi)


def havolali_pdf(*juftlar: tuple[str, str]) -> bytes:
    """Har qatorda bitta (yorliq, havola) bo'lgan PDF yasaydi."""
    pdf = FPDF()
    pdf.set_font("Helvetica", size=12)
    pdf.add_page()
    for yorliq, havola in juftlar:
        pdf.cell(0, 10, yorliq, link=havola, new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())


def test_yashirin_havolalar_tartib_bilan_takrorsiz():
    mazmun = read_pdf(havolali_pdf(
        ("GitHub profilim", "https://github.com/alivaliyev"),
        ("Email manzilim", "mailto:ali@example.com"),
        ("GitHub yana", "https://github.com/alivaliyev"),
    ))
    assert mazmun.havolalar == ["https://github.com/alivaliyev", "mailto:ali@example.com"]
    assert "GitHub profilim" in mazmun.matn
    assert "github.com" not in mazmun.matn


def test_xavfli_sxemalar_tashlab_yuboriladi():
    mazmun = read_pdf(havolali_pdf(
        ("Skript havolasi bor", "javascript:alert(1)"),
        ("Fayl havolasi bor", "file:///C:/sir.txt"),
    ))
    assert mazmun.havolalar == []


def test_havolasiz_pdf():
    assert read_pdf(pdf_yarat("Havolasi yo'q oddiy rezyume")).havolalar == []


def test_sana_ish_joyi_bilan_bir_qatorda():
    # Ustunli rezyume: PDF ichida avval hamma sanalar, keyin ish joylari yozilgan
    pdf = FPDF()
    pdf.set_font("Helvetica", size=12)
    pdf.add_page()
    for i, sana in enumerate(("2024 - 2025", "2022 - 2023")):
        pdf.text(150, 30 + i * 10, sana)
    for i, ish in enumerate(("Backend dasturchi", "Kichik dasturchi")):
        pdf.text(20, 30 + i * 10, ish)
    assert extract_text(bytes(pdf.output())) == (
        "Backend dasturchi 2024 - 2025\nKichik dasturchi 2022 - 2023"
    )


def belgi(chap: float, harf: str, ong: float | None = None, asos: float = 100):
    """Balandligi 10, eni 5 punkt bo'lgan belgi."""
    return (asos, chap, chap + 5 if ong is None else ong, 10, harf)


def test_bosh_joy_belgisi_yoq_pdfda_sozlar_ajraladi():
    # Ba'zi PDF'larda bo'sh joy belgisi yo'q, faqat harflar orasi ochiq
    assert _qatorlarga_yig([belgi(0, "a"), belgi(5.2, "b"), belgi(11.5, "c")]) == "ab c"


def test_f_dan_keyingi_kichik_oraliq():
    assert _qatorlarga_yig([belgi(0, "o"), belgi(5, "f"), belgi(10.4, "I")]) == "of I"
    assert _qatorlarga_yig([belgi(0, "f", ong=6), belgi(5, "o")]) == "fo"


def test_biroz_surilgan_belgi_shu_qatorda_qoladi():
    belgilar = [belgi(5, "b", asos=98), belgi(0, "a"), belgi(0, "c", asos=85)]
    assert _qatorlarga_yig(belgilar) == "ab\nc"


def test_emoji_juftligi_birlashadi():
    yuqori, past = "\ud83d", "\ude80"  # raketa belgisining UTF-16 juftligi
    assert _qatorlarga_yig([belgi(0, yuqori), belgi(0, past)]) == "\U0001f680"


def test_bir_vaqtda_bir_nechta_oqimdan_oqish():
    # API so'rovlarni alohida oqimlarda yurgizadi, PDFium esa bunga chidamaydi
    pdflar = [pdf_yarat(f"Nomzod raqami {i} uchun rezyume") for i in range(20)]
    with ThreadPoolExecutor(8) as oqimlar:
        matnlar = list(oqimlar.map(extract_text, pdflar))
    assert matnlar == [f"Nomzod raqami {i} uchun rezyume" for i in range(20)]
