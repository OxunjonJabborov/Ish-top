"""Kontakt, bo'lim va ko'nikmalarni topish sifatini golden dataset'da tekshiradi.

Ishga tushirish (loyiha ildizidan):
    python scripts/check_golden.py

Har bir rezyume va maydon uchun kod natijasini qo'lda belgilangan
"to'g'ri javob" bilan solishtiradi. Kontaktlar uchun aniqlik (accuracy),
bo'limlar va ko'nikmalar uchun precision va recall chiqaradi.
Ko'nikmalar hali chiqish kodiga ta'sir qilmaydi (faqat o'lchanadi).
"""

import json
import math
import sys
import time
from pathlib import Path

ILDIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ILDIZ / "src"))

from rezyume.contacts import extract_contacts, hidden_contacts  # noqa: E402
from rezyume.pdf import read_pdf  # noqa: E402
from rezyume.quality import check_quality  # noqa: E402
from rezyume.sections import split_sections  # noqa: E402
from rezyume.skills import extract_skills  # noqa: E402

TAKROR = 20  # tezlikni barqaror o'lchash uchun har rezyume necha marta tahlil qilinadi

GOLDEN = ILDIZ / "data" / "golden"
MAYDONLAR = ["email", "phone", "linkedin", "github", "telegram", "location"]
BOLIMLAR = {"summary", "experience", "education", "skills", "projects", "languages"}


def tahlil_vaqti(data: bytes) -> float:
    """Bitta rezyumening to'liq tahlili (PDF o'qish + hamma modullar), ms."""
    boshlanish = time.perf_counter()
    pdf = read_pdf(data)
    hidden_contacts(extract_contacts(pdf.matn), pdf.havolalar)
    split_sections(pdf.matn)
    extract_skills(pdf.matn)
    check_quality(pdf.matn)
    return (time.perf_counter() - boshlanish) * 1000


def main() -> int:
    jsonlar = sorted(GOLDEN.glob("*.json"))
    if not jsonlar:
        print("data/golden ichida JSON fayl topilmadi.")
        return 1

    togri = {m: 0 for m in MAYDONLAR}
    tp = fp = fn = 0  # bo'limlar: to'g'ri, ortiqcha, tushib qolgan
    ktp = kfp = kfn = 0  # ko'nikmalar uchun xuddi shunday
    vaqtlar = []

    for fayl in jsonlar:
        javob = json.loads(fayl.read_text(encoding="utf-8"))
        data = (GOLDEN / javob["fayl"]).read_bytes()
        pdf = read_pdf(data)
        matn = pdf.matn
        natija = extract_contacts(matn)
        yashirin = hidden_contacts(natija, pdf.havolalar)
        bolimlar = split_sections(matn).keys() & BOLIMLAR
        konikmalar = set(extract_skills(matn))
        sifat = check_quality(matn)
        vaqtlar.append(sorted(tahlil_vaqti(data) for _ in range(TAKROR)))

        print(f"\n{javob['fayl']}  [{javob.get('holat', '?')}]")
        for maydon in MAYDONLAR:
            kutilgan = javob["contacts"][maydon]
            topilgan = natija[maydon]
            if topilgan == kutilgan:
                togri[maydon] += 1
                print(f"  ✅ {maydon}")
            else:
                print(f"  ❌ {maydon}: kutilgan={kutilgan!r}, topilgan={topilgan!r}")

        if yashirin:  # golden'da belgilanmagan, faqat ma'lumot uchun
            print(f"  ℹ️ faqat havola ortida: {sorted(yashirin)}")

        # golden'da belgilanmagan, faqat ma'lumot uchun
        natijalar = "-" if sifat.natijalar is None else len(sifat.natijalar)
        sanalar = ", ".join(sifat.sana_formatlari) or "-"
        print(f"  ℹ️ sifat: {sifat.sozlar} so'z, sanalar: {sanalar}, raqamli natija: {natijalar}")

        kutilgan = set(javob["sections"])
        ortiqcha, tushgan = bolimlar - kutilgan, kutilgan - bolimlar
        tp += len(bolimlar & kutilgan)
        fp += len(ortiqcha)
        fn += len(tushgan)
        if ortiqcha or tushgan:
            print(f"  ❌ sections: ortiqcha={sorted(ortiqcha)}, tushgan={sorted(tushgan)}")
        else:
            print("  ✅ sections")

        kutilgan = set(javob.get("skills", []))
        ortiqcha, tushgan = konikmalar - kutilgan, kutilgan - konikmalar
        ktp += len(konikmalar & kutilgan)
        kfp += len(ortiqcha)
        kfn += len(tushgan)
        if ortiqcha or tushgan:
            print(f"  ❌ skills: ortiqcha={sorted(ortiqcha)}, tushgan={sorted(tushgan)}")
        else:
            print("  ✅ skills")

    jami = len(jsonlar)
    print(f"\n=== Natija ({jami} ta rezyume) ===")
    for maydon in MAYDONLAR:
        print(f"  {maydon:9} {togri[maydon]}/{jami}  ({togri[maydon] / jami:.0%})")
    precision = tp / (tp + fp) if tp + fp else 0
    recall = tp / (tp + fn) if tp + fn else 0
    print(f"  sections  precision {precision:.0%}, recall {recall:.0%}")
    kp = ktp / (ktp + kfp) if ktp + kfp else 0
    kr = ktp / (ktp + kfn) if ktp + kfn else 0
    print(f"  skills    precision {kp:.0%} (maqsad ≥95%), recall {kr:.0%} (maqsad ≥90%)")
    # Eng sekin rezyumening p95 vaqti (TAKROR marta o'lchashdan)
    p95 = max(v[math.ceil(0.95 * len(v)) - 1] for v in vaqtlar)
    print(f"  tezlik    p95 {p95:.0f} ms, eng sekin rezyume (maqsad < 300 ms)")

    hammasi_togri = all(togri[m] == jami for m in MAYDONLAR) and not (fp or fn)
    return 0 if hammasi_togri else 1


if __name__ == "__main__":
    sys.exit(main())
