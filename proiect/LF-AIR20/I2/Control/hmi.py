"""Consolă HMI textuală, numai pe banc sintetic. Nu se conectează la utilaj."""

import json
from automat import PLC
from banc import idle, run_x, stimulus
from k36 import LOT

HELP = """BANC VIRTUAL K36 · nicio ieșire fizică · timpul avansează numai la comandă
RESET | ZERO | WIDTH 500 | SELECT 500 | START | PAS | FAZA | AUTO | STOP
LIPSA aer | LIPSA putere | LIPSA siguranta | LIPSA protectii | LIPSA aval
GOL_SIM (după incident: simulează intervenția externă) | STARE | IESIRE
Înlocuiți 500 cu 700 pentru lotul mare. ZERO și WIDTH rulează până la capăt."""


class HMI:
    def __init__(self):
        self.plc = PLC()
        self.env = idle()

    def command(self, text):
        parts = text.split()
        p = self.plc
        initial = p.mode
        if not parts or len(parts) > 2:
            raise ValueError("sintaxă")
        cmd = parts[0].upper()
        if (cmd in ("WIDTH", "SELECT", "LIPSA")) != (len(parts) == 2):
            raise ValueError("parametru")
        if cmd == "GOL_SIM":
            if p.mode != "BLOCAT":
                raise ValueError("doar după oprire")
            self.env = idle(self.env["u"])
        elif cmd == "LIPSA":
            k = parts[1].lower()
            if k not in ("aer", "putere", "siguranta", "protectii", "aval"):
                raise ValueError("permis")
            self.env[k] = False
            p.scan(self.env)
        elif cmd in ("WIDTH", "ZERO"):
            run_x(p, self.env, cmd, int(parts[1]) if cmd == "WIDTH" else None)
        elif cmd == "SELECT":
            p.press(cmd, self.env, LOT.get(int(parts[1])))
        elif cmd in ("START", "RESET", "STOP"):
            p.press(cmd, self.env)
        elif cmd in ("PAS", "FAZA", "AUTO"):
            phase = p.mode
            while p.mode not in ("GOL", "BLOCAT", "SELECTAT"):
                p.scan(stimulus(p, self.env))
                if cmd == "PAS" or cmd == "FAZA" and phase != p.mode:
                    break
        elif cmd != "STARE":
            raise ValueError("comandă necunoscută")
        if initial != "BLOCAT" and p.mode == "BLOCAT" and p.reason:
            self.env["gol"] = False
        return p.hmi()


def main():
    print(HELP)
    panel = HMI()
    while True:
        try:
            text = input("K36 > ").strip()
        except EOFError:
            return
        if text.upper() == "IESIRE":
            return
        try:
            print(json.dumps(panel.command(text), ensure_ascii=False))
        except ValueError as e:
            print("Sintaxă refuzată:", e)


if __name__ == "__main__":
    main()
