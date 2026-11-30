"""toolcallkit — /agent/toolcall-boundary : un TOKEN d'appel d'outil
dans la sortie brute d'un modele est-il de la PROSE (dans un bloc de
raisonnement) ou un VRAI appel (dans le contenu) ?

Douleur mesuree, publiee (Nov-2026) :
- lmstudio-ai/lmstudio-bug-tracker #1592 : le parseur d'appels scanne le
  CONTENU des blocs <thinking> pour les motifs <function=...>/<tool_call>.
  Quand le modele RAISONNE SUR la syntaxe en prose (« some models use
  <function=...>, others <tool_call> »), le parseur y voit un appel,
  l'echoue, renvoie l'erreur, le modele raisonne sur l'echec, re-cite du
  tool-syntax -> boucle infinie auto-entretenue.
- #1593 + r/LocalLLM 1rms81b : la meme classe, un an de rapports relies ;
  « the parser lacks a content-type model. It scans entire output by
  pattern matching without understanding quoting or escaping. The
  </...> tag should act as a barrier, but it does not. »
- usestrix/strix #439 : MiniMax sort son raisonnement dans <thinking>...
  </thinking> INLINE ; l'appel XML dedans fait tronquer prematurement la
  reponse (le </function> du bloc pense est un faux positif).

Spec ancree : les delimiteurs de bloc de raisonnement SONT la spec — ils
viennent du TEMPLATE du modele. Ce ne sont pas des marqueurs devines :
c'est la DEFINITION du gabarit qui separe la prose raisonnee du contenu
actionnable. L'oracle = les bornes du template. Les deux marqueurs XML
ci-dessous sont ceux des trois rapports cites ; un modele qui raisonne
dans un cadre NON declare (aucune borne) rend la prose indetectable — on
ne la JURE pas, on rend genuine_call (c'est le contenu qu'on a recu).

Contrat ICI, sur UN texte de sortie colle (jamais un fetch, jamais un
launch) :
- decouper le texte en spans : raisonnement (a l'interieur d'un bloc)
  vs contenu (hors bloc). Un bloc NON ferme s'etend a la fin (prose en
  cours = pas du contenu actionnable).
- pour CHAQUE token d'appel detecte : position, inside_reasoning (bool),
  crossing_boundary (bool), verdict prose_false_positive | genuine_call.
- un texte SANS token d'appel rend les spans ET calls[] vide — on ne JURE
  pas un appel absent, on classe ce qu'on voit (l'absence n'est pas un
  mensonge, c'est un vide — loi du silence dans modelid).

Frontiere JUREE : statique sur le TEXTE colle, jamais de parser de modele
reel, jamais de fetch. Freres : result-cliff juge la COUPE du resultat,
failchan juge le CANAL du resultat, loop/doom juge la TRACE des appels —
celui-ci juge si un TOKEN d'appel est de la prose, en AMONT de tout parse.
La chaine est toolcall-boundary -> (harness) : un token prose_false_positive
ne doit JAMAIS etre execute.

Lois fermees :
- RAISON delimiters (table close) : <thinking>...</thinking>,
  <reasoning>...</reasoning>.
- CALL tokens (table close) : <function_calls>, <function=, <tool_call>,
  <tool_call_start>, <invoke, <parameter, </function_calls>, </tool_call>.
- Un bloc non ferme s'etend a la fin. Nesting LIFO : l'ouvrant le plus
  recent est ferme par la fermeture la plus proche.
- Un token qui CHEVAUCHE une borne porte crossing=true (position = son
  debut).
- Verdict par TOKEN, jamais une moyenne.
"""

import re

# --- tables closes (jamais un LM, jamais une chaine libre) ---

REASON_BLOCKS = (
    ("<thinking>", "</thinking>"),
    ("<reasoning>", "</reasoning>"),
)

CALL_TOKENS = (
    "<function_calls>",
    "</function_calls>",
    "<function=",
    "<tool_call_start>",
    "<tool_call>",
    "</tool_call>",
    "<invoke",
    "<parameter",
)


class ToolCallBoundaryError(ValueError):
    def __init__(self, field, message, expected):
        super().__init__(f"{field} {message}")
        self.field = field
        self.message = message
        self.expected = expected


def _matches(text):
    """Tous les (start, token) des tokens d'appel, dans l'ordre de
    position. Le PLUS LONG token a chaque position gagne (chevauchement
    resolu, jamais double-compte)."""
    out = []
    i = 0
    n = len(text)
    while i < n:
        m = None
        for t in CALL_TOKENS:
            if text.startswith(t, i):
                if m is None or len(t) > len(m):
                    m = t
        if m is not None:
            out.append((i, m))
            i += len(m)
        else:
            i += 1
    return out


def _reason_spans(text):
    """Liste de (start, end), triee par start, bornes INCLUSES :
    text[start:end] est a l'interieur du bloc. Un bloc non ferme finit
    a len(text). Nesting LIFO."""
    n = len(text)
    events = []
    for open_, close in REASON_BLOCKS:
        for m in re.finditer(re.escape(open_), text):
            events.append((m.start(), +1, close))
        for m in re.finditer(re.escape(close), text):
            events.append((m.start(), -1, close))
    events.sort(key=lambda e: (e[0], -e[1]))  # meme pos : fermer d'abord

    spans = []
    stack = []  # (start, close_str)
    for pos, kind, close in events:
        if kind == +1:
            stack.append((pos, close))
        else:
            if stack:
                start = stack.pop()[0]
                spans.append((start, pos + len(close)))
    for start, close in stack:
        spans.append((start, n))
    spans.sort()
    return spans


def toolcall_boundary(text):
    if not isinstance(text, str):
        raise ToolCallBoundaryError(
            "text", "must be the model's raw output string, verbatim",
            "the raw stream text (reasoning blocks included)")
    if text == "":
        return {
            "spans": [],
            "calls": [],
            "reasoning_block_count": 0,
            "call_token_count": 0,
        }

    spans = _reason_spans(text)

    def has_position(pos):
        for s, e in spans:
            if s <= pos < e:
                return True
        return False

    matches = _matches(text)
    calls = []
    for pos, token in matches:
        inside = has_position(pos)
        end = pos + len(token)
        crossing = False
        for s, e in spans:
            if s <= pos < e and not (s <= end - 1 < e):
                crossing = True
                break
        calls.append({
            "token": token,
            "position": pos,
            "inside_reasoning": inside,
            "crossing_boundary": crossing,
            "verdict": ("prose_false_positive" if inside
                        else "genuine_call"),
        })

    return {
        "spans": [{"start": s, "end": e, "length": e - s}
                  for s, e in spans],
        "calls": calls,
        "reasoning_block_count": len(spans),
        "call_token_count": len(calls),
    }
