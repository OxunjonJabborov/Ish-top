import pytest

from rezyume.kirill import cyrillic_to_latin


@pytest.mark.parametrize("soz, javob", [
    # oddiy so'zlar
    ("Ўзбекистон", "O'zbekiston"),
    ("Тошкент", "Toshkent"),
    ("ғалаба", "g'alaba"),
    ("Қорақалпоғистон", "Qoraqalpog'iston"),
    ("ҳаёт", "hayot"),
    # е: ye yoki e
    ("Ер", "Yer"),
    ("оила ва бое", "oila va boye"),
    ("Темир", "Temir"),
    # ц: s yoki ts
    ("цирк", "sirk"),
    ("милиция", "militsiya"),
    # ъ va ь
    ("маъно", "ma'no"),
    ("компьютер", "kompyuter"),
    # katta harflar
    ("ТОШКЕНТ", "TOSHKENT"),
    ("ШАҲАР", "SHAHAR"),
    ("Шаҳар", "Shahar"),
    ("ЎЗБЕК", "O'ZBEK"),
    ("Ёз", "Yoz"),
    # kirill bo'lmagan matn o'zgarmaydi
    ("Python 3.12", "Python 3.12"),
    ("", ""),
])
def test_cyrillic_to_latin(soz, javob):
    assert cyrillic_to_latin(soz) == javob
