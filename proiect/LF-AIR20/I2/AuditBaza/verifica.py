"""Execută auditul offline și verifică fișierele regenerabile, octet cu octet."""

from inventar import D, REF
import subprocess, sys, hashlib


def run():
    if not __debug__:
        raise SystemExit("Nu folosiți -O; verificările necesită assert.")
    for script in ("inventar", "geometrie", "interfete", "clasifica", "bilant"):
        print(">>", script, flush=True)
        subprocess.run([sys.executable, "-B", script + ".py"], check=True, cwd=D)
    lines = (D / "Rezultate.sha256").read_text(encoding="utf8").splitlines()
    bad = []
    for l in lines:
        sha, name = l.split("  ", 1)
        f = D / name
        if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest() != sha:
            bad.append(name)
    if bad:
        raise SystemExit("Diferențe la " + ", ".join(bad))
    print("Control SHA-256 trecut:", len(lines), "rezultate identice pentru", REF)


if __name__ == "__main__":
    run()
