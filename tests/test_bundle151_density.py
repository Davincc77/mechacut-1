"""bundle 151 — /api/v1/kitchen/density : le pont volume<->masse SOURCÉ.

Oracle = le King Arthur Ingredient Weight Chart, lu 29-11 au source
(kingarthurbaking.com/learn/ingredient-weight-chart). Chaque attendu
ci-dessous est recalculé À LA MAIN depuis la valeur grammes PUBLIÉE du
chart, jamais recopié de la sortie du module.

Règles d'or vérifiées ici :
  * 1 cup = 16 tbsp = 48 tsp (facteurs PUBLIÉS, unités US).
  * la densité est stockée dans la MESURE du chart (1/2 cup, 1 tbsp…)
    et le moteur dérive g/cup — jamais une densité recopiée de tête.
  * même famille (cup<->tbsp, g<->kg) = REFUS nommé : aucune densité en
    jeu, c'est units/convert.
  * ingrédient hors table = REFUS nommé (granulated vs confectioners'
    sont DEUX poids différents, 198 vs 113).
  * flottant binaire = REFUS (0.1 binaire ≠ 0.1 décimal).
"""
import pytest

import densitykit as dk


def D(**kw):
    base = {"ingredient": "all-purpose flour", "amount": "1",
            "from": "cup", "to": "g"}
    base.update(kw)
    return base


# --- vecteurs PUBLIÉS rejoués (grammes par mesure du chart) ---
def test_flour_cup_to_grams():
    r = dk.density(D())["result"]
    assert r == {"min": "120", "max": "120", "unit": "g"}  # KA: 4 1/4 oz


def test_flour_two_cups():
    r = dk.density(D(amount="2"))["result"]
    assert r == {"min": "240", "max": "240", "unit": "g"}


def test_flour_oz():
    # 120 g = 4 1/4 oz (KA) -> 4.2329
    r = dk.density(D(to="oz"))["result"]
    assert r == {"min": "4.2329", "max": "4.2329", "unit": "oz"}


def test_honey_tbsp_and_cup():
    # KA: 1 tbsp = 21 g ; donc 1 cup = 336 g (PAS 340 — le 340 est la
    # table « starter » d'une AUTRE source, pêché et corrigé ce cycle)
    t = dk.density({"ingredient": "honey", "amount": "1", "from": "tbsp",
                    "to": "g"})["result"]
    assert t == {"min": "21", "max": "21", "unit": "g"}
    c = dk.density({"ingredient": "honey", "amount": "1", "from": "cup",
                    "to": "g"})["result"]
    assert c == {"min": "336", "max": "336", "unit": "g"}


def test_butter_half_and_whole_cup():
    # KA: 1/2 cup (1 stick) = 113 g ; 1 cup = 226 g (PAS 227)
    h = dk.density({"ingredient": "butter", "amount": "1/2", "from": "cup",
                    "to": "g"})["result"]
    assert h == {"min": "113", "max": "113", "unit": "g"}
    w = dk.density({"ingredient": "butter", "amount": "1", "from": "cup",
                    "to": "g"})["result"]
    assert w == {"min": "226", "max": "226", "unit": "g"}


def test_sugar_granulated():
    # KA: 7 oz = 198 g (PAS 200 — le 200 est un arrondi d'UN AUTRE site)
    r = dk.density({"ingredient": "granulated sugar", "amount": "1",
                    "from": "cup", "to": "g"})["result"]
    assert r == {"min": "198", "max": "198", "unit": "g"}


def test_water_identity():
    r = dk.density({"ingredient": "water", "amount": "227", "from": "g",
                    "to": "cup"})["result"]
    assert r == {"min": "1", "max": "1", "unit": "cup"}


def test_vegetable_oil_not_water():
    # KA: 7 oz = 198 g — l'huile n'est PAS 227 (densité ≠ eau)
    r = dk.density({"ingredient": "vegetable oil", "amount": "1",
                    "from": "cup", "to": "g"})["result"]
    assert r == {"min": "198", "max": "198", "unit": "g"}


def test_cocoa_half_cup_reference():
    # KA: 1/2 cup = 42 g -> 84 g/cup
    r = dk.density({"ingredient": "cocoa (unsweetened)", "amount": "1",
                    "from": "cup", "to": "g"})["result"]
    assert r == {"min": "84", "max": "84", "unit": "g"}


def test_baking_powder_tsp_reference():
    # KA: 1 tsp = 4 g -> 192 g/cup (48 tsp/cup)
    r = dk.density({"ingredient": "baking powder", "amount": "1",
                    "from": "cup", "to": "g"})["result"]
    assert r == {"min": "192", "max": "192", "unit": "g"}


def test_alias_sugar():
    r = dk.density({"ingredient": "sugar", "amount": "1", "from": "cup",
                    "to": "g"})["result"]
    assert r == {"min": "198", "max": "198", "unit": "g"}


def test_mixed_fraction_amount():
    # 2 1/2 cups = 2.5 * 120 = 300 g
    r = dk.density({"ingredient": "all-purpose flour", "amount": "2 1/2",
                    "from": "cup", "to": "g"})["result"]
    assert r == {"min": "300", "max": "300", "unit": "g"}


# --- refus nommés ---
def test_same_family_refused():
    with pytest.raises(dk.DensityError) as e:
        dk.density({"ingredient": "water", "amount": "1", "from": "cup",
                    "to": "tbsp"})
    assert "AUCUNE densité" in e.value.msg


def test_unknown_ingredient_refused():
    with pytest.raises(dk.DensityError) as e:
        dk.density({"ingredient": "this does not exist", "amount": "1",
                    "from": "cup", "to": "g"})
    assert e.value.field == "ingredient"


def test_bare_sugar_would_be_ambiguous_but_aliases():
    # « sugar » seul -> granulated (alias documenté) ; PAS de devinette
    # entre granulated et confectioners' : deux densités, deux clés.
    assert dk._resolve("sugar") == "granulated sugar"
    assert dk._resolve("powdered sugar") == "confectioners sugar (unsifted)"


def test_float_refused():
    with pytest.raises(dk.DensityError):
        dk.density({"ingredient": "water", "amount": 0.5, "from": "cup",
                    "to": "g"})


def test_zero_refused():
    with pytest.raises(dk.DensityError):
        dk.density({"ingredient": "water", "amount": "0", "from": "cup",
                    "to": "g"})


def test_unknown_unit_refused():
    with pytest.raises(dk.DensityError):
        dk.density({"ingredient": "water", "amount": "1", "from": "cup",
                    "to": "liter"})


def test_source_and_density_reported():
    out = dk.density(D())
    assert "King Arthur" in out["source"]
    assert out["density"]["grams_per_cup"]["min"] == "120"
    assert "scope_note" in out
