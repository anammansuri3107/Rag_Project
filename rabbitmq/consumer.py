
import pika
import json

from config import CLOUDAMQP_URL
from rag_pipeline import ingest_document
from database import documents

# Connect to RabbitMQ
params = pika.URLParameters(CLOUDAMQP_URL)
connection = pika.BlockingConnection(params)
channel = connection.channel()

# Create document queue
channel.queue_declare(
    queue="document_queue",
    durable=True
)


# Receive and process documents
def receive_message(ch, method, properties, body):

    document = json.loads(body.decode())

    file_path = document["file_path"]
    file_name = document["file_name"]
    org_id = document["org_id"]

    print("Processing:", file_name)

    # Try processing maximum 3 times
    for attempt in range(3):

        try:
            # Update status
            documents.update_one(
                {"file_name": file_name, "org_id": org_id},
                {"$set": {"status": "processing"}}
            )

            # Process document
            chunk_count = ingest_document(
                file_path, file_name, org_id
            )

            # Update status to completed
            documents.update_one(
                {"file_name": file_name, "org_id": org_id},
                {"$set": {
                    "status": "completed",
                    "chunk_count": chunk_count
                }}
            )

            print("Document processed successfully!")
            print("Chunks saved:", chunk_count)

            # Confirm message
            ch.basic_ack(delivery_tag=method.delivery_tag)
            return

        except Exception as error:
            print("Attempt", attempt + 1, "failed:", error)

    # All 3 attempts failed
    documents.update_one(
        {"file_name": file_name, "org_id": org_id},
        {"$set": {"status": "failed"}}
    )

    print("Document failed after 3 attempts")

    # Confirm message so it is not processed again
    ch.basic_ack(delivery_tag=method.delivery_tag)


# Listen for messages
channel.basic_consume(
    queue="document_queue",
    on_message_callback=receive_message
)

print("Worker is waiting for documents...")

channel.start_consuming()
