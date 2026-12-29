"""Matndan ko'nikmalarni lug'at va sinonimlar orqali topish.

    "DRF va Pythonda tajriba"  ->  ["Django REST Framework", "Python"]

Qoidalar:
    - Kichik-katta harf farq qilmaydi; faqat KATTA_HARFLI to'plamdagi
      qisqa yoki umumiy so'zlar ("C", "SOLID", "Click") aynan yozilganda topiladi.
    - Uzun variant birinchi tekshiriladi va o'z joyini "egallaydi":
      "GitHub Actions" ichidagi "GitHub" alohida sanalmaydi.
    - O'zbekcha qo'shimchalar ruxsat etiladi: Python'da, Pythonda, Djangoni.
    - Havoladagi nom ("github.com/ali") ko'nikma hisoblanmaydi.
    - GitHub va Excel ko'pincha havola yorlig'i yoki natija sifatida tilga
      olinadi ("GitHub · 2026", "Excel'ga eksport"). Rezyumeda ko'nikmalar
      bo'limi bo'lsa, ular faqat shu bo'limda topilganda sanaladi.
"""

import re

from rezyume.kirill import cyrillic_to_latin
from rezyume.normalize import normalize_letters
from rezyume.sections import split_sections

# Asosiy nom -> yozilish variantlari (kichik harfda).
# Yangi ko'nikma yoki sinonim uchrasa, faqat shu jadvalga qo'shiladi.
LUGAT = {
    # Dasturlash tillari
    "Python": ["python", "python3"],
    "JavaScript": ["javascript", "java script"],
    "TypeScript": ["typescript"],
    "Java": ["java"],
    "Kotlin": ["kotlin"],
    "C": ["C"],
    "C++": ["c++", "cpp"],
    "C#": ["c#"],
    "Go": ["golang"],
    "PHP": ["php"],
    "Rust": ["Rust"],
    "Dart": ["Dart"],
    "SQL": ["sql"],
    "HTML": ["html", "html5"],
    "CSS": ["css", "css3"],
    "Bash": ["bash", "shell scripting"],
    # Backend freymvorklar va kutubxonalar
    "Django": ["django"],
    "Django REST Framework": ["django rest framework", "drf", "django rest"],
    "Django ORM": ["django orm"],
    "FastAPI": ["fastapi", "fast api"],
    "Flask": ["flask"],
    "Celery": ["celery"],
    "SQLAlchemy": ["sqlalchemy"],
    "Alembic": ["alembic"],
    "Pydantic": ["pydantic"],
    "asyncio": ["asyncio"],
    "aiogram": ["aiogram"],
    "Click": ["Click"],
    "Pytest": ["pytest"],
    "Unit Testing": ["unit testing", "unit tests", "unit test"],
    "Sphinx": ["sphinx"],
    "Selenium": ["selenium"],
    "Node.js": ["node.js", "nodejs"],
    "NestJS": ["nestjs", "nest.js"],
    "Laravel": ["laravel"],
    "Spring Boot": ["spring boot"],
    "ASP.NET": ["asp.net"],
    ".NET": [".net"],
    # Frontend va mobil
    "React": ["react", "react.js", "reactjs"],
    "React Native": ["react native"],
    "Next.js": ["next.js", "nextjs"],
    "Angular": ["angular"],
    "Tailwind CSS": ["tailwind css", "tailwind"],
    "Flutter": ["flutter"],
    "Vue.js": ["vue.js", "vuejs", "vue"],
    "Pinia": ["pinia"],
    "Bootstrap": ["bootstrap"],
    "Jetpack Compose": ["jetpack compose"],
    "Firebase": ["firebase"],
    # Ma'lumotlar bazalari
    "PostgreSQL": ["postgresql", "postgres"],
    "MySQL": ["mysql"],
    "SQLite": ["sqlite"],
    "MongoDB": ["mongodb"],
    "Redis": ["redis"],
    "Microsoft SQL Server": ["microsoft sql server", "ms sql server", "sql server", "mssql"],
    "ClickHouse": ["clickhouse"],
    "Elasticsearch": ["elasticsearch", "elastic search"],
    # Xabar navbatlari
    "Kafka": ["apache kafka", "kafka"],
    "RabbitMQ": ["rabbitmq", "rabbit mq"],
    # API va protokollar
    "REST API": ["rest api", "rest apis", "restful api", "restful apis", "restful"],
    "GraphQL": ["graphql"],
    "WebSocket": ["websocket", "websockets", "web socket", "web sockets"],
    "JWT": ["jwt"],
    "gRPC": ["grpc"],
    "Postman": ["postman"],
    "Swagger": ["swagger"],
    "DNS": ["DNS"],
    "TLS": ["TLS", "SSL/TLS"],
    "SSH": ["SSH"],
    # DevOps va bulut
    "Docker": ["docker", "doker"],  # "Докер" -> "doker"
    "Docker Compose": ["docker compose", "docker-compose"],
    "Kubernetes": ["kubernetes", "k8s"],
    "CI/CD": ["ci/cd", "ci / cd"],
    "GitHub Actions": ["github actions"],
    "Jenkins": ["jenkins"],
    "Nginx": ["nginx"],
    "Linux": ["linux"],
    "Unix": ["unix"],
    "Windows": ["Windows"],
    "systemd": ["systemd"],
    "AWS": ["aws", "amazon web services"],
    "DigitalOcean": ["digitalocean", "digital ocean"],
    "Oracle Cloud": ["oracle cloud"],
    "Google Cloud": ["google cloud platform", "google cloud", "gcp"],
    "Azure": ["microsoft azure", "azure"],
    "Terraform": ["terraform"],
    "Ansible": ["ansible"],
    "Prometheus": ["prometheus"],
    "Grafana": ["grafana"],
    # Versiya nazorati va jamoaviy ish
    "Git": ["git"],
    "GitHub": ["github"],
    "GitLab": ["gitlab"],
    "Jira": ["jira"],
    "Trello": ["trello"],
    "Agile": ["agile"],
    "Scrum": ["scrum"],
    "Kanban": ["kanban"],
    # Tahlil va ofis
    "Microsoft Excel": ["microsoft excel", "ms excel", "excel"],
    "Power BI": ["power bi", "powerbi"],
    "Tableau": ["tableau"],
    "Oracle APEX": ["oracle apex"],
    "Statistical Analysis": ["statistical analysis", "statistik tahlil"],
    # Nazariya
    "OOP": ["OOP"],
    "SOLID": ["SOLID"],
    "Data Structures and Algorithms": [
        "data structures and algorithms", "data structures & algorithms", "DSA",
    ],
    # To'lov tizimlari
    "Payme": ["payme"],
}

# Faqat aynan shu ko'rinishda yozilganda topiladigan variantlar:
# kichik harfda oddiy so'z bo'lib qolishi mumkin ("click", "solid", "c").
KATTA_HARFLI = {
    "C", "Click", "SOLID", "OOP", "DNS", "TLS", "SSL/TLS", "SSH", "DSA",
    "Rust", "Dart", "Windows",
}

# Oddiy variant bilan ifodalab bo'lmaydiganlar (tayyor regex).
# "async Python" -> asyncio, lekin "Python" ham alohida topilishi kerak.
MAXSUS = {"asyncio": [r"(?<![\w+#])async(?=\s+python\b)"]}

# Ko'nikmalar bo'limi bo'lsa, faqat o'sha yerda sanaladiganlar.
FAQAT_BOLIMDA = {"GitHub", "Microsoft Excel"}

# Ko'nikma nomidan keyin keladigan o'zbekcha qo'shimchalar.
QOSHIMCHALAR = [
    "dagi", "dan", "da", "ni", "ning", "ga", "larni", "larda", "lar", "chi",
]

_QOSHIMCHA = "(?:'?(?:" + "|".join(QOSHIMCHALAR) + r")\b)"


def _naqsh(variant: str) -> re.Pattern:
    """Variant uchun regex: chap-o'ngda harf/raqam bo'lmasin, qo'shimcha mumkin."""
    tana = re.escape(variant).replace(r"\ ", r"\s+")
    # "C" + "da" kabi juda qisqa so'zlarga qo'shimcha qo'shilmaydi.
    oxiri = rf"(?=[^\w+#]|$|{_QOSHIMCHA})" if len(variant) > 2 else r"(?![\w+#])"
    # "github.com/ali" havola, ko'nikma emas
    oxiri += r"(?!\.\w)"
    bayroq = 0 if variant in KATTA_HARFLI else re.IGNORECASE
    return re.compile(rf"(?<![\w+#]){tana}{oxiri}", bayroq)


# (naqsh, asosiy nom) — uzun variantlar oldinda
_NAQSHLAR = [
    (_naqsh(v), nom)
    for nom, v in sorted(
        ((nom, v) for nom, variantlar in LUGAT.items() for v in variantlar),
        key=lambda juft: -len(juft[1]),
    )
] + [
    (re.compile(naqsh, re.IGNORECASE), nom)
    for nom, naqshlar in MAXSUS.items() for naqsh in naqshlar
]


def find_skills(matn: str) -> list[tuple[int, int, str]]:
    """Normallashtirilgan matndagi ko'nikmalar o'rni: (boshi, oxiri, nom)."""
    band = [False] * len(matn)
    topilgan: list[tuple[int, int, str]] = []

    for naqsh, nom in _NAQSHLAR:
        for m in naqsh.finditer(matn):
            if any(band[m.start():m.end()]):
                continue
            band[m.start():m.end()] = [True] * (m.end() - m.start())
            topilgan.append((m.start(), m.end(), nom))
    return sorted(topilgan)


def _topish(matn: str) -> list[str]:
    """Normallashtirilgan matndan ko'nikmalarni birinchi uchragan tartibida topadi."""
    natija: list[str] = []
    for _, _, nom in find_skills(matn):
        if nom not in natija:
            natija.append(nom)
    return natija


def extract_skills(matn: str) -> list[str]:
    """Matndagi ko'nikmalarni birinchi uchragan tartibida qaytaradi (takrorsiz)."""
    matn = normalize_letters(cyrillic_to_latin(matn))
    natija = _topish(matn)

    bolim = split_sections(matn).get("skills")
    if bolim is not None:
        bolimdagilar = set(_topish(bolim))
        natija = [n for n in natija if n not in FAQAT_BOLIMDA or n in bolimdagilar]
    return natija
