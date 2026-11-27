"""Demonstra cadastro e consulta reais pela API publicada pelo Compose."""

import json
from urllib.request import Request, urlopen


BASE = "http://127.0.0.1:8080"


def chamar(caminho, dados=None):
    corpo = json.dumps(dados, ensure_ascii=False).encode("utf-8") if dados else None
    requisicao = Request(BASE + caminho, data=corpo)
    if corpo:
        requisicao.add_header("Content-Type", "application/json; charset=utf-8")
    with urlopen(requisicao, timeout=10) as resposta:
        return resposta.status, json.load(resposta)


def main():
    status, saude = chamar("/health")
    assert status == 200 and saude["status"] == "ok"
    status, criado = chamar("/pontos", {
        "nome": "Ecoponto Centro", "bairro": "Centro", "materiais": ["papel", "vidro"]
    })
    assert status == 201 and criado["nome"] == "Ecoponto Centro"
    status, listado = chamar("/pontos?material=papel")
    assert status == 200 and any(p["id"] == criado["id"] for p in listado["pontos"])
    print("DEMO_OK: health 200; POST /pontos 201; GET /pontos?material=papel 200")
    print(f"Ponto demonstrado: {criado['id']} - {criado['nome']}")


if __name__ == "__main__":
    main()
