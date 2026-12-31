import pytest

from rezyume.advice import explain_score, recommend
from rezyume.scoring import KERAKLI_BOLIMLAR, KERAKLI_KONTAKTLAR, score_resume
from rezyume.vacancy import Vakansiya

# To'qima rezyume: hamma bo'lim va kontakt bor
REZYUME = """Ali Valiyev
Python Developer
ali.valiyev@example.com
+998 90 123 45 67

Summary
Backend dasturchi.

Experience
Django'da ichki tizim yozdim.

Education
Toshkent universiteti

Skills
Python, Django, PostgreSQL, Docker
"""


def test_tushuntirish_hamma_qismlar():
    baho = score_resume(REZYUME, Vakansiya(["Python", "Redis"], ["Docker"]))
    assert explain_score(baho) == [
        "O'rtacha moslik: 100 dan 65 ball.",
        "Majburiy ko'nikmalar: 2 tadan 1 tasi bor, 35/70 ball. Bor: Python. Topilmadi: Redis.",
        "Qo'shimcha ko'nikmalar: 1 tadan 1 tasi bor, 15/15 ball. Bor: Docker.",
        "Rezyume bo'limlari: 4 tadan 4 tasi bor, 10/10 ball. Bor: Qisqacha ma'lumot (Summary); "
        "Ish tajribasi (Experience); Ta'lim (Education); Ko'nikmalar (Skills).",
        "Kontaktlar: 2 tadan 2 tasi bor, 5/5 ball. Bor: Email; Telefon.",
    ]


def test_soralmagan_qism_tushuntirilmaydi():
    baho = score_resume(REZYUME, Vakansiya(["Python"], []))
    assert not any("Qo'shimcha" in q for q in explain_score(baho))


def test_kasr_ball_bitta_xona_bilan():
    baho = score_resume(REZYUME, Vakansiya(["Python", "Redis", "AWS"], ["Docker"]))
    assert "23.3/70 ball" in explain_score(baho)[1]


def test_kamchilik_yoq_bolsa_tavsiya_ham_yoq():
    baho = score_resume(REZYUME, Vakansiya(["Python"], ["Docker"]))
    assert recommend(baho) == []


def test_tavsiyalar_muhimlik_tartibida():
    baho = score_resume("Python", Vakansiya(["Redis"], ["Docker"]))
    qismlar = [t.qism for t in recommend(baho)]
    assert qismlar == (
        ["majburiy", "qoshimcha"]
        + ["bolimlar"] * len(KERAKLI_BOLIMLAR)
        + ["kontaktlar"] * len(KERAKLI_KONTAKTLAR)
    )


@pytest.mark.parametrize("matn", ["", "Python", REZYUME])
def test_foydalar_yigindisi_yetishmagan_ballga_teng(matn):
    baho = score_resume(matn, Vakansiya(["Python", "Redis", "AWS"], ["Go"]))
    yetishmagan = 100 - sum(q.ball for q in baho.qismlar.values())
    assert sum(t.foyda for t in recommend(baho)) == pytest.approx(yetishmagan)


def test_muqobil_talab_bitta_tavsiya():
    baho = score_resume(REZYUME, Vakansiya([("Java", "Go")], []))
    [tavsiya] = recommend(baho)
    assert "Java yoki Go talab qilingan" in tavsiya.matn
    assert tavsiya.foyda == 85


def test_yashirin_github_oxirida_va_ballsiz():
    baho = score_resume(REZYUME, Vakansiya(["Redis"], []))
    tavsiyalar = recommend(baho, {"github": "github.com/ali"})
    assert [t.qism for t in tavsiyalar] == ["majburiy", "kontaktlar"]
    assert "github.com/ali" in tavsiyalar[-1].matn
    assert tavsiyalar[-1].foyda == 0


def test_yashirin_email_bir_marta_chiqadi():
    matn = REZYUME.replace("ali.valiyev@example.com\n", "")
    baho = score_resume(matn, Vakansiya(["Python"], []))
    [tavsiya] = recommend(baho, {"email": "ali.valiyev@example.com"})
    assert "faqat havola ortida" in tavsiya.matn
    assert tavsiya.foyda == 2.5
