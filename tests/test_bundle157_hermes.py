# Bundle 157_hermes — trio vérificateurs (registre vague-1, reçus
# 7a9c9a00 / 9ea0b72c / 4ab3eee5, REDEMANDE 27-11 puis admis ; les
# SUSPECT-DUPLICATE sont précisément ce que les tests montrent faux chez
# les voisins : money_split rend 29/7 là où la publie est 30/6 parce que
# la MÉTHODE n'était pas nommée ; sort_multi trie des clés fournies mais
# ne CALCULE pas le face-à-face ; math_calc rend 30 décimales là où la
# fraction réduite est la réponse).
# Golds tracés main 29-11 : les définitions des méthodes font foi
# (D'Hondt = quotients v/1, v/2, v/3 ; Sainte-Lague = v/1, v/3, v/5 ;
# Hare LR = quota + plus forts restes ; RFEF Art. 201 = points, puis
# face-à-face entre ex aequo, puis difference generale, puis buts).
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


# ---------- seat_allocation ----------

def test_s1_dhondt_g1():
    r = client.post("/api/v1/vote/seats", json={
        "method": "dhondt", "seats": 8,
        "votes": {"A": 100000, "B": 80000, "C": 30000}}).json()
    assert r["seats"] == {"A": 4, "B": 3, "C": 1}


def test_s2_methodes_divergent_meme_input():
    # LE gold de distinction : meme scrutin, deux methodes, deux
    # assemblées. Sans methode nommee, la porte ne devine pas.
    v = {"A": 100000, "B": 90000, "C": 40000, "D": 30000}
    d = client.post("/api/v1/vote/seats", json={
        "method": "dhondt", "seats": 10, "votes": v}).json()["seats"]
    s = client.post("/api/v1/vote/seats", json={
        "method": "sainte_lague", "seats": 10, "votes": v}).json()["seats"]
    assert d == {"A": 4, "B": 4, "C": 1, "D": 1}
    assert s == {"A": 4, "B": 3, "C": 2, "D": 1}


def test_s3_hare_et_quota():
    r = client.post("/api/v1/vote/seats", json={
        "method": "hare_lr", "seats": 8,
        "votes": {"A": 100000, "B": 80000, "C": 30000}}).json()
    assert r["seats"] == {"A": 4, "B": 3, "C": 1}
    assert r["quota"] == "26250"


def test_s4_seuil_exclude_nomme():
    # 5 % a la turque : D sous le seuil est EXCLUE et dit, pas diluee.
    r = client.post("/api/v1/vote/seats", json={
        "method": "dhondt", "seats": 10, "threshold": "5",
        "votes": {"A": 100000, "B": 90000, "C": 40000,
                  "D": 4000}}).json()
    assert r["seats"]["D"] == 0
    assert "D" in [e["list"] for e in r["excluded"]]


def test_s5_egalite_dernier_siege_nommee():
    # 1 siege, 100/100 : la methode ne tranche pas, la porte non plus —
    # tie nommee, aucun siege attribue au hasard.
    r = client.post("/api/v1/vote/seats", json={
        "method": "dhondt", "seats": 1, "votes": {"A": 100, "B": 100}})
    j = r.json()
    assert r.status_code == 200 and "tie" in j and j["seats"]["A"] == 0


def test_s6_methode_inconnue_refusee():
    r = client.post("/api/v1/vote/seats", json={
        "method": "dutch_veiling", "seats": 4, "votes": {"A": 1, "B": 1}})
    assert r.status_code == 400 and "method" in str(r.json())


def test_s7_sieges_incoherents_refuses():
    r = client.post("/api/v1/vote/seats", json={
        "method": "dhondt", "seats": -3, "votes": {"A": 100}})
    assert r.status_code == 400 and "seats" in str(r.json())


# ---------- standings_tiebreak_named ----------

LALIGA = {"regulation": "laliga_rfef_2019", "points_win": 3,
          "points_draw": 1, "criteria": [
              "head_to_head_points", "head_to_head_goal_diff",
              "goal_diff", "goals_scored"]}


def test_p1_face_a_face_prime_sur_difference():
    # LE gold LaLiga (douleur B9 ee549ecc) : X et Y a 60 points ; Y a une
    # difference particuliere globale meilleure (+30 contre +5), mais X
    # a battu Y en face-a-face — RFEF 2019 : X est premier.
    body = {"regulation": "laliga_rfef_2019", "teams": [
        {"name": "X", "played": 38, "won": 19, "drawn": 3, "lost": 16,
         "gf": 60, "ga": 55},
        {"name": "Y", "played": 38, "won": 19, "drawn": 3, "lost": 16,
         "gf": 85, "ga": 55}],
        "results": [
            {"home": "X", "away": "Y", "hg": 2, "ag": 1},
            {"home": "Y", "away": "X", "hg": 0, "ag": 3}]}
    # X: 19V font dont 2 contre Y -> points egaux ; le h2h : X 6 pts, Y 0
    r = client.post("/api/v1/sport/standings", json=body).json()
    assert r["order"][0] == "X"
    assert r["decided_by"]["X"] == "head_to_head_points"


def test_p2_trie_ex_aequo_reste_nomme():
    body = {"regulation": "goal_diff_then_goals", "teams": [
        {"name": "P", "won": 10, "drawn": 0, "lost": 0, "gf": 30, "ga": 10},
        {"name": "Q", "won": 10, "drawn": 0, "lost": 0, "gf": 30, "ga": 10}],
        "results": []}
    r = client.post("/api/v1/sport/standings", json=body).json()
    assert r["tie_unresolved"] == ["P", "Q"] or "tie" in str(r)


def test_p3_regulation_inconnue_refusee():
    r = client.post("/api/v1/sport/standings", json={
        "regulation": "uefa_knockout", "teams": [], "results": []})
    assert r.status_code == 400 and "regulation" in str(r.json())


# ---------- weighted_mean_exact ----------

def test_m1_fraction_exacte():
    # gold main : (12*3 + 7.5*5) / 8 = (36+37.5)/8 = 73.5/8 = 147/16
    r = client.post("/api/v1/math/weighted-mean", json={
        "values": ["12", "7.5"], "weights": ["3", "5"]}).json()
    assert r["exact"] == "147/16"
    assert r["decimal"] == "9.1875"


def test_m2_somme_des_poids_rendue():
    r = client.post("/api/v1/math/weighted-mean", json={
        "values": ["10", "20"], "weights": ["0.3", "0.7"]}).json()
    assert r["weight_sum"] == "1"
    assert r["exact"] == "17"  # (3+14)/1


def test_m3_poids_tous_nuls_refuses():
    r = client.post("/api/v1/math/weighted-mean", json={
        "values": ["1", "2"], "weights": ["0", "0"]})
    assert r.status_code == 400 and "weights" in str(r.json())


def test_m4_longueurs_incoherentes_refusees():
    r = client.post("/api/v1/math/weighted-mean", json={
        "values": ["1", "2"], "weights": ["1"]})
    assert r.status_code == 400 and "weights" in str(r.json())
