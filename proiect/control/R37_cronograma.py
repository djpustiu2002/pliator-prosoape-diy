"""Lot mixt conservator. Timpi de calcul în secunde, fără suprapunere la schimbare."""
from math import isfinite
from R36_cronograma import Scenario, lot
from R37_secventa import FORMATS, Recipe, blade_positions


def preposition_s(recipe, scenario):
    """Ambele lame simultan, dus și întors, la viteza medie a cursei de pliere."""
    park, ready, fold = blade_positions(recipe)
    return 2 * (ready-park) / (fold-ready) * max(scenario.blades_s)


def mixed(recipes, *, setup_s, settle_s, scenario=Scenario(), permit=None, fixed49=False):
    """Primul prosop este deja pliat longitudinal. La schimbare se golește linia."""
    if type(fixed49) is not bool or not all(isfinite(x) and x > 0 for x in (setup_s, settle_s)):
        raise ValueError("Timpi de schimbare sau stabilizare invalizi")
    rows = []
    previous = None
    ready = free = 0
    for n, recipe in enumerate(recipes, 1):
        extra = preposition_s(recipe, scenario)
        changing = previous is not None and previous != recipe
        if changing:
            # Intrare Y−980, centru LF Y770. Profil trapezoidal al noii rețete.
            v = recipe.speed
            reload = (1750 + recipe.length/2)/v + v/scenario.acceleration
            ready = free + setup_s + reload + sum(scenario.blades_s) + extra
        index = scenario.index_s if not fixed49 and previous and recipe.direction > 0 else 0
        start = max(ready, free + index)
        if permit and not permit(n, recipe, start):
            break
        ref = lot(recipe, scenario, count=2)[0]
        # R36 include întoarcerea 49→47 la fiecare dublu. O taxăm doar dacă urmează dublu.
        back = scenario.index_s if recipe.direction > 0 else 0
        free = start + ref["free34"] - back*(2 if fixed49 else 1) + settle_s
        ready = start + ref["next_lf"] + extra
        rows.append(dict(width=recipe.width, change=changing, release=start, free34=free,
                         preposition_s=extra, lf_cycle_s=sum(scenario.blades_s)+extra))
        previous = recipe
    return rows


if __name__ == "__main__":
    for speed in (180,250,300):
        batch = [Recipe(w,FORMATS[w],speed) for w in (500,1000,700,700,900,500)]
        for fixed in (False, True):
            rows = mixed(batch, setup_s=15, settle_s=.16, fixed49=fixed)
            print("49 fix" if fixed else "47/49", speed, "mm/s | plecări LF",
                  [round(x["release"],2) for x in rows], "| liber 34", round(rows[-1]["free34"],2))
