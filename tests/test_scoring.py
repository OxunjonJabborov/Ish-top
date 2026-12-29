import pytest

from rezyume.scoring import VAZNLAR, Baho, KonikmaYoq, Qism, score_resume
from rezyume.vacancy import Vakansiya, analyze_vacancy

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


def test_toliq_mos():
    baho = score_resume(REZYUME, Vakansiya(["Python", "Django"], ["Docker"]))
    assert baho.ball == 100
    assert baho.daraja == "yuqori"
    assert all(not q.yetishmagan for q in baho.qismlar.values())


def test_topilgan_va_yetishmagan_vakansiya_tartibida():
    baho = score_resume(REZYUME, Vakansiya(["Redis", "Django", "AWS", "Python"], ["Docker"]))
    majburiy = baho.qismlar["majburiy"]
    assert majburiy.topilgan == ["Django", "Python"]
    assert majburiy.yetishmagan == ["Redis", "AWS"]
    assert majburiy.ball == 35
    assert baho.ball == 65
    assert baho.daraja == "o'rtacha"


def test_hamma_majburiy_bor_bolsa_doim_yuqori():
    baho = score_resume("Python", Vakansiya(["Python"], ["Docker"]))
    assert baho.ball == 70
    assert baho.daraja == "yuqori"


def test_majburiy_yoq_bolsa_doim_past():
    baho = score_resume(REZYUME, Vakansiya(["Java"], ["Docker"]))
    assert baho.ball == 30
    assert baho.daraja == "past"


def test_qoshimcha_soralmagan_bolsa_vazni_majburiyga_otadi():
    baho = score_resume(REZYUME, Vakansiya(["Python", "Java"], []))
    assert baho.qismlar["majburiy"].maks == 85
    assert baho.qismlar["qoshimcha"].maks == 0
    assert baho.ball == 58  # 42.5 + 10 + 5 = 57.5


def test_majburiy_soralmagan_bolsa_vazni_qoshimchaga_otadi():
    baho = score_resume(REZYUME, Vakansiya([], ["Docker"]))
    assert baho.qismlar["qoshimcha"].maks == 85
    assert baho.ball == 100


def test_vakansiyada_konikma_yoq():
    with pytest.raises(KonikmaYoq):
        score_resume(REZYUME, Vakansiya())


def test_bolim_va_kontakt_yetishmasa():
    matn = REZYUME.replace("+998 90 123 45 67\n", "").replace("Summary\n", "")
    baho = score_resume(matn, Vakansiya(["Python"], ["Docker"]))
    assert baho.qismlar["bolimlar"].yetishmagan == ["summary"]
    assert baho.qismlar["kontaktlar"].yetishmagan == ["phone"]
    assert baho.ball == 95


def test_bosh_rezyume():
    baho = score_resume("", Vakansiya(["Python"], ["Docker"]))
    assert baho.ball == 0
    assert baho.daraja == "past"


def test_vaznlar_yigindisi_100():
    assert sum(VAZNLAR.values()) == 100


@pytest.mark.parametrize(
    ("ball", "daraja"),
    [(0, "past"), (39, "past"), (40, "o'rtacha"), (69, "o'rtacha"), (70, "yuqori"), (100, "yuqori")],
)
def test_daraja_chegaralari(ball, daraja):
    baho = Baho({"majburiy": Qism("majburiy", ball, ["Python"], [])})
    assert (baho.ball, baho.daraja) == (ball, daraja)


def test_kirillcha_rezyume_va_vakansiya_matni():
    vakansiya = analyze_vacancy("Талаблар:\nPython, Django\nАфзалликлар:\nRedis")
    baho = score_resume("Кўникмалар\nPython ва Django", vakansiya)
    assert baho.qismlar["majburiy"].yetishmagan == []
    assert baho.qismlar["qoshimcha"].yetishmagan == ["Redis"]


def test_muqobil_talabdan_bittasi_yetarli():
    baho = score_resume(REZYUME, Vakansiya(["Python", ("MySQL", "PostgreSQL")], []))
    assert baho.qismlar["majburiy"].topilgan == ["Python", "PostgreSQL"]
    assert baho.ball == 100


def test_muqobil_talab_bajarilmasa_bitta_kamchilik():
    baho = score_resume(REZYUME, Vakansiya(["Python", ("Java", "Go")], ["Docker"]))
    majburiy = baho.qismlar["majburiy"]
    assert majburiy.yetishmagan == ["Java yoki Go"]
    assert majburiy.ball == 35
