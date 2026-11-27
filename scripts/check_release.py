"""Confere o SHA-256 da imagem Docker entregue pelo GitHub Actions."""

import hashlib
from pathlib import Path


ARQUIVO = Path("ecocoleta-image.tar.gz")
CHECKSUM = Path("ecocoleta-image.sha256")


def main():
    linha = CHECKSUM.read_text(encoding="utf-8").strip()
    esperado, nome = linha.split(maxsplit=1)
    if nome.lstrip("*") != ARQUIVO.name or len(esperado) != 64:
        raise ValueError("Arquivo de checksum inválido.")
    digest = hashlib.sha256()
    with ARQUIVO.open("rb") as entrada:
        for bloco in iter(lambda: entrada.read(1024 * 1024), b""):
            digest.update(bloco)
    if digest.hexdigest().lower() != esperado.lower():
        raise ValueError("SHA-256 não confere com a imagem entregue.")
    print(f"CHECKSUM_OK: {ARQUIVO.name} = {esperado}")


if __name__ == "__main__":
    main()
