"""Banc virtual optimist + injectarea defectelor. Niciun I/O real."""

from k36 import LAND, LEN, LOT, OUT, PE, Y0, Speeds, rollers
from automat import PLC, IDLE_FALSE


def idle(u=16.65):
    return dict.fromkeys(IDLE_FALSE, False) | dict(
        jet=None,
        putere=True,
        siguranta=True,
        protectii=True,
        aer=True,
        aval=True,
        variatoare=True,
        unic=True,
        date=True,
        gol=True,
        oprit=True,
        sus=True,
        B_deschis=True,
        fara_jet=True,
        frana=True,
        cuplu=False,
        limite_ok=True,
        traversare=True,
        varfuri=True,
        lot_ok=True,
        xs=625 - u,
        xd=775 + u,
        u=u,
    )


def run_x(plc, env, cmd="ZERO", arg=None, inject=None, log=None):
    if not plc.press(cmd, env, arg):
        return False
    while plc.mode == "REGLAJ":
        t, name, u, brake, torque = plc.xnext
        s = idle(u) | dict(
            frana=brake,
            cuplu=torque,
            t=t,
            ref_s=abs(u) <= 0.101,
            ref_d=abs(u) <= 0.051,
            varfuri=name == "PROBA",
        )
        if inject:
            inject(name, s)
        if log is not None:
            log.append((cmd, arg, t, name, s["xs"], s["xd"], u, brake, torque))
        if not plc.scan(s):
            return False
        env.update(s)
    return True


def ready(lot, near=0, speeds=Speeds()):
    p = PLC(near, speeds)
    s = idle()
    if not (
        p.press("RESET", s)
        and run_x(p, s)
        and run_x(p, s, "WIDTH", lot.w)
        and p.press("SELECT", s, lot)
        and p.press("START", s)
    ):
        raise ValueError(p.reason)
    return p, s


def stimulus(p, env):
    """Banda ideală urmărește exact profilul, martorii textili sunt simulați separat de PLC."""
    f, t, q, v = p.next
    name = f["phase"]
    w, L = p.lot.w, p.lot.length
    n = t - f["t0"]
    eps = 1e-7

    def on(x, lo, hi):
        return lo - eps <= x < hi - eps

    a = Y0 + q["A"]
    z = q["z"]
    fold = q["p"]
    i = q["i"]
    r = q["r"]
    front = a - 2 * max(0, a - (2810 + L / 2))
    tail = a - L
    E = p.lot.screen()
    y31, y32 = rollers(E["final"], E["g_F1"])
    pack = L / (4 if w == 700 else 2)

    def occupied(y):
        return on(r, LAND - y, LAND - y + pack)

    prior = p.model["phases"][len(p.history) - 1]["jet"] if p.history else None
    jet = f["jet"] if n >= 0.02 - eps else prior
    oc = on(fold, 215, 215 + L / 2)
    grip = (
        name in ("DOVADA", "RETRAGERE", "URMARIRE", "PRINS")
        or name
        in ("COBORARE", "DIRECT", "INDEX", "FRANA_INDEX", "ZERO_C", "INVERSARE", "JET", "PRELUARE")
        and fold < 215 + L / 2 - eps
    )
    s = env | {k: q[k] for k in ("A", "B", "C", "b", "z")} | {"v" + k: v[k] for k in "ABC"}
    s.update(
        t=t,
        b_d=q["b"],
        force=0.65 if grip else 0.0,
        priza=grip,
        U=fold >= 80 - eps and (grip or name in ("INSERTIE", "PREPRINDERE")),
        sus=z >= 1009.9,
        jos=z <= 870.1,
        tractiune=True,
        role_sus=True,
        jet=jet,
        fara_jet=jet is None,
        B_deschis=q["b"] <= 0.1,
        oprit=max(abs(v[k]) for k in "ABC") < 0.01,
        intrare=on(a, PE, PE + L),
        patinaS=on(a, 2020, 2020 + L),
        patinaD=on(a, 2020, 2020 + L),
        punte=front >= 2900 - eps and tail < 2900 - eps,
        canal=oc,
        centruLF=name == "CONFIRMA_LF",
        latime_ok=True,
        pliu_s=name in ("PAUZA", "LF_D", "ASEZARE"),
        pliu_d=name == "ASEZARE",
        centruF1=name == "CENTRARE",
        contact=on(fold, 400, 400 + L / 2),
        R31=occupied(y31),
        R32=w == 700 and i >= y32 - LAND - eps and r < 350 - y32 + LAND - eps,
        iesire=occupied(OUT[0]),
        aval55=occupied(OUT[1]),
        mijloc=abs(i - 350) < 0.5,
        fereastra=w == 700 and 0.5 < r < 25,
        depus=fold >= 400 + L / 2 - eps,
        gol=name == "GOLIRE",
    )
    return s


def play(p, env, inject=None, hook=None):
    while p.mode not in ("GOL", "BLOCAT"):
        s = stimulus(p, env)
        if inject:
            inject(p.mode, s)
        if hook:
            hook(p, s)
        if not p.scan(s):
            break
    return p


def run(w, inject=None, near=0, speeds=Speeds(), hook=None):
    return play(*ready(LOT[w], near, speeds), inject, hook)


# fază, semnal, valoare injectată, alarmă așteptată
CASES = [
    ("ALIMENTARE", "intrare", False, "LIPSA_intrare"),
    ("ALIMENTARE", "intrare", True, "FRONT_intrare"),
    ("ALIMENTARE", "unic", False, "LIPSA_UNIC"),
    ("CONFIRMA_LF", "centruLF", False, "CENTRU_LF"),
    ("CONFIRMA_LF", "latime_ok", False, "CENTRU_LF"),
    ("LF_S", "jet", None, "PRESIUNE_JET"),
    ("PAUZA", "pliu_s", False, "PLIERE_S"),
    ("LF_D", "jet", "S", "PRESIUNE_JET"),
    ("ASEZARE", "pliu_d", False, "PLIERE_D"),
    ("TRANSFER", "patinaD", False, "LIPSA_patinaD"),
    ("TRANSFER", "punte", False, "LIPSA_punte"),
    ("TRANSFER", "intrare", True, "DUBLU_intrare"),
    ("TRANSFER", "A", 0, "URMARIRE_A"),
    ("TRANSFER", "frana", False, "X_FRANA"),
    ("TRANSFER", "xs", 625, "X_DECALAJ"),
    ("CENTRARE", "centruF1", False, "CENTRU_F1"),
    ("APROPIERE", "z", 1010, "LAMA"),
    ("INSERTIE", "vB", 15, "URMARIRE_B"),
    ("INSERTIE", "U", False, "F1_BUCLA"),
    ("PREPRINDERE", "b_d", 9, "B_INCLINARE"),
    ("PREPRINDERE", "force", 1.1, "SUPRASARCINA_B"),
    ("DOVADA", "priza", False, "LIPSA_PRIZA"),
    ("DOVADA", "role_sus", False, "PRESOARE_F1"),
    ("RETRAGERE", "force", 0, "LIPSA_PRIZA"),
    ("URMARIRE", "priza", False, "LIPSA_PRIZA"),
    ("PRINS", "aer", False, "LIPSA_AER"),
    ("COBORARE", "canal", False, "LIPSA_canal"),
    ("COBORARE", "contact", True, "CONTACT_FALS"),
    ("COBORARE", "contact", False, "CONTACT_LIPSA"),
    ("COBORARE", "tractiune", False, "ALUNECARE"),
    ("COBORARE", "priza", False, "PIERDERE_TRACTIUNE"),
    ("ELIBEREAZA", "depus", False, "COADA_IN_AER"),
    ("DESCHIDE", "aval", False, "LIPSA_AVAL"),
    ("EVACUARE", "iesire", False, "LIPSA_iesire"),
    ("EVACUARE", "aval55", False, "LIPSA_aval55"),
    ("EVACUARE", "putere", False, "LIPSA_PUTERE"),
    ("FRANA_C", "date", False, "LIPSA_DATE"),
    ("GOLIRE", "gol", False, "NU_E_GOL"),
]
EXTRA = {
    500: [
        ("DIRECT", "jet", "J40", "J40_INTERZIS"),
        ("DIRECT", "R32", True, "F2_INTERZIS"),
        ("DIRECT", "R31", False, "LIPSA_R31"),
    ],
    700: [
        ("INDEX", "R32", False, "LIPSA_R32"),
        ("INDEX", "C", 0, "URMARIRE_C"),
        ("FRANA_INDEX", "mijloc", False, "INDEX_GRESIT"),
        ("FRANA_INDEX", "oprit", False, "ZERO_C"),
        ("ZERO_C", "R32", False, "COADA_R32"),
        ("INVERSARE", "fereastra", False, "J40_FEREASTRA"),
        ("JET", "jet", None, "PRESIUNE_JET"),
        ("JET", "fereastra", False, "J40_PIERDUT"),
        ("PRELUARE", "R31", False, "LIPSA_R31"),
        ("PRELUARE", "canal", False, "COADA_canal"),
    ],
}


def faults():
    for w in LEN:
        for target, key, bad, code in CASES + EXTRA[w]:

            def alter(name, s):
                if name == target:
                    s[key] = bad

            p = run(w, alter)
            if (p.reason, p.mode, p.request, p.count) != (code, "BLOCAT", None, 0):
                raise AssertionError((w, target, key, bad, code, p.hmi()))
            yield dict(
                W=w,
                faza=target,
                semnal=key,
                fortat=str(bad),
                t_s=p.next[1],
                alarma=p.reason,
                cereri_active=0,
                piese=p.count,
            )
