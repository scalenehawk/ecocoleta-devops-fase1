"""Orquestra a demonstração local com Docker Compose."""

import argparse
import subprocess


def main():
    analisador = argparse.ArgumentParser(description=__doc__)
    analisador.add_argument("acao", choices=["up", "up-image", "down", "status"])
    acao = analisador.parse_args().acao
    comandos = {
        "up": ["docker", "compose", "up", "-d", "--build", "--wait"],
        "up-image": ["docker", "compose", "up", "-d", "--no-build", "--wait"],
        "down": ["docker", "compose", "down", "--remove-orphans"],
        "status": ["docker", "compose", "ps"],
    }
    subprocess.run(comandos[acao], check=True)


if __name__ == "__main__":
    main()
