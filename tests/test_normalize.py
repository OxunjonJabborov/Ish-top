import pytest

from rezyume.normalize import normalize_letters


@pytest.mark.parametrize("soz, javob", [
    # apostrof variantlari
    ("O`zbekiston", "O'zbekiston"),
    ("oʻzbek", "o'zbek"),
    ("g‘alaba", "g'alaba"),
    ("ma`lumot", "ma'lumot"),
    # yangi alifbo, kichik harflar
    ("özbek", "o'zbek"),
    ("ğalaba", "g'alaba"),
    ("işçi", "ishchi"),
    # yangi alifbo, katta harflar
    ("Özbekiston", "O'zbekiston"),
    ("Şahar", "Shahar"),
    ("ŞAHAR", "SHAHAR"),
    ("ÇÖL", "CHO'L"),
    ("AŞ.", "ASH."),
    ("Ş", "Sh"),
    ("TÖŞ", "TO'SH"),  # Ş oldida apostrof turibdi
    # Unicode: O + nuqtalar (ikki belgi)
    ("Özbek", "O'zbek"),
    # o'zgarmasligi kerak
    ("Python", "Python"),
    ("Bash va SSH", "Bash va SSH"),
    ("", ""),
])
def test_normalize_letters(soz, javob):
    assert normalize_letters(soz) == javob
