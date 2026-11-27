"""Cria a tabela de demonstração no DynamoDB Local, com espera pela inicialização."""

import os
import time

import boto3
from botocore.exceptions import EndpointConnectionError


def main():
    recurso = boto3.resource("dynamodb", endpoint_url=os.environ["DYNAMODB_ENDPOINT_URL"])
    nome = os.environ["TABLE_NAME"]
    for tentativa in range(30):
        try:
            if nome not in recurso.meta.client.list_tables()["TableNames"]:
                tabela = recurso.create_table(
                    TableName=nome,
                    KeySchema=[{"AttributeName": "id", "KeyType": "HASH"}],
                    AttributeDefinitions=[{"AttributeName": "id", "AttributeType": "S"}],
                    BillingMode="PAY_PER_REQUEST",
                )
                tabela.wait_until_exists()
            print(f"Tabela {nome} pronta", flush=True)
            return
        except EndpointConnectionError:
            if tentativa == 29:
                raise
            time.sleep(2)


if __name__ == "__main__":
    main()
