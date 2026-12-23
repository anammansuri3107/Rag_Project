
import pika
import json
from config import CLOUDAMQP_URL


def send_message(file_path, file_name, org_id):

    # Connect to RabbitMQ
    params = pika.URLParameters(CLOUDAMQP_URL)
    connection = pika.BlockingConnection(params)
    channel = connection.channel()

    # Create document queue
    channel.queue_declare(
        queue="document_queue",
        durable=True
    )

    # Document details
    message = {
        "file_path": file_path,
        "file_name": file_name,
        "org_id": org_id
    }

    # Send document to queue
    channel.basic_publish(
        exchange="",
        routing_key="document_queue",
        body=json.dumps(message),
        properties=pika.BasicProperties(delivery_mode=2)
    )

    print("Document task sent successfully!")

    connection.close()
