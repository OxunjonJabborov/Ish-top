"""Kontakt va bo'limlarni topish sifatini golden dataset'da tekshiradi.

Ishga tushirish (loyiha ildizidan):
    python scripts/check_golden.py

Har bir rezyume va maydon uchun kod natijasini qo'lda belgilangan
"to'g'ri javob" bilan solishtiradi. Kontaktlar uchun aniqlik (accuracy),
bo'limlar uchun precision va recall chiqaradi.
"""

import json
import sys
import time
from pathlib import Path

ILDIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ILDIZ / "src"))

from rezyume.contacts import extract_contacts  # noqa: E402
from rezyume.pdf import extract_text  # noqa: E402
from rezyume.sections import split_sections  # noqa: E402

GOLDEN = ILDIZ / "data" / "golden"
MAYDONLAR = ["email", "phone", "linkedin", "github", "telegram", "location"]
BOLIMLAR = {"summary", "experience", "education", "skills", "projects", "languages"}


def main() -> int:
    jsonlar = sorted(GOLDEN.glob("*.json"))
    if not jsonlar:
        print("data/golden ichida JSON fayl topilmadi.")
        return 1

    togri = {m: 0 for m in MAYDONLAR}
    tp = fp = fn = 0  # bo'limlar: to'g'ri, ortiqcha, tushib qolgan
    vaqtlar = []

    for fayl in jsonlar:
        javob = json.loads(fayl.read_text(encoding="utf-8"))
        boshlanish = time.perf_counter()
        matn = extract_text(GOLDEN / javob["fayl"])
        natija = extract_contacts(matn)
        bolimlar = split_sections(matn).keys() & BOLIMLAR
        vaqtlar.append((time.perf_counter() - boshlanish) * 1000)

        print(f"\n{javob['fayl']}  [{javob.get('holat', '?')}]")
        for maydon in MAYDONLAR:
            kutilgan = javob["contacts"][maydon]
            topilgan = natija[maydon]
            if topilgan == kutilgan:
                togri[maydon] += 1
                print(f"  ✅ {maydon}")
            else:
                print(f"  ❌ {maydon}: kutilgan={kutilgan!r}, topilgan={topilgan!r}")

        kutilgan = set(javob["sections"])
        ortiqcha, tushgan = bolimlar - kutilgan, kutilgan - bolimlar
        tp += len(bolimlar & kutilgan)
        fp += len(ortiqcha)
        fn += len(tushgan)
        if ortiqcha or tushgan:
            print(f"  ❌ sections: ortiqcha={sorted(ortiqcha)}, tushgan={sorted(tushgan)}")
        else:
            print("  ✅ sections")

    jami = len(jsonlar)
    print(f"\n=== Natija ({jami} ta rezyume) ===")
    for maydon in MAYDONLAR:
        print(f"  {maydon:9} {togri[maydon]}/{jami}  ({togri[maydon] / jami:.0%})")
    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0
    print(f"  sections  precision {precision:.0%}, recall {recall:.0%}")
    print(f"  eng sekin: {max(vaqtlar):.0f} ms (PDF o'qish + tahlil)")

    hammasi_togri = all(togri[m] == jami for m in MAYDONLAR) and not (fp or fn)
    return 0 if hammasi_togri else 1


if __name__ == "__main__":
    sys.exit(main())
