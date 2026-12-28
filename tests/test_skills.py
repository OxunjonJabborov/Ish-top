import pytest

from rezyume.skills import extract_skills


def test_sinonim_va_tartib():
    matn = "Backend: Python, DRF, Postgres, Docker-compose"
    assert extract_skills(matn) == [
        "Python", "Django REST Framework", "PostgreSQL", "Docker Compose",
    ]


@pytest.mark.parametrize(
    "matn, konikma",
    [
        ("Python'da 2 yil tajriba", "Python"),
        ("Pythonda loyihalar", "Python"),
        ("Djangoni o'rgandim", "Django"),
        ("Python’da ishlayman", "Python"),  # boshqa apostrof
        ("Докерда ишлаганман", "Docker"),  # kirill
        ("RESTful API yozganman", "REST API"),
    ],
)
def test_qoshimcha_va_yozuvlar(matn, konikma):
    assert konikma in extract_skills(matn)


def test_uzun_variant_joyni_egallaydi():
    assert extract_skills("CI: GitHub Actions") == ["GitHub Actions"]
    assert extract_skills("Docker Compose") == ["Docker Compose"]


def test_ichma_ich_nomlar_aralashmaydi():
    natija = extract_skills("PostgreSQL, MySQL, C++, C#")
    assert natija == ["PostgreSQL", "MySQL", "C++", "C#"]
    assert "SQL" not in natija and "C" not in natija


def test_katta_harfli_qisqa_nomlar():
    assert extract_skills("Tillar: C, C++") == ["C", "C++"]
    assert extract_skills("OOP va SOLID tamoyillari") == ["OOP", "SOLID"]
    assert extract_skills("a solid team, click the button") == []


def test_havola_konikma_emas():
    assert extract_skills("github.com/ali-valiyev") == []
    assert extract_skills("Git, GitHub") == ["Git", "GitHub"]


def test_soz_ichida_topilmaydi():
    assert extract_skills("javascript") == ["JavaScript"]  # Java emas
    assert extract_skills("Gitarist, excellent, reaction") == []


def test_takrorsiz():
    assert extract_skills("Python, python, PYTHON") == ["Python"]


def test_bosh_matn():
    assert extract_skills("") == []


def test_async_python_asyncio():
    assert extract_skills("async Python bilan ishlaganman") == ["asyncio", "Python"]
    assert extract_skills("async/await") == []


def test_github_faqat_konikmalar_bolimida():
    rezyume = """LINKS GitHub, LinkedIn
EXPERIENCE
Hisobotlar Excel'ga eksport qilinadi, kod GitHub'da
SKILLS
Python, Docker"""
    assert extract_skills(rezyume) == ["Python", "Docker"]

    bolimda = rezyume + ", GitHub, Excel"
    assert extract_skills(bolimda) == ["GitHub", "Microsoft Excel", "Python", "Docker"]


def test_bolim_yoq_bolsa_hammasi_sanaladi():
    assert extract_skills("GitHub va Excel") == ["GitHub", "Microsoft Excel"]


@pytest.mark.parametrize("matn, kutilgan", [
    ("Postman, Windows", ["Postman", "Windows"]),
    ("Apache Kafka va RabbitMQ'da", ["Kafka", "RabbitMQ"]),
    ("MS SQL Server", ["Microsoft SQL Server"]),
    ("React Native, Node.js", ["React Native", "Node.js"]),
    ("ASP.NET va .NET", ["ASP.NET", ".NET"]),
    ("time windows, rust, dart, example.net", []),
])
def test_kengaytirilgan_lugat(matn, kutilgan):
    assert extract_skills(matn) == kutilgan
