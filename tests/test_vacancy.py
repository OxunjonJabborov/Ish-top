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
