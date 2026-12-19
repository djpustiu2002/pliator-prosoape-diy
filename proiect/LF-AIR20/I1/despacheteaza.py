"""Reface modelele C380-I1 la căile de lucru și le verifică. Numai Python 3 standard."""
import hashlib
import json
import lzma
from pathlib import Path

I1 = Path(__file__).resolve().parent
ARHIVA = I1 / 'Modele'
DESTINATII = {
    'Integrare/C380-I1.glb',
    'Integrare/C380-I1_PARTIAL_LFM700_E50.step',
    'LFM/LFM_500.step',
    'LFM/LFM_700.step',
}


def verifica(date, suma, nume):
    if hashlib.sha256(date).hexdigest() != suma:
        raise ValueError(f'SHA-256 diferit: {nume}. Verificați copia locală.')


def extrage():
    modele = json.loads((ARHIVA / 'manifest.json').read_text(encoding='utf-8'))
    if set(modele) != DESTINATII:
        raise ValueError('Manifestul nu corespunde celor patru modele C380-I1.')
    for nume, fisa in modele.items():
        iesire = I1 / nume
        if iesire.parent.is_symlink() or iesire.is_symlink():
            raise ValueError(f'Destinație indirectă: {nume}')
        blocuri = []
        for parte, suma in sorted(fisa['parti_sha256'].items()):
            if Path(parte).name != parte or not parte.startswith(iesire.name + '.xz'):
                raise ValueError(f'Parte nepermisă: {parte}')
            date = (ARHIVA / parte).read_bytes()
            verifica(date, suma, parte)
            blocuri.append(date)
        model = lzma.decompress(b''.join(blocuri), format=lzma.FORMAT_XZ)
        verifica(model, fisa['sha256'], nume)
        if len(model) != fisa['octeti']:
            raise ValueError(f'Lungime diferită: {nume}')
        if iesire.exists():
            verifica(iesire.read_bytes(), fisa['sha256'], nume)
        else:
            iesire.parent.mkdir(exist_ok=True)
            with iesire.open('xb') as destinatie:
                destinatie.write(model)
            verifica(iesire.read_bytes(), fisa['sha256'], nume)
        print(f"OK  {nume}  SHA-256 {fisa['sha256']}")


if __name__ == '__main__':
    try:
        extrage()
    except (OSError, ValueError, KeyError, lzma.LZMAError) as eroare:
        raise SystemExit(f'Extragere oprită: {eroare}') from eroare
