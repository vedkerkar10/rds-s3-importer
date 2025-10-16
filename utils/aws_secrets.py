import boto3
import json

def get_secret(secret_name: str, region_name: str) -> dict:
    client = boto3.client("secretsmanager", region_name=region_name)
    response = client.get_secret_value(SecretId=secret_name)
    secret_str = response["SecretString"]
    return json.loads(secret_str)

# print(get_secret("/test/zmx/rds-user", "us-east-1"))
