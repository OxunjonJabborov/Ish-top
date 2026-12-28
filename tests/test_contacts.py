import pytest

from rezyume.contacts import extract_contacts, hidden_contacts

# Testlarda faqat uydirma ma'lumotlar ishlatiladi.
NAMUNA = """Ali Valiyev
Backend Developer
Tashkent, Uzbekistan | +998 90 123 45 67 | ali.valiyev@example.com
linkedin.com/in/ali-valiyev | github.com/alivaliyev | TG: @ali_valiyev
SKILLS Python, Django
"""


def test_toliq_namuna():
    assert extract_contacts(NAMUNA) == {
        "email": ["ali.valiyev@example.com"],
        "phone": ["+998901234567"],
        "linkedin": "linkedin.com/in/ali-valiyev",
        "github": "github.com/alivaliyev",
        "telegram": "@ali_valiyev",
        "location": "Tashkent, Uzbekistan",
    }


@pytest.mark.parametrize("matn", [
    "+998 90 123 45 67",
    "+998901234567",
    "998-90-123-45-67",
    "+998 (90) 123-45-67",
    "(90) 123-45-67",
    "Tel: +998.90.123.45.67.",
])
def test_telefon_formatlari(matn):
    assert extract_contacts(matn)["phone"] == ["+998901234567"]


@pytest.mark.parametrize("matn", [
    "2024 – 2028",
    "ID 901234567",          # prefikssiz 9 xona: telefon emas
    "+998 90 123 45 6",      # raqam yetishmaydi
    "+7 912 345 67 89",      # O'zbekiston raqami emas
])
def test_telefon_emas(matn):
    assert extract_contacts(matn)["phone"] == []


def test_email_katta_harf_va_nuqta():
    natija = extract_contacts("Email: Ali.Valiyev@Example.COM.")
    assert natija["email"] == ["ali.valiyev@example.com"]


def test_takrorlar_olib_tashlanadi():
    natija = extract_contacts("a@b.uz +998901234567\na@b.uz +998 90 123 45 67")
    assert natija["email"] == ["a@b.uz"]
    assert natija["phone"] == ["+998901234567"]


def test_github_repo_havolasidan_profil():
    natija = extract_contacts("https://github.com/alivaliyev/my-project")
    assert natija["github"] == "github.com/alivaliyev"


@pytest.mark.parametrize("matn", ["t.me/ali_valiyev", "Telegram: @ali_valiyev"])
def test_telegram(matn):
    assert extract_contacts(matn)["telegram"] == "@ali_valiyev"


def test_email_telegram_deb_olinmaydi():
    assert extract_contacts("ali_valiyev@gmail.com")["telegram"] is None


@pytest.mark.parametrize("matn", [
    "Ali Valiyev\nToshkent\n@ali_valiyev O'zbek",  # faqat belgi yonida
    "Ali Valiyev\nInstagram: @boshqa_nom | @ali_valiyev",
    "Ali Valiyev\n@boshqa_nom\nTelegram: @ali_valiyev",  # yorliqlisi ustun
])
def test_telegram_yorliqsiz(matn):
    assert extract_contacts(matn)["telegram"] == "@ali_valiyev"


@pytest.mark.parametrize("matn", [
    "Instagram: @ali_valiyev",
    "@ali.valiyev",
    "@ali",  # juda qisqa
    "ali@valiyev_uz",
    "Ali\n" * 10 + "@dataclass bilan ishladim",  # rezyume ichida
])
def test_telegram_deb_olinmaydi(matn):
    assert extract_contacts(matn)["telegram"] is None


def test_manzil_kirill_va_yangi_alifbo():
    assert extract_contacts("Тошкент, Ўзбекистон")["location"] == "Toshkent, O'zbekiston"
    assert extract_contacts("Toshkent, Özbekiston")["location"] == "Toshkent, O'zbekiston"


def test_manzil_faqat_boshidan_qidiriladi():
    matn = "Ali Valiyev\n1\n2\n3\n4\n5\nEDUCATION TUIT, Tashkent"
    assert extract_contacts(matn)["location"] is None


def test_bosh_matn():
    assert extract_contacts("") == {
        "email": [], "phone": [], "linkedin": None,
        "github": None, "telegram": None, "location": None,
    }


# --- Yashirin havolalar ---

@pytest.mark.parametrize("uri, kutilgan", [
    ("https://github.com/alivaliyev", {"github": "github.com/alivaliyev"}),
    ("github.com/alivaliyev/?tab=repositories", {"github": "github.com/alivaliyev"}),
    ("https://uz.linkedin.com/in/ali-valiyev/", {"linkedin": "linkedin.com/in/ali-valiyev"}),
    ("https://t.me/ali_valiyev", {"telegram": "@ali_valiyev"}),
    ("mailto:Ali%40example.com?subject=Ish", {"email": "ali@example.com"}),
    ("tel:+998%2090%20123-45-67", {"phone": "+998901234567"}),
    # Kontakt emas:
    ("https://github.com/boshqa/loyiha", {}),
    ("https://t.me/kanal_nomi/125", {}),
    ("https://notgithub.com/ali", {}),
    ("https://example.com/?u=github.com/ali", {}),
])
def test_havoladan_kontakt(uri, kutilgan):
    assert hidden_contacts(extract_contacts("GitHub"), [uri]) == kutilgan


def test_matnda_bor_kontakt_yashirin_emas():
    havolalar = ["https://github.com/alivaliyev", "mailto:ali.valiyev@example.com"]
    assert hidden_contacts(extract_contacts(NAMUNA), havolalar) == {}


def test_bir_nechta_havoladan_birinchisi_olinadi():
    havolalar = ["https://t.me/ali_valiyev", "https://t.me/boshqa_kanal"]
    assert hidden_contacts(extract_contacts("Telegram"), havolalar) == {
        "telegram": "@ali_valiyev"
    }
