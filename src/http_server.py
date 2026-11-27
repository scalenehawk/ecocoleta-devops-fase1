"""Adaptador HTTP para executar a mesma regra da Lambda em um contêiner."""

import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from .app import tratar
from .repository import DynamoRepository


class EcoColetaHandler(BaseHTTPRequestHandler):
    def _responder(self):
        url = urlsplit(self.path)
        if url.path == "/health" and self.command == "GET":
            corpo = b'{"status":"ok"}'
            self.send_response(200)
            self.send_header("content-type", "application/json; charset=utf-8")
            self.send_header("content-length", str(len(corpo)))
            self.end_headers()
            self.wfile.write(corpo)
            return

        tamanho = int(self.headers.get("content-length", "0"))
        corpo = self.rfile.read(tamanho).decode("utf-8") if tamanho else None
        consulta = {chave: valores[-1] for chave, valores in parse_qs(url.query).items()}
        evento = {
            "requestContext": {"http": {"method": self.command}},
            "rawPath": url.path,
            "body": corpo,
            "queryStringParameters": consulta,
        }
        resposta = tratar(evento, self.server.repositorio)
        dados = resposta["body"].encode("utf-8")
        self.send_response(resposta["statusCode"])
        self.send_header("content-type", resposta["headers"]["content-type"])
        self.send_header("content-length", str(len(dados)))
        self.end_headers()
        self.wfile.write(dados)

    def do_GET(self):
        self._responder()

    def do_POST(self):
        self._responder()


def main():
    tabela = os.environ["TABLE_NAME"]
    servidor = ThreadingHTTPServer(("0.0.0.0", 8080), EcoColetaHandler)
    servidor.repositorio = DynamoRepository(tabela)
    print("EcoColeta HTTP na porta 8080", flush=True)
    servidor.serve_forever()


if __name__ == "__main__":
    main()
