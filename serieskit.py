"""serieskit — bundle 155 (registre Grok, Research Scout vague-1).

series_date_order : liste de timestamps epoch + PAS declare -> ce que
sort_multi et list_dedupe ne savaient pas NOMMER (mesure b7/b8 du
segment lido) : la croissance stricte, les doublons, et surtout les
ecarts HORS PAS avec leur ratio en FRACTION EXACTE. Le gold vivant est
celui de la douleur relevee : les series lido portent des ecarts de
82 800 et 93 600 s — minuit Europe/Berlin plus DST — soit 23/24 et
13/12 du pas de 86 400. Rien n'est « corrige » : la porte nomme,
l'analyste decide. L'arithmetique est ENTIERE (Fraction), jamais de
flottant ; un seul element = resultat legitime (gaps vides, strict
vacuous), pas une erreur.
"""
import re
from fractions import Fraction

_INT = re.compile(r"^\d+$")


class SeriesError(Exception):
    def __init__(self, msg, field):
        super().__init__(msg)
        self.msg, self.field = msg, field


def _int(value, field):
    s = str(value or "").strip()
    if not _INT.match(s):
        raise SeriesError("%s must be a plain non-negative integer string "
                          "(unix seconds) — milliseconds were the trap of "
                          "the source series, they are refused here, never "
                          "rescaled silently" % field, field)
    return int(s)


def series_order(timestamps, step):
    if not isinstance(timestamps, list):
        raise SeriesError("timestamps must be a list of unix-second "
                          "strings", "timestamps")
    st = _int(step, "step")
    if st == 0:
        raise SeriesError("step must be positive — an undeclared cadence "
                          "is exactly the bug this tool exists to catch",
                          "step")
    vals = []
    for i, v in enumerate(timestamps):
        vals.append(_int(v, "timestamps[%d]" % i))
    gaps = []
    off = []
    ooo = []
    on = 0
    seen = {}
    for i, v in enumerate(vals):
        seen.setdefault(v, []).append(i)
        if i:
            d = vals[i] - vals[i - 1]
            gaps.append(d)
            if d < 0:
                ooo.append({"at": i, "seconds": d})
            elif d == 0:
                pass  # deja dit par duplicates
            elif d % st == 0:
                on += 1
            else:
                fr = Fraction(abs(d), st)
                off.append({"at": i, "seconds": d,
                            "ratio": "%d/%d" % (fr.numerator,
                                                fr.denominator)})
    dupes = [{"value": str(v), "at": at}
             for v, at in sorted(seen.items()) if len(at) > 1]
    return {"n": len(vals),
            "strictly_increasing": all(d > 0 for d in gaps),
            "duplicates": dupes,
            "out_of_order": ooo,
            "gaps": gaps,
            "on_step": on,
            "off_step": off,
            "step": st,
            "sorted_view": [str(v) for v in sorted(vals)]}
