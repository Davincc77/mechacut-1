"""energykit — bundle 152 (registre Grok S3 Host, regu bf62a512...7c92).

energy_class_eu : index -> classe, depuis les tables D'INTERVALLES des
reglements delegues, fermees dans le contrat. Les tables et conventions
de bornes ont ete prelevees le 29-11 dans les couches de texte des PDF
EUR-Lex officiels (CELEX 32019R2013, 32019R2014, 32019R2015, 32019R2016
et 32021R0340 — ce dernier remplacant la Table 1 de 2019/2016) :

  2019/2013  ecrans (EEIlabel)        borne basse inclue
  2019/2014  lave-linge (EEIw)        borne haute inclue
  2019/2015  sources lumineuses (etaTM) borne basse inclue
  2019/2016  menagers (EEI)           borne haute inclue — AVEC LE TROU
                                      publie 41 < EEI <= 42 (aucune
                                      classe ; rendu nomme, pas comble)
  2021/340   menagers (EEI)           table remplacee : B = 41 < ... —
                                      le trou est comble PAR l'acte,
                                      et la version change la reponse.

L'arithmetique est en Decimal : « 0,30 » tombe sur la borne, pas a
cote d'un ulp flottant. La classe declaree est optionnelle : fournie,
le verdict match/drift est rendu (c'est LA douleur 1593520 rejouee).
"""
import re
from decimal import Decimal, InvalidOperation


class EnergyError(Exception):
    def __init__(self, msg, field):
        super().__init__(msg)
        self.msg, self.field = msg, field


# (lo, lo_inclusive, hi, hi_inclusive, classe, bande_officielle)
# None = borne infinie. Bandes recopiees des tableaux du reglement.
TABLES = {
    "2019/2013": ("lower-inclusive", [
        (None, False, Decimal("0.30"), False, "A", "EEIlabel < 0,30"),
        (Decimal("0.30"), True, Decimal("0.40"), False, "B", "0,30 ≤ EEIlabel < 0,40"),
        (Decimal("0.40"), True, Decimal("0.50"), False, "C", "0,40 ≤ EEIlabel < 0,50"),
        (Decimal("0.50"), True, Decimal("0.60"), False, "D", "0,50 ≤ EEIlabel < 0,60"),
        (Decimal("0.60"), True, Decimal("0.75"), False, "E", "0,60 ≤ EEIlabel < 0,75"),
        (Decimal("0.75"), True, Decimal("0.90"), False, "F", "0,75 ≤ EEIlabel < 0,90"),
        (Decimal("0.90"), True, None, False, "G", "0,90 ≤ EEIlabel"),
    ]),
    "2019/2014": ("upper-inclusive", [
        (None, True, Decimal("52"), True, "A", "EEIw ≤ 52"),
        (Decimal("52"), False, Decimal("60"), True, "B", "52 < EEIw ≤ 60"),
        (Decimal("60"), False, Decimal("69"), True, "C", "60 < EEIw ≤ 69"),
        (Decimal("69"), False, Decimal("80"), True, "D", "69 < EEIw ≤ 80"),
        (Decimal("80"), False, Decimal("91"), True, "E", "80 < EEIw ≤ 91"),
        (Decimal("91"), False, Decimal("102"), True, "F", "91 < EEIw ≤ 102"),
        (Decimal("102"), False, None, True, "G", "EEIw > 102"),
    ]),
    "2019/2015": ("lower-inclusive", [
        (Decimal("210"), True, None, False, "A", "210 ≤ ηTM"),
        (Decimal("185"), True, Decimal("210"), False, "B", "185 ≤ ηTM < 210"),
        (Decimal("160"), True, Decimal("185"), False, "C", "160 ≤ ηTM < 185"),
        (Decimal("135"), True, Decimal("160"), False, "D", "135 ≤ ηTM < 160"),
        (Decimal("110"), True, Decimal("135"), False, "E", "110 ≤ ηTM < 135"),
        (Decimal("85"), True, Decimal("110"), False, "F", "85 ≤ ηTM < 110"),
        (None, False, Decimal("85"), False, "G", "ηTM < 85"),
    ]),
    # table ORIGINALE de 2019/2016 : B commence a « 42 < » — le trou
    # (41 ; 42] est dans le texte publie (Annexe II, Table 1).
    "2019/2016": ("upper-inclusive", [
        (None, True, Decimal("41"), True, "A", "EEI ≤ 41"),
        (Decimal("42"), False, Decimal("51"), True, "B", "42 < EEI ≤ 51"),
        (Decimal("51"), False, Decimal("64"), True, "C", "51 < EEI ≤ 64"),
        (Decimal("64"), False, Decimal("80"), True, "D", "64 < EEI ≤ 80"),
        (Decimal("80"), False, Decimal("100"), True, "E", "80 < EEI ≤ 100"),
        (Decimal("100"), False, Decimal("125"), True, "F", "100 < EEI ≤ 125"),
        (Decimal("125"), False, None, True, "G", "EEI > 125"),
    ]),
    # la table remplacee par 2021/340 (Annexe IV(2)(a)) : « B = 41 < ... »
    "2021/340": ("upper-inclusive", [
        (None, True, Decimal("41"), True, "A", "EEI ≤ 41"),
        (Decimal("41"), False, Decimal("51"), True, "B", "41 < EEI ≤ 51"),
        (Decimal("51"), False, Decimal("64"), True, "C", "51 < EEI ≤ 64"),
        (Decimal("64"), False, Decimal("80"), True, "D", "64 < EEI ≤ 80"),
        (Decimal("80"), False, Decimal("100"), True, "E", "80 < EEI ≤ 100"),
        (Decimal("100"), False, Decimal("125"), True, "F", "100 < EEI ≤ 125"),
        (Decimal("125"), False, None, True, "G", "EEI > 125"),
    ]),
}
_DEC = re.compile(r"^\d+(?:\.\d+)?$")
_LETTERS = {"A", "B", "C", "D", "E", "F", "G"}


def energy_class(group, index, declared=None):
    g = str(group or "").strip()
    if g not in TABLES:
        raise EnergyError(
            "group %r is not in the closed set of traced tables: %s — "
            "other EPREL groups (dishwashers 2019/2017, lamps for "
            "professional use...) are not invented here"
            % (group, ", ".join(sorted(TABLES))), "group")
    s = str(index or "").strip().replace(",", ".")
    if not _DEC.match(s):
        if s.startswith("-"):
            raise EnergyError("index must be a non-negative decimal "
                              "string — the regulation's tables only "
                              "play published, physical values",
                              "index")
        raise EnergyError("index must be a plain decimal string, e.g. "
                          "\"101.86\"", "index")
    v = Decimal(s)
    dcl = None
    if declared is not None:
        dcl = str(declared).strip().upper()
        if dcl not in _LETTERS:
            raise EnergyError("declared class must be one of A-G (the "
                              "seven letters of the label)", "declared")
    bound, bands = TABLES[g]
    hit = None
    for lo, lo_inc, hi, hi_inc, cls, label in bands:
        ok = True
        if lo is not None:
            ok = ok and (v >= lo if lo_inc else v > lo)
        if hi is not None:
            ok = ok and (v <= hi if hi_inc else v < hi)
        if ok:
            hit = (cls, label)
            break
    flags = []
    if hit is None:
        if g == "2019/2016" and Decimal("41") < v <= Decimal("42"):
            flags.append("no_class_in_2019_2016_original_table: the "
                         "published table jumps from « EEI ≤ 41 » to « "
                         "42 < EEI » — this value falls in the gap; "
                         "group 2021/340 (the amending act) closes it")
        else:  # cannot happen with a closed partition; named anyway
            flags.append("no_class_in_table")
    out = {"group": g, "index": s, "bound": bound,
           "class": hit[0] if hit else None,
           "applied_band": hit[1] if hit else None,
           "flags": flags, "verdict": None}
    if declared is not None and hit:
        out["declared"] = dcl
        out["verdict"] = "match" if dcl == hit[0] else "drift"
    return out
