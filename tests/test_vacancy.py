import pytest

from rezyume.vacancy import Vakansiya, analyze_vacancy


def test_ozbekcha_sarlavhalar():
    matn = """Python dasturchi
📌 Talablar:
- Django va DRF bilan 2 yil tajriba
- PostgreSQL
Afzalliklar:
- Docker
- Redis
Biz taklif qilamiz:
- AWS kurslari
"""
    v = analyze_vacancy(matn)
    assert v.majburiy == ["Python", "Django", "Django REST Framework", "PostgreSQL"]
    assert v.qoshimcha == ["Docker", "Redis"]


def test_inglizcha_markdown_sarlavhalar():
    matn = """**Requirements:**
* Python, FastAPI
**Nice to have**
* Kubernetes
## Benefits
* GitLab trainings
"""
    v = analyze_vacancy(matn)
    assert v == Vakansiya(["Python", "FastAPI"], ["Kubernetes"])


def test_kirill():
    v = analyze_vacancy("Талаблар:\nPython\nАфзалликлар:\nДокер")
    assert v == Vakansiya(["Python"], ["Docker"])


@pytest.mark.parametrize(
    "gap",
    [
        "Docker bo'lsa yaxshi",
        "Docker bilan ishlash afzallik bo‘ladi",
        "Docker shart emas",
        "Docker talab qilinmaydi",
        "Docker is a plus",
        "Docker is not required",
        "Experience with Docker is preferred",
        "Docker (plyus)",
        "- Plus: Docker",
    ],
)
def test_qoshimcha_belgilari(gap):
    v = analyze_vacancy(f"Talablar:\n{gap}\n- Python")
    assert v == Vakansiya(["Python"], ["Docker"])


def test_ikki_xil_belgi_bitta_gapda():
    v = analyze_vacancy("Python, Django shart, Docker, Redis bo'lsa yaxshi")
    assert v == Vakansiya(["Python", "Django"], ["Docker", "Redis"])
    v = analyze_vacancy("Python kerak, lekin Docker shart emas")
    assert v == Vakansiya(["Python"], ["Docker"])


def test_belgi_faqat_oz_gapiga_tegishli():
    v = analyze_vacancy("Docker is a plus. Vue.js va Python bilan ishlaysiz.")
    assert v == Vakansiya(["Vue.js", "Python"], ["Docker"])


def test_qavs_ichidagi_belgi():
    v = analyze_vacancy("Python, Django, Docker (plus), Git")
    assert v == Vakansiya(["Python", "Django", "Git"], ["Docker"])
    v = analyze_vacancy("Python (Docker is a plus)")
    assert v == Vakansiya(["Python"], ["Docker"])


def test_belgi_sarlavhadan_ustun():
    v = analyze_vacancy("Afzalliklar:\nRedis\nGit majburiy")
    assert v == Vakansiya(["Git"], ["Redis"])


def test_ikkala_royxatda_majburiy_qoladi():
    v = analyze_vacancy("Bonus: Python, Docker\nTalablar: Python")
    assert v == Vakansiya(["Python"], ["Docker"])


def test_bir_qatorli_malumot_keyingi_qatorga_otmaydi():
    v = analyze_vacancy("Manzil: Toshkent\nPython dasturchi kerak")
    assert v == Vakansiya(["Python"], [])


def test_plus_years_qoshimcha_emas():
    assert analyze_vacancy("3 plus years of Python").majburiy == ["Python"]


@pytest.mark.parametrize("matn", ["", "Sotuvchi kerak"])
def test_konikmasiz_vakansiya(matn):
    assert analyze_vacancy(matn) == Vakansiya()


@pytest.mark.parametrize(
    ("gap", "majburiy"),
    [
        ("PostgreSQL yoki MySQL", [("PostgreSQL", "MySQL")]),
        ("Django'da yoki Flask'da tajriba", [("Django", "Flask")]),
        ("Django (yoki Flask) bilan ishlash", [("Django", "Flask")]),
        ("Java dasturlash tili yoki Python", [("Java", "Python")]),
        ("React and/or Angular", [("React", "Angular")]),
        ("PostgreSQL ёки MySQL", [("PostgreSQL", "MySQL")]),
        ("Django yoki Flask yoki FastAPI", [("Django", "Flask", "FastAPI")]),
        ("Python, Django yoki Flask", ["Python", ("Django", "Flask")]),
        ("Django, Flask, or FastAPI", [("Django", "Flask", "FastAPI")]),
        ("Django, Flask, FastAPI freymvorklaridan biri", [("Django", "Flask", "FastAPI")]),
        ("One of: Django, Flask", [("Django", "Flask")]),
        ("Python and one of the following: Django, Flask", ["Python", ("Django", "Flask")]),
        ("Python va Django, Flask'dan kamida biri", ["Python", ("Django", "Flask")]),
        ("Yetakchi kompaniyalardan biri Python, Django dasturchi qidiryapti", ["Python", "Django"]),
        ("One of the leading companies: Python, Django", ["Python", "Django"]),
        ("Python yoki texnik ta'lim, Docker", ["Python", "Docker"]),
        ("Python va Docker", ["Python", "Docker"]),
    ],
)
def test_muqobil_talablar(gap, majburiy):
    assert analyze_vacancy(f"Talablar:\n- {gap}") == Vakansiya(majburiy, [])


def test_muqobil_qoshimcha():
    v = analyze_vacancy("Python shart, Docker yoki Kubernetes bo'lsa yaxshi")
    assert v == Vakansiya(["Python"], [("Docker", "Kubernetes")])


def test_alohida_shart_muqobilni_qamrab_oladi():
    v = analyze_vacancy("Talablar:\n- Python yoki Java\n- Python\nAfzalliklar:\n- Python yoki Go")
    assert v == Vakansiya(["Python"], [])


def test_takror_muqobil_bir_marta():
    v = analyze_vacancy("Talablar:\n- PostgreSQL yoki MySQL\n- MySQL yoki PostgreSQL")
    assert v == Vakansiya([("PostgreSQL", "MySQL")], [])
