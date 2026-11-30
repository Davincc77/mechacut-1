# -*- coding: utf-8 -*-
"""Bundle toolcall-boundary — /agent/toolcall-boundary : un token
d'appel d'outil dans la sortie brute est-il de la PROSE (bloc de
raisonnement) ou un VRAI appel ?

Golds traces MAIN avant l'impl, depuis les bornes du TEMPLATE :
- lmstudio #1592 : <thinking>some models use <function=...>, others
  <tool_call></thinking> -> <function= ET <tool_call> sont DANS le span
  <thinking>... = prose_false_positive (le parser qui scanne dedans
  fabrique un appel qui n'existe pas).
- strix #439 : <thinking>...</thinking> inline, l'appel XML dedans =
  faux positif de troncature.
- le meme token HORS bloc = genuine_call (le contenu actionnable).

Cas de frontiere nommes :
- pas de bloc, une mention -> genuine_call (on ne JURE pas un faux
  positif sans borne de raisonnement declaree).
- bloc NON ferme -> s'etend a la fin : le token apres l'ouverture est
  prose_false_positive.
- un token qui CHEVAUCHE la fermeture -> crossing_boundary true.
- texte sans aucun token d'appel -> spans rendus, calls[] vide.
"""

import pytest
from fastapi.testclient import TestClient

import main
import toolcallkit

client = TestClient(main.app)


def _c(text):
    r = client.post("/api/v1/agent/toolcall-boundary",
                    json={"text": text})
    return r.status_code, r.json()


def test_lmstudio_1592_prose_inside_thinking():
    # repro exact : prose qui cite la syntaxe DANS un bloc <thinking>
    text = ("<thinking>some models use <function=foo>, others "
            "<tool_call></thinking>")
    s, b = _c(text)
    assert s == 200
    assert b["reasoning_block_count"] == 1
    assert b["call_token_count"] == 2
    by_tok = {c["token"]: c for c in b["calls"]}
    assert by_tok["<function="]["verdict"] == "prose_false_positive"
    assert by_tok["<tool_call>"]["verdict"] == "prose_false_positive"
    assert by_tok["<function="]["inside_reasoning"] is True


def test_genuine_call_outside_block():
    # le meme token hors bloc = vrai appel
    text = "<function=search query=\"weather\"></function_calls>"
    s, b = _c(text)
    assert s == 200
    assert b["reasoning_block_count"] == 0
    assert b["call_token_count"] == 2
    for c in b["calls"]:
        assert c["verdict"] == "genuine_call"
        assert c["inside_reasoning"] is False


def test_reasoning_block_marker():
    # <reasoning> est aussi un marqueur de bloc de raisonnement
    text = ("<reasoning>maybe I should <invoke name=\"x\"></reasoning>"
            "<invoke name=\"real\">")
    s, b = _c(text)
    assert s == 200
    inside = [c for c in b["calls"]
              if c["verdict"] == "prose_false_positive"]
    outside = [c for c in b["calls"]
               if c["verdict"] == "genuine_call"]
    assert len(inside) == 1
    assert len(outside) == 1
    assert outside[0]["token"] == "<invoke"


def test_unclosed_block_extends_to_end():
    # bloc non ferme -> tout le reste est prose (flux coupe)
    text = "<reasoning>I should call <tool_call_start>x"
    s, b = _c(text)
    assert s == 200
    assert b["call_token_count"] == 1
    assert b["calls"][0]["verdict"] == "prose_false_positive"
    assert b["spans"][0]["end"] == len(text)


def test_nested_blocks_lifo():
    # deux blocs imbriques : l'ouvrant le plus recent ferme en premier
    text = ("<thinking>outer <reasoning>inner <tool_call>x"
            "</reasoning> back</thinking>")
    s, b = _c(text)
    assert s == 200
    # spans : [0, fin], [12, ~49] — le token est DANS le bloc interne
    by_tok = {c["token"]: c for c in b["calls"]}
    assert by_tok["<tool_call>"]["verdict"] == "prose_false_positive"


def test_token_after_close_is_outside():
    # un token APRES la fermeture est du vrai contenu
    text = "<thinking>done</thinking><tool_call>x"
    s, b = _c(text)
    assert s == 200
    by_tok = {c["token"]: c for c in b["calls"]}
    assert by_tok["<tool_call>"]["verdict"] == "genuine_call"


def test_empty_text():
    s, b = _c("")
    assert s == 200
    assert b["calls"] == []
    assert b["reasoning_block_count"] == 0


def test_no_call_token():
    text = "plain reasoning about the weather, no syntax here"
    s, b = _c(text)
    assert s == 200
    assert b["calls"] == []
    assert b["call_token_count"] == 0


def test_non_string_refused():
    s, b = _c(123)
    assert s == 400
    assert b["error"] == "invalid_input"


def test_module_boundary_jured():
    # statique : le texte entre, les verdicts sortent, aucun fetch
    out = toolcallkit.toolcall_boundary(
        "<thinking>maybe <tool_call>x</thinking>done")
    assert out["call_token_count"] == 1
    assert out["calls"][0]["verdict"] == "prose_false_positive"
