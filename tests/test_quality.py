import pytest

from rezyume.advice import KAM_SOZ, KOP_SOZ, recommend_quality
from rezyume.quality import Sifat, check_quality


def tajriba(matn: str) -> Sifat:
    return check_quality(f"Ali Valiyev\n\nExperience\n{matn}\n")


@pytest.mark.parametrize(
    ("sana", "format_"),
    [
        ("Jan 2022 – Mar 2023", "oy nomi"),
        ("September 2022 - Present", "oy nomi"),
        ("2022-yil mart", "oy nomi"),
        ("oktabr 2022-yil", "oy nomi"),
        ("Октябрь 2022", "oy nomi"),
        ("12.03.2022 - 15.04.2023", "kun.oy.yil"),
        ("03.2022 - 04.2023", "oy.yil"),
        ("03/2022", "oy.yil"),
        ("2022-03", "yil-oy"),
        ("2021 - 2023", "faqat yil"),
        ("2021–hozirgacha", "faqat yil"),
    ],
)
def test_sana_formati(sana, format_):
    sifat = tajriba(f"Backend dasturchi {sana}")
    assert sifat.sana_formatlari == [format_]
    assert not sifat.sanasiz


def test_har_xil_sana_formatlari():
    assert tajriba("A 03.2022\nB Jan 2021").sana_formatlari == ["oy nomi", "oy.yil"]


def test_talimdagi_yil_hisobga_olinmaydi():
    sifat = check_quality("Experience\nDasturchi 03.2022\n\nEducation\nTATU 2018 - 2022")
    assert sifat.sana_formatlari == ["oy.yil"]


def test_loyihadagi_sana_ham_olinadi():
    sifat = check_quality("Projects\nBot 11.2026 – hozirgacha")
    assert sifat.sana_formatlari == ["oy.yil"]
    assert not sifat.sanasiz


def test_sanasiz_tajriba():
    assert tajriba("Backend dasturchi").sanasiz
    assert not check_quality("Skills\nPython").sanasiz


@pytest.mark.parametrize(
    ("matn", "natija"),
    [
        ("Tezlikni 40% oshirdim", "40%"),
        ("Served 1000+ users", "1000+"),
        ("Made it 10x faster", "10x"),
        ("Saved $500 monthly", "$500 monthly"),
        ("Built 20 services.", "20 services"),
        ("Jami 12 ta API yozdim", "12 ta"),
        ("10 000 foydalanuvchi", "10 000 foydalanuvchi"),
        ("Xatolar 15 foizga kamaydi", "15 foizga"),
    ],
)
def test_olchanadigan_natija(matn, natija):
    assert tajriba(matn).natijalar == [natija]


@pytest.mark.parametrize(
    "matn",
    [
        "Python 3 loyihasi",
        "Django 5.1 va Python3",
        "Jan 2022 - Mar 2023 Backend",
        "2021 - 2023 Backend",
        "Ishladim 2 yil 3 oy",
        "3+ years of experience",
        "24/7 support",
        "2-bosqich talabasi",
        "https://example.com/20 loyiha",
        "+998 90 123 45 67 telefon",
    ],
)
def test_natija_emas(matn):
    assert tajriba(matn).natijalar == []


def test_natija_loyihalardan_ham_olinadi():
    assert check_quality("Projects\nBot: 300 foydalanuvchi").natijalar == ["300 foydalanuvchi"]


def test_tajriba_va_loyiha_bolmasa_natija_tekshirilmaydi():
    assert check_quality("Skills\nPython").natijalar is None


def test_sozlar_soni_raqam_va_belgisiz():
    assert check_quality("Ali Valiyev - 2024 | Python3").sozlar == 3


def sifat(**ozgarish) -> Sifat:
    asos = {"sozlar": 400, "sana_formatlari": ["oy.yil"], "sanasiz": False, "natijalar": ["40%"]}
    return Sifat(**(asos | ozgarish))


@pytest.mark.parametrize(
    "ozgarish",
    [{}, {"natijalar": None}, {"sozlar": KAM_SOZ}, {"sozlar": KOP_SOZ}, {"sana_formatlari": []}],
)
def test_kamchilik_yoq(ozgarish):
    assert recommend_quality(sifat(**ozgarish)) == []


@pytest.mark.parametrize(
    ("ozgarish", "parcha"),
    [
        ({"natijalar": []}, "o'lchanadigan natija topilmadi"),
        ({"sanasiz": True, "sana_formatlari": []}, "sana yo'q"),
        ({"sana_formatlari": ["oy nomi", "faqat yil"]}, "(oy nomi, faqat yil)"),
        ({"sana_formatlari": ["faqat yil"]}, "Oyini ham"),
        ({"sozlar": KAM_SOZ - 1}, "juda qisqa"),
        ({"sozlar": KOP_SOZ + 1}, "juda uzun"),
    ],
)
def test_sifat_tavsiyasi(ozgarish, parcha):
    [tavsiya] = recommend_quality(sifat(**ozgarish))
    assert parcha in tavsiya.matn
    assert (tavsiya.qism, tavsiya.foyda) == ("sifat", 0)
