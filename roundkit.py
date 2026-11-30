"""roundkit — bundle 160 (registre Seal, recu 9bd14667, CONDITION :
golds re-traces MAISON — voir tests/test_bundle160_hermes.py, chaque
attendu calcule a la main sur les intervalles).

rounded_figure_consistency : juger une assertion CHIFFREE quand ce sur
quoi elle s'appuie etait PUBLIE ARRONDI. Un nombre publie au pas s
designe toute valeur reelle de [v - s/2, v + s/2] (convention des
tables publiees, des dizaines de milliers de l'INSEE aux milliers de
dollars du SEC). Les operations admises sont monotones par morceaux,
evaluees aux coins :

  identity        claim vs un chiffre publie
  sum             claim vs la somme de composantes publiees
  difference      claim vs a - b
  percent_change  claim vs (b - a) / a x 100   (a traversant zero :
                  refus nomme — le rapport n'est pas defini)

verdict : consistent (interieur ou CONTACT A LA BORNE — dit comme tel,
c'est le « 1 faux WRONG sur 16 » du rapport qui devient un cas nomme),
ou contradicted avec le gap exact aux bornes. Sans pas publie pour une
entree, pas de jugement : refus nomme. Les pas admis sont les puissances
de dix (le pas 7 de personne n'existe pas) ; claim_step optionnel : une
claim peut aussi etre un chiffre arrondi.
"""
from fractions import Fraction as F

OPS = {"identity": 1, "difference": 2, "percent_change": 2, "sum": None}


class RoundError(Exception):
    def __init__(self, msg, field):
        super().__init__(msg)
        self.msg, self.field = msg, field


def _num(x, field):
    try:
        return F(str(x).strip().replace(",", "."))
    except Exception:
        raise RoundError("%s must be a plain number (%r is not)"
                         % (field, x), field)


def _step(s, field):
    if s is None:
        raise RoundError("%s has no published step — a rounded figure "
                         "without its rounding step cannot be judged "
                         "(what interval does it claim? the door will "
                         "not guess it)" % field, field)
    t = str(s).strip().replace(",", ".")
    if t not in ("0.001", "0.01", "0.1") and not (
            t.isdigit() and set(t) <= set("0") and t != "0"
            or t in ("1", "10", "100", "1000", "10000", "100000",
                     "1000000")):
        raise RoundError("%s step must be a published power of ten "
                         "(0.001 to 1000000) — step %r belongs to no "
                         "table of anyone" % (field, s), field)
    return _num(t, field)


def _iv(v, s):
    return (v - s / 2, v + s / 2)


def judge(claim, op, inputs, claim_step=None):
    if op not in OPS:
        raise RoundError("op must be one of %s — anything else needs "
                         "its own monotonicity argument, and this door "
                         "does not invent one" % ", ".join(sorted(OPS)),
                         "op")
    if not isinstance(inputs, list) or not inputs:
        raise RoundError("inputs must be a non-empty list of published "
                         "figures with their steps", "inputs")
    want = OPS[op]
    if want is not None and len(inputs) != want:
        raise RoundError("op %s takes exactly %d input(s), got %d"
                         % (op, want, len(inputs)), "inputs")
    if want is None and len(inputs) < 2:
        raise RoundError("op sum needs at least two components",
                         "inputs")
    vals, steps = [], []
    for i, o in enumerate(inputs):
        if not isinstance(o, dict) or "value" not in o:
            raise RoundError("inputs[%d] must be {value, step}" % i,
                             "inputs")
        vals.append(_num(o["value"], "inputs[%d].value" % i))
        steps.append(_step(o.get("step"), "inputs[%d]" % i))
    c = _num(claim, "claim")
    cs = _step(claim_step, "claim") if claim_step is not None else F(0)
    ci = _iv(c, cs) if cs else (c, c)
    ivs = [_iv(v, s) for v, s in zip(vals, steps)]
    if op == "identity":
        lo, hi = ivs[0]
    elif op == "sum":
        lo, hi = sum(i[0] for i in ivs), sum(i[1] for i in ivs)
    elif op == "difference":
        lo, hi = ivs[0][0] - ivs[1][1], ivs[0][1] - ivs[1][0]
    else:  # percent_change
        a, b = ivs
        if a[0] <= 0 <= a[1]:
            raise RoundError("percent_change across zero: the base "
                             "interval [%s, %s] contains 0 — the ratio "
                             "is undefined there, and no verdict is "
                             "issued" % (_s(a[0]), _s(a[1])), "inputs")
        lo = (b[0] - a[1]) / a[1] * 100
        hi = (b[1] - a[0]) / a[0] * 100
    gap = F(0)
    contact = None
    if ci[1] < lo:
        gap = lo - ci[1]
    elif ci[0] > hi:
        gap = ci[0] - hi
    else:
        inside = ci[0] > lo and ci[1] < hi
        if not inside:
            contact = "boundary"
    out = {"op": op, "interval": [_s(lo), _s(hi)],
           "verdict": "consistent" if gap == 0 else "contradicted"}
    if gap:
        out["gap"] = _s(gap)
    if contact:
        out["contact"] = contact
    return out


def _s(f):
    if isinstance(f, F):
        return str(f.numerator) if f.denominator == 1 else "%d/%d" % (
            f.numerator, f.denominator)
    return str(f)
