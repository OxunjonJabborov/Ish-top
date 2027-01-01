"""Ballni o'zbekcha tushuntirish va rezyumeni yaxshilash bo'yicha tavsiyalar.

    explain_score(baho)            -> HR uchun: har bir ball qayerdan keldi
    recommend(baho, yashirin)      -> nomzod uchun: nimani tuzatish kerak
    recommend_quality(sifat)       -> nomzod uchun: matn sifati (ballsiz)

Tavsiyalar muhimlik tartibida qaytadi: avval majburiy ko'nikmalar, keyin
qo'shimcha, bo'limlar va kontaktlar. Ko'nikma haqidagi tavsiya yolg'on yozishga
undamaydi: faqat tajribasi bo'lsa qo'shish so'raladi.
"""

from dataclasses import dataclass

from rezyume.quality import Sifat
from rezyume.scoring import Baho, Qism

QISM_NOMLARI = {
    "majburiy": "Majburiy ko'nikmalar",
    "qoshimcha": "Qo'shimcha ko'nikmalar",
    "bolimlar": "Rezyume bo'limlari",
    "kontaktlar": "Kontaktlar",
}

BOLIM_NOMLARI = {
    "summary": "Qisqacha ma'lumot (Summary)",
    "experience": "Ish tajribasi (Experience)",
    "education": "Ta'lim (Education)",
    "skills": "Ko'nikmalar (Skills)",
}

KONTAKT_NOMLARI = {
    "email": "Email",
    "phone": "Telefon",
    "linkedin": "LinkedIn",
    "github": "GitHub",
    "telegram": "Telegram",
}

# Bir-ikki sahifali rezyume uchun odatiy hajm (so'z)
KAM_SOZ = 150
KOP_SOZ = 1000

_NOMLAR = BOLIM_NOMLARI | KONTAKT_NOMLARI


@dataclass(frozen=True)
class Tavsiya:
    """Bitta tavsiya.

    qism: ballning qaysi qismiga tegishli (Baho.qismlar kaliti) yoki "sifat".
    foyda: bajarilsa necha ball qo'shiladi; 0 bo'lsa ballga ta'sir qilmaydi.
    """

    qism: str
    matn: str
    foyda: float = 0.0


def _son(qiymat: float) -> str:
    """52.5 -> '52.5', 70.0 -> '70', 23.333 -> '23.3'."""
    return f"{qiymat:.1f}".removesuffix(".0")


def _nomlar(royxat: list[str]) -> str:
    """Ichki kalitlarni ("summary") o'qiladigan nomga o'girib, qatorga yig'adi."""
    return "; ".join(_NOMLAR.get(x, x) for x in royxat)


def _qismni_tushuntir(qism: Qism) -> str:
    jami = len(qism.topilgan) + len(qism.yetishmagan)
    matn = (
        f"{QISM_NOMLARI[qism.nom]}: {jami} tadan {len(qism.topilgan)} tasi bor, "
        f"{_son(qism.ball)}/{qism.maks} ball."
    )
    if qism.topilgan:
        matn += f" Bor: {_nomlar(qism.topilgan)}."
    if qism.yetishmagan:
        matn += f" Topilmadi: {_nomlar(qism.yetishmagan)}."
    return matn


def explain_score(baho: Baho) -> list[str]:
    """Umumiy xulosa va har bir qism uchun bittadan qator.

    Vakansiyada so'ralmagan qism (vazni 0) ko'rsatilmaydi.
    """
    daraja = baho.daraja.capitalize()
    return [f"{daraja} moslik: 100 dan {baho.ball} ball."] + [
        _qismni_tushuntir(q) for q in baho.qismlar.values() if q.maks
    ]


def _tavsiya_matni(qism: str, nom: str, yashirin: dict[str, str]) -> str:
    if qism == "majburiy":
        return (
            f"Vakansiyada {nom} talab qilingan, rezyumeda topilmadi. "
            "Tajribangiz bo'lsa, ko'nikmalar bo'limiga yozing."
        )
    if qism == "qoshimcha":
        return f"{nom} afzallik sanaladi. Tajribangiz bo'lsa, rezyumeda ko'rsating."
    if qism == "bolimlar":
        return f"\"{BOLIM_NOMLARI[nom]}\" bo'limi topilmadi yoki bo'sh. Alohida sarlavha bilan qo'shing."
    if nom in yashirin:
        return _yashirin_matni(nom, yashirin[nom])
    return f"{KONTAKT_NOMLARI[nom]} topilmadi. Rezyume boshiga yozing."


def _yashirin_matni(nom: str, qiymat: str) -> str:
    return (
        f"{KONTAKT_NOMLARI[nom]} faqat havola ortida turibdi. Matnda to'liq yozing "
        f"({qiymat}): saralash tizimi yashirin havolani o'qimasligi mumkin."
    )


def recommend(baho: Baho, yashirin: dict[str, str] | None = None) -> list[Tavsiya]:
    """Yetishmagan har bir narsa uchun tavsiya, muhimlik tartibida.

    yashirin: hidden_contacts natijasi. Ballga kirmaydigan kontaktlar
    (GitHub, LinkedIn, Telegram) ro'yxat oxirida, foydasi 0 bilan chiqadi.
    """
    yashirin = yashirin or {}
    tavsiyalar = []
    for qism in baho.qismlar.values():
        jami = len(qism.topilgan) + len(qism.yetishmagan)
        for nom in qism.yetishmagan:
            matn = _tavsiya_matni(qism.nom, nom, yashirin)
            tavsiyalar.append(Tavsiya(qism.nom, matn, foyda=qism.maks / jami))

    ballga_kirgan = baho.qismlar["kontaktlar"].yetishmagan
    for nom, qiymat in yashirin.items():
        if nom not in ballga_kirgan:
            tavsiyalar.append(Tavsiya("kontaktlar", _yashirin_matni(nom, qiymat)))
    return tavsiyalar


def recommend_quality(sifat: Sifat) -> list[Tavsiya]:
    """Matn sifati bo'yicha tavsiyalar. Ballga ta'sir qilmaydi (foyda 0)."""
    matnlar = []
    if sifat.natijalar == []:
        matnlar.append(
            "Ish tajribasi va loyihalarda o'lchanadigan natija topilmadi. Haqiqiy "
            "raqam bo'lsa qo'shing: necha foiz, necha foydalanuvchi, qancha vaqt."
        )
    if sifat.sanasiz:
        matnlar.append("Ish tajribasida sana yo'q. Har bir ish uchun boshlangan va tugagan oy-yilni yozing.")
    elif len(sifat.sana_formatlari) > 1:
        matnlar.append(
            f"Tajriba va loyihalarda sanalar har xil yozilgan ({', '.join(sifat.sana_formatlari)}). "
            "Hammasini bir xil formatda yozing, masalan: 03.2024."
        )
    elif sifat.sana_formatlari == ["faqat yil"]:
        matnlar.append("Tajriba va loyihalarda faqat yil yozilgan. Oyini ham ko'rsating, masalan: 03.2024.")
    if sifat.sozlar < KAM_SOZ:
        matnlar.append(
            f"Rezyume juda qisqa ({sifat.sozlar} so'z). Vazifalaringiz va natijalaringizni batafsilroq yozing."
        )
    elif sifat.sozlar > KOP_SOZ:
        matnlar.append(f"Rezyume juda uzun ({sifat.sozlar} so'z). Vakansiyaga aloqasi yo'q qismlarni qisqartiring.")
    return [Tavsiya("sifat", matn) for matn in matnlar]
