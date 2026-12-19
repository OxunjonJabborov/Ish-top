"""Kontaktlarni topish sifatini golden dataset'da tekshiradi.

Ishga tushirish (loyiha ildizidan):
    python scripts/check_golden.py

Har bir rezyume va maydon uchun kod natijasini qo'lda belgilangan
"to'g'ri javob" bilan solishtiradi va aniqlikni (accuracy) chiqaradi.
"""

import json
import sys
import time
from pathlib import Path

ILDIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ILDIZ / "src"))

from rezyume.contacts import extract_contacts  # noqa: E402
from rezyume.pdf import extract_text  # noqa: E402

GOLDEN = ILDIZ / "data" / "golden"
MAYDONLAR = ["email", "phone", "linkedin", "github", "telegram", "location"]


def main() -> int:
    jsonlar = sorted(GOLDEN.glob("*.json"))
    if not jsonlar:
        print("data/golden ichida JSON fayl topilmadi.")
        return 1

    togri = {m: 0 for m in MAYDONLAR}
    vaqtlar = []

    for fayl in jsonlar:
        javob = json.loads(fayl.read_text(encoding="utf-8"))
        boshlanish = time.perf_counter()
        natija = extract_contacts(extract_text(GOLDEN / javob["fayl"]))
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

    jami = len(jsonlar)
    print(f"\n=== Natija ({jami} ta rezyume) ===")
    for maydon in MAYDONLAR:
        print(f"  {maydon:9} {togri[maydon]}/{jami}  ({togri[maydon] / jami:.0%})")
    print(f"  eng sekin: {max(vaqtlar):.0f} ms (PDF o'qish + kontaktlar)")

    return 0 if all(togri[m] == jami for m in MAYDONLAR) else 1


if __name__ == "__main__":
    sys.exit(main())
