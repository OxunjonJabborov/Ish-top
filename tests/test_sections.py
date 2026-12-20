import pytest

from rezyume.sections import split_sections

REZYUME = """Ali Valiyev
Python Developer
SUMMARY
Backend developer with strong communication
skills
WORK EXPERIENCE
Example LLC 2023 - Present
Education:
Example University
Technical Skills
Languages: Python, C++
Databases: PostgreSQL
LANGUAGES
Uzbek, English"""


def test_toliq_rezyume():
    assert split_sections(REZYUME) == {
        "summary": "Backend developer with strong communication\nskills",
        "experience": "Example LLC 2023 - Present",
        "education": "Example University",
        "skills": "Languages: Python, C++\nDatabases: PostgreSQL",
        "languages": "Uzbek, English",
    }


@pytest.mark.parametrize(
    "qator, bolim",
    [
        ("SKILLS & TOOLS", "skills"),
        ("S U M M A R Y", "summary"),
        ("W O R K E X P E R I E N C E", "experience"),
        ("Ish tajribasi", "experience"),
        ("TA’LIM", "education"),
        ("Ko‘nikmalar", "skills"),
        ("Könikmalar", "skills"),  # yangi alifbo
        ("Кўникмалар", "skills"),  # kirill
        ("Таълим:", "education"),
        ("Лойиҳалар", "projects"),
    ],
)
def test_sarlavha_variantlari(qator, bolim):
    assert split_sections(f"Ali Valiyev\n{qator}\nmatn") == {bolim: "matn"}


@pytest.mark.parametrize(
    "qator, kutilgan",
    [
        ("SKILLS Python, Django", {"skills": "Python, Django"}),
        ("SKILLS SQL, HTML", {"skills": "SQL, HTML"}),
        ("TECHNICAL SKILLS Python", {"skills": "Python"}),
        ("Ko'nikmalar: Python", {"skills": "Python"}),
        ("LANGUAGES Uzbek — Native", {"languages": "Uzbek — Native"}),
    ],
)
def test_sarlavha_matn_bilan_bir_qatorda(qator, kutilgan):
    assert split_sections(qator) == kutilgan


@pytest.mark.parametrize(
    "qator",
    [
        "skills.",
        "Experience with Django and Docker",
        "Projects delivered on time",
        "EDUCATION CENTER",
        "",
    ],
)
def test_sarlavha_emas(qator):
    assert split_sections(qator) == {}


def test_sertifikatlar_oldingi_bolimga_qoshilmaydi():
    natija = split_sections("EDUCATION\nUniversity\nCERTIFICATES\nCoursera")
    assert natija == {"education": "University", "certificates": "Coursera"}


def test_takror_bolim_birlashadi():
    assert split_sections("SKILLS\nPython\nPROJECTS\nBot\nSKILLS\nGit") == {
        "skills": "Python\nGit",
        "projects": "Bot",
    }


def test_bosh_bolim_ham_qaytadi():
    assert split_sections("PROJECTS\nSKILLS\nGit") == {"projects": "", "skills": "Git"}
