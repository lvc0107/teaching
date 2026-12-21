"""Use a conditional DynamoDB update to sell one item exactly once.

Both clients target DynamoDB Local and start their update together. The
condition stock >= 1 and decrement are evaluated atomically by DynamoDB, so
only one request succeeds; a conditional-check failure means another buyer
already acquired the item. Other client errors are re-raised. The table name
is unique per run and the finally block deletes the temporary table. A local
DynamoDB service must be running at 127.0.0.1:8000; no AWS account is used.

Both requests may arrive concurrently; DynamoDB evaluates each condition and
update atomically for the item:

    request A: Condition stock >= 1 + decrement -> succeeds; stock becomes 0
    request B: Condition stock >= 1 + decrement -> condition fails
    response:  one success, one ConditionalCheckFailedException

The condition is part of the update request, not a separate read followed
by a write. This is what prevents both clients from claiming the same item.
"""
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4
import boto3
from botocore.exceptions import ClientError


def new_client():
    return boto3.client(
        "dynamodb", endpoint_url="http://127.0.0.1:8000",
        region_name="us-east-1", aws_access_key_id="local",
        aws_secret_access_key="local",
    )


if __name__ == "__main__":
    name = f"threading-demo-{uuid4()}"
    client = new_client()
    client.create_table(
        TableName=name,
        KeySchema=[{"AttributeName": "product_id", "KeyType": "HASH"}],
        AttributeDefinitions=[{"AttributeName": "product_id", "AttributeType": "S"}],
        BillingMode="PAY_PER_REQUEST",
    )
    key = {"product_id": {"S": "123"}}
    start = Barrier(2)

    def buy():
        with new_client() as connection:
            start.wait(timeout=10)
            try:
                connection.update_item(
                    TableName=name, Key=key,
                    UpdateExpression="SET stock = stock - :one",
                    ConditionExpression="stock >= :one",
                    ExpressionAttributeValues={":one": {"N": "1"}},
                )
                return True
            except ClientError as exc:
                if exc.response["Error"]["Code"] == "ConditionalCheckFailedException":
                    return False
                raise

    try:
        client.get_waiter("table_exists").wait(TableName=name)
        client.put_item(TableName=name,
                        Item={**key, "stock": {"N": "1"}})
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = [pool.submit(buy) for _ in range(2)]
            results = [f.result() for f in futures]
        item = client.get_item(TableName=name, Key=key, ConsistentRead=True)["Item"]
        stock = int(item["stock"]["N"])
        print(f"Results: {results} | stock: {stock}")
        assert sum(results) == 1 and stock == 0
    finally:
        client.delete_table(TableName=name)
        client.close()
