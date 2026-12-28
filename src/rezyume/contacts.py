"""Rezyume matnidan kontaktlarni topish.

Topiladi: email, telefon (+998), LinkedIn, GitHub, Telegram, manzil.
Natija golden dataset'dagi "contacts" bilan bir xil formatda qaytadi.
"""

import re
from urllib.parse import unquote

from rezyume.kirill import cyrillic_to_latin
from rezyume.normalize import normalize_letters

# --- Email ------------------------------------------------------------
EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}")

# --- Telefon ----------------------------------------------------------
# Aniqlik uchun faqat ikki ko'rinish qabul qilinadi:
#   +998 90 123 45 67 / 998-90-123-45-67   (998 prefiksi bilan)
#   (90) 123-45-67                          (operator kodi qavsda)
# Oddiy 9 xonali raqamlar (sana, ID) telefon deb hisoblanmaydi.
_AJRATGICH = r"[\s.\-]*"
TELEFON = re.compile(
    r"(?<!\d)"
    r"(?:\+?998" + _AJRATGICH + r"\(?\d{2}\)?|\(\d{2}\))"
    + _AJRATGICH + r"\d{3}" + _AJRATGICH + r"\d{2}" + _AJRATGICH + r"\d{2}"
    r"(?!\d)"
)

# --- Havolalar ----------------------------------------------------------
LINKEDIN = re.compile(r"linkedin\.com/in/([A-Za-z0-9_%-]+)", re.IGNORECASE)
GITHUB = re.compile(r"github\.com/([A-Za-z0-9-]+)", re.IGNORECASE)
TELEGRAM = re.compile(
    r"(?:t\.me/|\b(?:telegram|tg)\s*[:\-]?\s*@)([A-Za-z0-9_]{5,32})",
    re.IGNORECASE,
)
# Yorliqsiz "@nom": rezyumeda Telegram ko'pincha faqat belgi (ikonka) yonida
# yoziladi. Email va "@ali.valiyev" (Instagram uslubi) olinmaydi.
TELEGRAM_YORLIQSIZ = re.compile(r"(?<![\w.@/])@([A-Za-z][A-Za-z0-9_]{4,31})(?![\w.@/-]*\w)")
BOSHQA_TARMOQ = re.compile(
    r"\b(?:instagram|insta|ig|twitter|x|tiktok|youtube|facebook|threads|discord)\s*[:\-]?\s*$",
    re.IGNORECASE,
)

# --- PDF ichidagi yashirin havolalar (yorliq ortidagi URL) ---------------
_HOST = r"^(?:https?://)?(?:[a-z0-9-]+\.)?"
_OXIRI = r"/?(?:[?#].*)?$"
YASHIRIN_LINKEDIN = re.compile(_HOST + r"linkedin\.com/in/([A-Za-z0-9_%-]+)", re.IGNORECASE)
# Faqat profil: github.com/ism/loyiha boshqa odamning loyihasi bo'lishi mumkin
YASHIRIN_GITHUB = re.compile(_HOST + r"github\.com/([A-Za-z0-9-]+)" + _OXIRI, re.IGNORECASE)
YASHIRIN_TELEGRAM = re.compile(
    r"^(?:https?://)?(?:t|telegram)\.me/([A-Za-z0-9_]{5,32})" + _OXIRI, re.IGNORECASE
)

# --- Manzil -------------------------------------------------------------
SHAHARLAR = [
    "Tashkent", "Toshkent", "Samarkand", "Samarqand", "Bukhara", "Buxoro",
    "Andijan", "Andijon", "Fergana", "Farg'ona", "Namangan", "Nukus",
    "Karshi", "Qarshi", "Navoi", "Navoiy", "Jizzakh", "Jizzax",
    "Termez", "Termiz", "Urgench", "Urganch", "Gulistan", "Guliston",
]
MANZIL = re.compile(
    r"\b(" + "|".join(SHAHARLAR) + r")\b"
    r"(?:\s*,\s*(Uzbekistan|O'zbekiston))?",
    re.IGNORECASE,
)
SARLAVHA_QATORLARI = 5  # manzil faqat rezyume boshidan qidiriladi
TELEGRAM_QATORLARI = 8  # yorliqsiz @nom ham faqat boshidan qidiriladi


def _takrorsiz(royxat: list[str]) -> list[str]:
    """Tartibni saqlagan holda takrorlarni olib tashlaydi."""
    return list(dict.fromkeys(royxat))


def _telefonni_normallashtir(xom: str) -> str | None:
    """'+998 (90) 123-45-67' -> '+998901234567'."""
    raqamlar = re.sub(r"\D", "", xom)
    if len(raqamlar) == 9:  # (90) 123-45-67
        raqamlar = "998" + raqamlar
    if len(raqamlar) == 12 and raqamlar.startswith("998"):
        return "+" + raqamlar
    return None


def _birinchisi(naqsh: re.Pattern, matn: str) -> str | None:
    topildi = naqsh.search(matn)
    return topildi.group(1) if topildi else None


def _manzil(matn: str) -> str | None:
    sarlavha = "\n".join(matn.splitlines()[:SARLAVHA_QATORLARI])
    topildi = MANZIL.search(sarlavha)
    return topildi.group(0) if topildi else None


def _telegram(matn: str) -> str | None:
    """Avval t.me/ yoki "Telegram:" yorlig'i, bo'lmasa boshidagi yorliqsiz @nom."""
    if nom := _birinchisi(TELEGRAM, matn):
        return nom
    for qator in matn.splitlines()[:TELEGRAM_QATORLARI]:
        for m in TELEGRAM_YORLIQSIZ.finditer(qator):
            if not BOSHQA_TARMOQ.search(qator[:m.start()]):
                return m.group(1)
    return None


def extract_contacts(matn: str) -> dict:
    """Rezyume matnidan kontaktlarni topadi.

    Topilmagan maydon: ro'yxat bo'lsa [], aks holda None.
    """
    matn = normalize_letters(cyrillic_to_latin(matn))

    emails = _takrorsiz([e.lower().rstrip(".") for e in EMAIL.findall(matn)])
    phones = _takrorsiz([
        tel for xom in TELEFON.findall(matn)
        if (tel := _telefonni_normallashtir(xom))
    ])

    linkedin = _birinchisi(LINKEDIN, matn)
    github = _birinchisi(GITHUB, matn)
    telegram = _telegram(matn)

    return {
        "email": emails,
        "phone": phones,
        "linkedin": f"linkedin.com/in/{linkedin}" if linkedin else None,
        "github": f"github.com/{github}" if github else None,
        "telegram": f"@{telegram}" if telegram else None,
        "location": _manzil(matn),
    }


def _havoladan_kontakt(uri: str) -> tuple[str, str] | None:
    """'https://github.com/ali' -> ('github', 'github.com/ali')."""
    if uri.lower().startswith("mailto:"):
        email = EMAIL.search(unquote(uri[len("mailto:"):]))
        return ("email", email.group(0).lower()) if email else None
    if uri.lower().startswith("tel:"):
        telefon = _telefonni_normallashtir(unquote(uri))
        return ("phone", telefon) if telefon else None
    if nom := _birinchisi(YASHIRIN_LINKEDIN, uri):
        return "linkedin", f"linkedin.com/in/{nom}"
    if nom := _birinchisi(YASHIRIN_GITHUB, uri):
        return "github", f"github.com/{nom}"
    if nom := _birinchisi(YASHIRIN_TELEGRAM, uri):
        return "telegram", f"@{nom}"
    return None


def hidden_contacts(kontaktlar: dict, havolalar: list[str]) -> dict[str, str]:
    """Matnda yo'q, faqat PDF havolasi ortida turgan kontaktlarni topadi.

    kontaktlar: extract_contacts natijasi; havolalar: read_pdf(...).havolalar.
    Natija masalan {"github": "github.com/ali"}: rezyumeda faqat "GitHub"
    yorlig'i ko'rinadi, shuning uchun havolani to'liq yozish tavsiya qilinadi.
    """
    yashirin: dict[str, str] = {}
    for uri in havolalar:
        topildi = _havoladan_kontakt(uri)
        if topildi and not kontaktlar.get(topildi[0]):
            yashirin.setdefault(*topildi)
    return yashirin
