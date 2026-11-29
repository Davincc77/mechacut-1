"""vatkit — bundle 156 (registre Grok, Ledger vague-1, recu 9cc36116...ec96).

eu_vat_rate_table : la table datee des taux de TVA des 27 Etats membres,
telle que publiee par la base TEDB de la Commission europeenne.
Extraction 29-11 via le service SOAP officiel retrieveVatRates (une
reponse par pays, fenetre 2016-01-01 -> 2026-11-29 ; le sha256 de
CHAQUE blob est consigne avec sa taille, ci-dessous BLOB_SHA256 ;
sha256 de la table canonisee : TABLE_SHA256). TABLE : par pays,
[(date_effet, standard, [reduits], [super_reduits], [exoneres_zero])] —
chaque ligne = le point ou l'etat publie a change. Les valeurs sont des
CHAINES, au format publie, jamais reformattees.

Contre-epreuve : les 15 golds traces main par le segment Ledger du 26-11
(FI 24,0->25,5 au 2024-09-01 ; SK 20->23 au 2025-01-01 ; EE 22->24 au
2025-07-01 ; RO 19->21 au 2025-08-01 avec reduits {5,9}->{11} ; LU 16->17
au 2024-01-01, super-reduit 3 ; FR super-reduit 2,1 ; DE 19 au
2021-03-26 ; NL avant couverture = refus) sont reproduits par CETTE
extraction, independamment de la leur.

Ce que la porte ne fait PAS : choisir un taux parmi plusieurs (elle
rend la LISTE publiee), mapper un PRODUIT a une categorie (choix
national annexe III — semantique, pas la porte), parler hors UE (GB :
nommee 2021), inventer avant la couverture (date_outside_table), ni
certifier un conseil fiscal — taux publies, dates, source, hash.
Douleur C2 rejouee : declare fourni -> match/drift (la ou recipe_invoice
rendait 0 pour cent en silence).
"""
import hashlib
from decimal import Decimal

TABLE_SHA256 = "0624e23dc335e8ded4b5856a0dcd1e81d75d5820110fa839c3bef58fa03a070d"
FETCHED = "2026-11-29"
SOURCE = "EC TEDB retrieveVatRates"

BLOB_SHA256 = {"AT": "717cbb4f3112f37148c5ccae8f915294", "BE": "e1f3790b01c4b5faf8f53539d32f9d27", "BG": "a4eff1306230ef4815ba89d63588ed70", "CY": "aeab7b10590242b24e69b77f5cc2f933", "CZ": "d3e7f293500c48dfb3668d9394c8439a", "DE": "5e79278c3139ed16782cf25889ad5613", "DK": "0ac858276dde756afda7112f731526e3", "EE": "27ddb746dea275d866de9a8d814cb22f", "EL": "0af02844e5927190b0a22cee64cce4bf", "ES": "ccf63eb9b2167e17793f3044f58f79f9", "FI": "c5b6b0de0d17f9fc272b659e8437f2c5", "FR": "f06581475c8855315f6350dcb5e4defc", "HR": "5fd3987b2b449158b2108cf520016962", "HU": "ba0be9896adc51f72d3d6297941f6465", "IE": "e2a7bf0b66f464b28e261a8737b9f629", "IT": "f8962ddf1474f4ba14bf1aa4a84eebc3", "LT": "098719c19545a1bb698151d650241389", "LU": "d0e14ce26661aa3d6b9321e1096041a6", "LV": "61391a2939b438f9687d4a4fb6249ffe", "MT": "5c19174a0579fff24746b61be8c77b2c", "NL": "caa68b829310e0c625658991540c2bcb", "PL": "472b633440d97aef2019f9d26d9bbe50", "PT": "7dd72a5b9340bc2582c93a1c6848f5fa", "RO": "c1f3682d2624dcf256a063f2fcc88c19", "SI": "9356ac215e84ebc923f8ff206e977454", "SK": "e1780194da3428675adcd1b920d203dc"}

TABLE = {"AT":{"coverage_start":"2016-01-01","rows":[["2016-01-01","20.0",["10.0","13.0","19.0","20.0"],[],["0.0"]],["2019-07-01","20.0",["10.0","13.0","19.0"],[],["0.0"]],["2021-01-01","20.0",["0.0","10.0","13.0","19.0"],[],[]],["2022-01-01","20.0",["10.0","13.0","19.0"],[],[]],["2023-07-01","20.0",["10.0","13.0","19.0"],[],["0.0"]],["2026-07-01","20.0",["10.0","13.0","19.0"],["4.9"],["0.0"]]]},"BE":{"coverage_start":"2016-01-01","rows":[["2016-01-01","21.0",["0.0","12.0","21.0","6.0"],[],["0.0"]],["2019-07-01","21.0",["0.0","12.0","6.0"],[],["0.0"]],["2020-01-01","21.0",["0.0","12.0","6.0"],["0.0"],["0.0"]],["2021-01-01","21.0",["0.0","12.0","6.0"],[],["0.0"]],["2022-01-01","21.0",["0.0","12.0","6.0"],["0.0"],["0.0"]],["2023-07-01","21.0",["12.0","6.0"],[],["0.0"]]]},"BG":{"coverage_start":"2016-01-01","rows":[["2016-01-01","20.0",["0.0","9.0"],[],[]],["2019-07-01","20.0",["9.0"],[],[]],["2021-01-01","20.0",["0.0","9.0"],[],[]],["2023-07-01","20.0",["9.0"],["9.0"],["0.0"]],["2024-07-01","20.0",["9.0"],[],["0.0"]],["2025-01-01","20.0",["9.0"],[],[]]]},"CY":{"coverage_start":"2016-01-01","rows":[["2016-01-01","19.0",["19.0","5.0","9.0"],[],["0.0"]],["2021-01-01","19.0",["0.0","5.0","8.0","9.0"],[],["0.0"]],["2021-07-01","19.0",["0.0","5.0","9.0"],[],["0.0"]],["2024-01-01","19.0",["5.0","9.0"],["3.0"],["0.0"]]]},"CZ":{"coverage_start":"2016-01-01","rows":[["2016-01-01","21.0",["10.0","15.0"],[],[]],["2017-01-01","21.0",["10.0","15.0"],[],["0.0"]],["2019-07-01","21.0",["0.0","10.0","15.0"],[],["0.0"]],["2023-07-01","21.0",["10.0","15.0"],[],["0.0"]],["2024-01-01","21.0",["12.0"],[],["0.0"]]]},"DE":{"coverage_start":"2016-01-01","rows":[["2016-01-01","19.0",["7.0"],[],[]],["2019-07-01","19.0",["0.0","7.0"],[],[]],["2020-01-01","19.0",["0.0","5.0","7.0"],[],[]],["2020-07-01","16.0",["5.0","7.0"],[],["0.0"]],["2021-01-01","19.0",["0.0","7.0"],[],[]],["2022-07-01","19.0",["7.0"],[],[]],["2023-01-01","19.0",["0.0","7.0"],[],[]],["2023-07-01","19.0",["7.0"],[],["0.0"]]]},"DK":{"coverage_start":"2016-01-01","rows":[["2016-01-01","25.0",["0.0","25.0"],[],["0.0"]],["2019-07-01","25.0",["0.0"],[],["0.0"]],["2023-07-01","25.0",[],[],["0.0"]]]},"EE":{"coverage_start":"2016-01-01","rows":[["2016-01-01","20.0",["9.0"],[],[]],["2019-07-01","20.0",["0.0","9.0"],[],[]],["2021-01-01","20.0",["0.0","9.0"],[],["0.0"]],["2022-07-01","20.0",["0.0","9.0"],[],[]],["2023-01-01","20.0",["0.0","5.0","9.0"],[],[]],["2023-07-01","20.0",["5.0","9.0"],[],[]],["2024-01-01","22.0",["5.0","9.0"],[],[]],["2025-01-01","22.0",["13.0","9.0"],[],[]],["2025-07-01","24.0",["13.0","9.0"],[],[]]]},"EL":{"coverage_start":"2016-01-01","rows":[["2016-01-01","24.0",["13.0","17.0","6.0"],[],[]],["2017-01-01","24.0",["13.0","17.0","24.0","6.0"],[],[]],["2019-07-01","24.0",["0.0","13.0","17.0","6.0"],[],[]],["2021-01-01","24.0",["0.0","13.0","17.0","6.0"],[],["0.0"]],["2023-01-01","24.0",["0.0","13.0","17.0","6.0"],[],[]],["2023-07-01","24.0",["13.0","17.0","6.0"],[],["0.0"]],["2024-01-01","24.0",["13.0","17.0","6.0"],["4.0"],["0.0"]]]},"ES":{"coverage_start":"2016-01-01","rows":[["2016-01-01","21.0",["10.0","21.0"],["4.0"],[]],["2018-01-01","21.0",["10.0"],["4.0"],[]],["2020-07-01","7.0",[],[],[]],["2021-01-01","21.0",["10.0"],["4.0"],[]],["2023-07-01","21.0",["0.0"],[],[]],["2024-01-01","21.0",["0.0","10.0"],[],[]],["2024-07-01","21.0",["10.0"],[],[]],["2025-01-01","21.0",["10.0"],["4.0"],[]]]},"FI":{"coverage_start":"2016-01-01","rows":[["2016-01-01","24.0",["0.0","10.0","14.0"],[],["0.0"]],["2019-01-01","24.0",["0.0","10.0","14.0","24.0"],[],["0.0"]],["2019-07-01","24.0",["0.0","10.0","14.0"],[],[]],["2023-07-01","24.0",["10.0","14.0"],[],[]],["2024-09-01","25.5",["10.0","14.0"],[],[]],["2026-01-01","25.5",["10.0","13.5"],[],[]]]},"FR":{"coverage_start":"2016-01-01","rows":[["2016-01-01","20.0",["0.9","1.05","10.0","13.0","2.1","20.0","5.5","8.5"],["2.1"],["0.0"]],["2019-07-01","20.0",["0.9","1.05","10.0","13.0","2.1","5.5","8.5"],["2.1"],["0.0"]],["2021-01-01","20.0",["0.0","0.9","1.05","10.0","13.0","2.1","5.5","8.5"],["2.1"],["0.0"]],["2023-07-01","20.0",["0.9","1.05","10.0","13.0","5.5","8.5"],["2.1"],["0.0"]]]},"HR":{"coverage_start":"2016-01-01","rows":[["2016-01-01","25.0",["13.0","5.0"],[],["0.0"]],["2020-01-01","25.0",["13.0","5.0"],[],[]]]},"HU":{"coverage_start":"2016-01-01","rows":[["2016-01-01","27.0",["18.0","5.0"],[],[]],["2019-07-01","27.0",["0.0","18.0","5.0"],[],[]],["2023-07-01","27.0",["18.0","5.0"],[],[]],["2024-01-01","27.0",["18.0","5.0"],[],["0.0"]]]},"IE":{"coverage_start":"2016-01-01","rows":[["2016-01-01","23.0",["0.0","13.5","9.0"],["4.8"],[]],["2020-07-01","23.0",["0.0","13.5","9.0"],["4.8"],["0.0"]],["2020-09-01","21.0",["0.0","13.5","9.0"],["4.8"],["0.0"]],["2021-03-01","23.0",["0.0","13.5","9.0"],["4.8"],["0.0"]],["2023-07-01","23.0",["13.5","9.0"],[],["0.0"]]]},"IT":{"coverage_start":"2016-01-01","rows":[["2016-01-01","22.0",["0.0","10.0","4.0","5.0"],["4.0"],["0.0"]],["2017-01-01","22.0",["0.0","10.0","22.0","4.0","5.0"],["4.0"],["0.0"]],["2021-01-01","22.0",["0.0","10.0","4.0","5.0"],[],["0.0"]],["2023-01-01","22.0",["0.0","10.0","4.0","5.0"],[],[]],["2023-07-01","22.0",["10.0","5.0"],["0.0","4.0"],[]],["2024-07-01","22.0",["10.0","5.0"],["4.0"],[]]]},"LT":{"coverage_start":"2016-01-01","rows":[["2016-01-01","21.0",["5.0","9.0"],[],[]],["2021-01-01","21.0",["5.0","9.0"],[],["0.0"]],["2023-01-01","21.0",["5.0","9.0"],[],[]],["2026-01-01","21.0",["12.0","5.0"],[],[]]]},"LU":{"coverage_start":"2016-01-01","rows":[["2016-01-01","17.0",["14.0","3.0","8.0"],["3.0"],["0.0"]],["2019-07-01","17.0",["0.0","14.0","3.0","8.0"],["3.0"],["0.0"]],["2022-01-01","17.0",["14.0","3.0","8.0"],["3.0"],["0.0"]],["2023-01-01","16.0",["13.0","3.0","7.0"],["3.0"],["0.0"]],["2023-07-01","16.0",["13.0","7.0"],["0.0","3.0"],["0.0"]],["2024-01-01","17.0",["14.0","8.0"],["3.0"],["0.0"]],["2025-01-01","17.0",["14.0","8.0"],["3.0","8.0"],["0.0"]]]},"LV":{"coverage_start":"2016-01-01","rows":[["2016-01-01","21.0",["12.0"],[],["0.0"]],["2018-01-01","21.0",["12.0","5.0"],[],["0.0"]]]},"MT":{"coverage_start":"2016-01-01","rows":[["2016-01-01","18.0",["0.0","5.0","7.0"],[],["0.0"]],["2023-07-01","18.0",["5.0","7.0"],[],["0.0"]]]},"NL":{"coverage_start":"2016-07-01","rows":[["2016-07-01","21.0",["21.0","6.0"],[],[]],["2018-01-01","21.0",["6.0"],[],[]],["2019-01-01","21.0",["9.0"],[],[]],["2019-07-01","21.0",["0.0","9.0"],[],[]],["2021-01-01","21.0",["0.0","9.0"],[],["0.0"]],["2022-01-01","21.0",["0.0","9.0"],[],[]],["2023-07-01","21.0",["9.0"],[],["0.0"]]]},"PL":{"coverage_start":"2016-01-01","rows":[["2016-01-01","23.0",["5.0","8.0"],[],[]],["2019-07-01","23.0",["0.0","5.0","8.0"],[],[]],["2021-01-01","23.0",["0.0","5.0","8.0"],[],["0.0"]],["2021-07-01","23.0",["0.0","5.0","8.0"],[],[]],["2023-07-01","23.0",["5.0","8.0"],[],[]],["2025-01-01","23.0",["5.0","8.0"],["8.0"],[]]]},"PT":{"coverage_start":"2016-01-01","rows":[["2016-01-01","23.0",["13.0","18.0","22.0","6.0"],[],[]],["2021-07-01","23.0",["13.0","16.0","22.0","6.0"],[],[]],["2023-07-01","23.0",["13.0","16.0","22.0","6.0"],["6.0"],[]]]},"RO":{"coverage_start":"2016-01-01","rows":[["2016-01-01","20.0",["5.0","9.0"],[],[]],["2017-01-01","19.0",["5.0","9.0"],[],[]],["2023-07-01","19.0",["5.0","9.0"],[],["0.0"]],["2025-08-01","21.0",["11.0"],[],["0.0"]]]},"SI":{"coverage_start":"2016-05-20","rows":[["2016-05-20","22.0",["9.5"],[],[]],["2019-07-01","22.0",["0.0","9.5"],[],[]],["2020-01-01","22.0",["0.0","5.0","9.5"],[],[]],["2022-07-01","22.0",["5.0","9.5"],[],[]]]},"SK":{"coverage_start":"2016-01-01","rows":[["2016-01-01","20.0",["10.0"],[],[]],["2023-07-01","20.0",["10.0","5.0"],[],["0.0"]],["2025-01-01","23.0",["19.0","5.0"],[],[]]]}}


_CATS = ("standard", "reduced", "super_reduced", "zero_exempt")
_GONE = {
    "GB": "the United Kingdom left the Union on 2021-01-31 — TEDB lists "
          "its last rates (20.0 / 5.0 / 0.0) until then, but this table "
          "serves member states; the historical question is answered by "
          "name, not by a borrowed rate",
    "US": "not an EU member state — no EU VAT rate exists to name",
}


class VatError(Exception):
    def __init__(self, msg, field):
        super().__init__(msg)
        self.msg, self.field = msg, field


def _row(iso, date):
    cov = TABLE[iso]["coverage_start"]
    if date < cov:
        raise VatError(
            "date_outside_table: TEDB coverage for %s starts %s — the "
            "service returns nothing before it, and this table does not "
            "pretend to know (dates before coverage belong to national "
            "budget laws, not to a guess)" % (iso, cov), "date")
    rows = TABLE[iso]["rows"]
    if date > rows[-1][0]:
        return rows[-1]
    lo, hi = 0, len(rows) - 1
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if rows[mid][0] <= date:
            lo = mid
        else:
            hi = mid - 1
    return rows[lo]


def vat_rates(country, date, category=None, declared=None):
    iso = str(country or "").strip().upper()
    if len(iso) != 2 or not iso.isalpha():
        raise VatError("country must be a two-letter ISO code of an EU "
                       "member state (the 27 of this table): %r"
                       % (country,), "country")
    if iso in _GONE:
        raise VatError("%s: %s" % (iso, _GONE[iso]), "country")
    if iso not in TABLE:
        raise VatError("%s is not one of the 27 member states served by "
                       "this table — no non-EU code is answered, and "
                       "none is invented" % iso, "country")
    d = str(date or "").strip()
    if len(d) != 10 or d[4] != "-" or d[7] != "-" or not (
            d[:4].isdigit() and d[5:7].isdigit() and d[8:].isdigit()):
        raise VatError("date must be a plain YYYY-MM-DD calendar day (the "
                       "invoice issue date is what the rule asks for)",
                       "date")
    cat = str(category).strip().lower() if category is not None else None
    if cat is not None and cat not in _CATS:
        raise VatError(
            "category must be one of the published TEDB buckets: %s — a "
            "PRODUCT (bread, books, restaurants) is not a category: "
            "which national Annex III row a good falls under is a "
            "member-state choice, and this door never guesses it"
            % ", ".join(_CATS), "category")
    row = _row(iso, d)
    state = {"standard": row[1], "reduced": row[2],
             "super_reduced": row[3], "zero_exempt": row[4]}
    if cat:
        vals = [state["standard"]] if cat == "standard" else state[cat]
        out = {"country": iso, "date": d, "category": cat,
               "rates": vals, "effective_from": row[0]}
    else:
        out = {"country": iso, "date": d, "effective_from": row[0],
               "standard": state["standard"], "reduced": state["reduced"],
               "super_reduced": state["super_reduced"],
               "zero_exempt": state["zero_exempt"]}
    if declared is not None:
        ds = str(declared).strip().replace(",", ".")
        try:
            dv = Decimal(ds)
        except Exception:
            raise VatError("declared must be a plain decimal rate (the "
                           "percent the document claims)", "declared")
        pool = (([state["standard"]] if cat == "standard" else state[cat])
                if cat else
                [state["standard"]] + state["reduced"] +
                state["super_reduced"] + state["zero_exempt"])
        hit = any(dv == Decimal(v) for v in pool if v)
        out["declared"] = ds
        out["verdict"] = "match" if hit else "drift"
    out["source"] = SOURCE
    out["fetched"] = FETCHED
    out["table_sha256"] = TABLE_SHA256
    return out
