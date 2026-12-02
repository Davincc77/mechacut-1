"""copycheckkit — /money/copy-check : la garde de TRANSCRIPTION d'un
montant. Un agent qui COPIE un chiffre monétaire d'une source et le
reproduit ailleurs peut le corrompre en le lisant — et le rendre avec
confiance, sans jamais planter (le « 5 000 au lieu de 500 » de
r/LangChain 1p4u6tj, le « +200 % de prix pour un symbole de devise
mal lu » de r/AI_Agents 1qoidvo). Les deux fautes sont DÉTERMINISTES
et mécaniquement détectables : le nombre est un Decimal, la devise un
code ISO 4217 fermé. Ce module ne juge pas si le chiffre EST vrai —
il juge si la COPIE a trahi la SOURCE fournie. Que la source soit
elle-même fausse est une autre question (celle de rounded_figure et
de fx_cross) ; celle-ci est UNIQUEMENT : l'agent a-t-il reproduit le
chiffre qu'on lui a passé ?

CA EXISTE DEJA (différenciation honnête, re-vérifiée 02-12) :
- finnum (lib PyPI, williamliu168) classe SCALE_ERROR (bonnes
  décimales, mauvaise magnitude) et UNIT_CONFUSION (bps le %), mais
  c'est une BIBLIOTHÈQUE (pas de transform HTTP sans compte), et son
  UNIT_CONFUSION ne nomme JAMAIS l'identité de DEVISE ($ vs € vs R$) —
  c'est un mélange d'unités-mesure, pas un swap de signe monétaire.
- FinVerify DVL / NumTrace couvrent la magnitude/sign/scale sur des
  financières EDGAR — pas un « est-ce que l'agent a recopié MON
  montant avec le bon SIGNE de devise ».
- En interne, rounded_figure_consistency (b160) juge l'intervalle
  d'ARRONDI d'un chiffre PUBLIÉ ; num_fx/fx_cross DIVISENT/convertissent ;
  money_columns (b57) lit l'ambiguïté séparateur D'UNE MÊME colonne ;
  num_parse lit UN nombre. AUCUN de nos outils ne compare DEUX
  montants et ne nomme le swap de devise ou le facteur 10.

ANGLE MORT couvert : nommer identité-de-devise (ISO 4217) et facteur
de magnitude (puissance de 10 exacte) entre un chiffre ASSERTÉ et son
chiffre SOURCE, les deux collés. Statique, zéro fetch, zéro LM, zéro
horloge.
"""
import re
from decimal import Decimal, InvalidOperation

import money
import numfmt

__all__ = ["CopyCheckError", "money_copy_check"]


class CopyCheckError(Exception):
    def __init__(self, field, message):
        super().__init__(message)
        self.field = field
        self.message = message


# ---------------------------------------------------------------- currency
# Résolution fermée d'une devise vers son code ISO 4217. Trois passe­relles,
# chacune ancrée sur une table possédée (jamais une devinette) :
#  1. code ISO exact (money.ISO_DECIMALS — la table close des 33 devises)
#  2. symbole -> code (numfmt.CURRENCIES, inversé ; les collisions « ¥ » et
#     « R » y sont DÉCLARÉES ambiguës, jamais tranchées au hasard)
#  3. une poignée de NOMS FR/PT/EN usuels, clos et nommé (pas un lexique).
_SYMBOL_TO_CODE = {}
for _code, _sym in numfmt.CURRENCIES.items():
    # « $ » nu désigne USD (le cas du corpus cité) ; « CA$ »/« A$ »/... restent
    # distincts via leurs chaînes propres. Les chaînes d'UN caractère qui ne
    # sont pas « $ » (« ¥ », « R », « £ ») sont ambiguës : plusieurs devises.
    _SYMBOL_TO_CODE.setdefault(_sym, []).append(_code)

_NAME_TO_CODE = {
    "dollar": "USD", "usd": "USD", "dollars": "USD",
    "euro": "EUR", "eurs": "EUR", "euros": "EUR",
    "livre": "GBP", "livres": "GBP", "pound": "GBP", "pounds": "GBP",
    "yen": "JPY", "real": "BRL", "reais": "BRL", "reais ": "BRL",
    "franc": "CHF", "francs": "CHF", "yuan": "CNY", "won": "KRW",
    "peso": "MXN", "pesos": "MXN", "rupee": "INR", "rupees": "INR",
    "rupia": "INR", "coroa": "SEK", "kronor": "SEK",
}


def _resolve_currency(raw, field):
    """raw -> code ISO 4217 ; refuse par NOM si inconnu ou ambigu."""
    if raw is None or (isinstance(raw, str) and not raw.strip()):
        raise CopyCheckError(field, "currency is required — the door will "
                                   "not guess which currency a bare amount "
                                   "is in")
    s = str(raw).strip()
    up = s.upper()
    if up in money.ISO_DECIMALS:
        return up
    # symbole exact
    if s in _SYMBOL_TO_CODE:
        codes = _SYMBOL_TO_CODE[s]
        if len(codes) == 1:
            return codes[0]
        raise CopyCheckError(
            field, "currency symbol %r is ambiguous across %s — name the "
                   "ISO code (e.g. JPY vs CNY for the yen mark)"
                   % (s, ", ".join(codes)))
    # le « $ » sans qualificatif et ses déclinaisons à un caractère sont déjà
    # pris ; teste les symboles multi-char (R$, CA$, MX$…)
    for sym in sorted(_SYMBOL_TO_CODE, key=lambda x: -len(x)):
        if sym in s and len(_SYMBOL_TO_CODE[sym]) == 1:
            return _SYMBOL_TO_CODE[sym][0]
    # nom usuel (minuscule, sans accents pour l'anglais ; accents conservés)
    low = s.lower().lstrip("€£$¥").strip()
    if low in _NAME_TO_CODE:
        return _NAME_TO_CODE[low]
    raise CopyCheckError(
        field, "unrecognized currency %r — supply one of the ISO 4217 codes "
               "(%d known) or a listed symbol/name" % (s, len(money.ISO_DECIMALS)))


def _amount(raw, field):
    """Decimal exact, jamais float. Accepte un number, une string « 500 »,
    « 500.00 », une string avec signe monétaire (« $500 », « R$ 1.234,56 »)
    que num_parse résout. Une string AMBIGUË au séparateur de milliers/décimal
    (« 5,000 » : 5 000 ou 5,000 ?) est REFUSÉE avec ses DEUX lectures — la
    porte ne tranche pas une locale qu'on ne lui a pas dite."""
    if isinstance(raw, bool):
        raise CopyCheckError(field, "amount must be a number, not a boolean")
    if isinstance(raw, (int, float)):
        return Decimal(str(raw))
    if isinstance(raw, str):
        txt = raw.strip()
        if not txt:
            raise CopyCheckError(field, "amount is empty")
        try:
            parsed = numfmt.num_parse(txt, None)
            return Decimal(parsed["decimal_string"])
        except numfmt.NumberError as e:
            # ambiguïté de séparateur : exposer les lectures, ne pas choisir
            if "ambiguous" in str(e).lower():
                readings = {}
                for pref in ("decimal", "group"):
                    try:
                        readings[pref] = numfmt.num_parse(
                            txt, pref)["decimal_string"]
                    except numfmt.NumberError:
                        pass
                raise CopyCheckError(
                    field,
                    "amount %r is ambiguous — read as %s (pass the number or "
                    "a decimal point form to disambiguate)"
                    % (raw, " or ".join("%s=%s" % (k, readings[k])
                                        for k in sorted(readings))))
            # pas un nombre parsable du tout
            raise CopyCheckError(field, "amount %r is not a plain number"
                                        % raw)
    raise CopyCheckError(field, "amount must be a number or numeric string")


_POWER_OF_TEN = re.compile(r"^1(\.0+)?e[+-]?\d+$|^1E[+-]?\d+$|^1$")


def _is_exact_power_of_ten(d):
    """True si |d| est une puissance de 10 EXACTE (100, 0.01, 1000…)."""
    if d == 0:
        return False
    if d < 0:
        d = -d
    if d == 1:
        return False           # facteur 1 = MATCH, pas une erreur
    # un Decimal puissance de 10 s'écrit « 1E±n » après normalize
    nd = d.normalize()
    s = format(nd, "E")
    mant, _, exp = s.partition("E")
    return mant in ("1", "1.0", "10.0") and exp.lstrip("+-").isdigit()


def _ratio_str(claim, source):
    if source == 0:
        return None
    r = claim / source
    return format(r.normalize(), "f")


def money_copy_check(claim, source):
    if not isinstance(claim, dict):
        raise CopyCheckError("claim", "must be {amount, currency}")
    if not isinstance(source, dict):
        raise CopyCheckError("source", "must be {amount, currency}")

    c_amt = _amount(claim.get("amount"), "claim.amount")
    s_amt = _amount(source.get("amount"), "source.amount")
    c_cur = _resolve_currency(claim.get("currency"), "claim.currency")
    s_cur = _resolve_currency(source.get("currency"), "source.currency")

    out: dict = {
        "claim": {"amount": format(c_amt, "f"), "currency": c_cur},
        "source": {"amount": format(s_amt, "f"), "currency": s_cur},
    }

    # 1. la DEVISE d'abord : recopier un montant avec le mauvais signe est la
    #    faute la plus chère (le +200 % de r/AI_Agents) — on la nomme AVANT
    #    de comparer les nombres, car deux montants identiques en devises
    #    différentes ne sont PAS égaux.
    if c_cur != s_cur:
        out["verdict"] = "CURRENCY_MISMATCH"
        out["detail"] = ("the amount was transcribed from %s into %s — "
                         "same digits, different money; a %s is not a %s"
                         % (s_cur, c_cur, s_cur, c_cur))
        out["amount_ratio"] = _ratio_str(c_amt, s_amt)
        return out

    ratio = c_amt / s_amt if s_amt != 0 else None

    # 2. égalité exacte
    if c_amt == s_amt:
        out["verdict"] = "MATCH"
        out["detail"] = "amount and currency both agree"
        return out

    # 3. facteur = puissance de 10 exacte : zéro ajouté/retiré, ou virgule
    #    déplacée. 500 -> 5 000 = ×10 ; 1.234,56 -> 123.456 = ×100.
    if ratio is not None and _is_exact_power_of_ten(ratio):
        exp = int(format(ratio.normalize(), "E").partition("E")[2])
        out["verdict"] = "MAGNITUDE_ERROR"
        out["factor"] = format(ratio.normalize(), "f")
        out["power_of_ten"] = exp
        direction = "scaled up" if ratio > 1 else "scaled down"
        out["detail"] = ("off by a factor of %s (10^%d): %s — a zero was "
                         "added/dropped or the decimal point shifted"
                         % (out["factor"], exp, direction))
        return out

    # 4. signe inversé, même magnitude
    if ratio is not None and c_amt == -s_amt:
        out["verdict"] = "SIGN_FLIP"
        out["detail"] = ("same magnitude, opposite sign — a debit read as "
                         "a credit (or vice versa)")
        return out

    # 5. rien de structurel : un nombre réellement différent.
    out["verdict"] = "MISMATCH"
    if ratio is not None:
        out["amount_ratio"] = _ratio_str(c_amt, s_amt)
    out["detail"] = ("the amounts differ and are not a power-of-ten, sign, "
                     "or currency slip from the source")
    return out
