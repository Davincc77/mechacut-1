# Bundle 160_hermes — rounded_figure_consistency (registre Seal vague-2,
# recu 9bd14667, ADMIS 27-11 CONDITION : les golds HAND_TRACES du
# proposeur sont a compenser — RE-TRACES MAISON 29-11, ci-dessous,
# chaque attendu calcule a la main sur les intervalles d'arrondi).
# La douleur : le gate jugeait « WRONG » une assertion justeement
# sauvee par l'arrondi de ses inputs (1 faux WRONG de 16). eval_compare
# ne peut rien : il compare deux valeurs DONNEES, il ne sait pas que
# l'input etait arrondie.
# Convention : un nombre publie au pas s designe toute valeur reelle
# dans [v - s/2, v + s/2]. L'operation est evaluee aux coins (les ops
# choisies sont monotones) ; le verdict est l'appartenance ou le gap.
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def _q(body):
    return client.post("/api/v1/num/rounded-consistency", json=body)


def test_r1_viral_contredit_signe_inversee():
    # main : 681 000 (pas 1000) - 625 000 (pas 1000) = [55000, 57000]
    # — la claim « 40 000 DECES EN MOINS » est hors intervalle de 95 000,
    # et le signe lui-meme est inverse.
    r = _q({"claim": "-40000", "op": "difference", "inputs": [
        {"value": "681000", "step": "1000"},
        {"value": "625000", "step": "1000"}]})
    j = r.json()
    assert j["verdict"] == "contradicted"
    assert j["interval"] == ["55000", "57000"]
    assert j["gap"] == "95000"


def test_r2_artifact_editeur_saute_a_la_borne():
    # main : 219 425 au pas 1 = [219424.5, 219425.5] ; 219 424 au pas 1
    # = [219423.5, 219424.5]. Contacts en 219424.5 -> CONSISTENT.
    # C'est le « 1 faux WRONG sur 16 » du rapport : la porte ne blame
    # personne quand l'arrondi des composantes explique l'ecart.
    j = _q({"claim": "219425", "claim_step": "1",
            "op": "identity", "inputs": [
        {"value": "219424", "step": "1"}]}).json()
    assert j["verdict"] == "consistent"
    assert j["contact"] == "boundary"


def test_r3_percent_change_sauve():
    # main : 1 234 000 -> 1 302 000, pas 1000 chacun :
    # min = 67000/1234500 = 5.427298501417578 ;
    # max = 69000/1233500 = 5.593838670449939 ; claim 5,5 DEDANS.
    j = _q({"claim": "5.5", "op": "percent_change", "inputs": [
        {"value": "1234000", "step": "1000"},
        {"value": "1302000", "step": "1000"}]}).json()
    assert j["verdict"] == "consistent"


def test_r4_percent_change_contredit():
    # claim 6,0 : hors (max 5.593838670449939) — gap ~0.406
    j = _q({"claim": "6.0", "op": "percent_change", "inputs": [
        {"value": "1234000", "step": "1000"},
        {"value": "1302000", "step": "1000"}]}).json()
    assert j["verdict"] == "contradicted"
    from fractions import Fraction
    assert 0.4 < float(Fraction(j["gap"])) < 0.41


def test_r5_sum_ecart_reel():
    # somme exacte des composantes 1 200 + 3 400 + 8 823 = 13 423 ;
    # claim 13 425 au pas 1 = [13424.5, 13425.5] vs intervalle somme
    # [13421.5, 13424.5] (3 composantes au pas 1 = +/- 1.5) :
    # gap 1.0 — contradite mais a la borne : le total « 1 en trop »
    # du rapport 13F est le cas nominal.
    j = _q({"claim": "13425", "claim_step": "1", "op": "sum",
            "inputs": [
        {"value": "1200", "step": "1"}, {"value": "3400", "step": "1"},
        {"value": "8823", "step": "1"}]}).json()
    assert j["verdict"] == "consistent"  # contact en 13424.5
    assert j["contact"] == "boundary"


def test_r6_precision_absente_refusee_par_nom():
    # pas de step = pas de jugement : « 681000 » sans pas publie ne dit
    # rien de sa tolerance. La porte refuse et nomme le champ.
    r = _q({"claim": "681000", "op": "identity",
            "inputs": [{"value": "680934"}]})
    assert r.status_code == 400
    assert "step" in str(r.json())


def test_r7_operation_hors_jeu_refusee():
    r = _q({"claim": "3", "op": "harmonic_mean", "inputs": [
        {"value": "1", "step": "1"}, {"value": "2", "step": "1"}]})
    assert r.status_code == 400
    assert "op" in str(r.json())


def test_r8_arity_refusee():
    r = _q({"claim": "1", "op": "percent_change", "inputs": [
        {"value": "10", "step": "1"}]})
    assert r.status_code == 400
    assert "inputs" in str(r.json())


def test_r9_claim_non_numeric_refusee():
    r = _q({"claim": "environ quatre-vingt-mille", "op": "identity",
            "inputs": [{"value": "1", "step": "1"}]})
    assert r.status_code == 400
    assert "claim" in str(r.json())


def test_r10_step_non_public_refuse():
    # un step invente (7) n'est un pas de publication d'aucune source :
    # les pas admis sont les puissances de dix nommees.
    r = _q({"claim": "10", "op": "identity",
            "inputs": [{"value": "10", "step": "7"}]})
    assert r.status_code == 400
    assert "step" in str(r.json())
