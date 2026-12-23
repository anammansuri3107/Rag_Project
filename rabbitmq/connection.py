
"""
connection.py
Creates a connection with CloudAMQP RabbitMQ.
"""

import pika
from config import CLOUDAMQP_URL

def get_rabbitmq_connection():
    """Connect Python to the CloudAMQP server."""

    if not CLOUDAMQP_URL:
        raise ValueError("CLOUDAMQP_URL is missing in .env")

    # Read the connection URL and its SSL settings
    parameters = pika.URLParameters(CLOUDAMQP_URL)

    # Establish connection with RabbitMQ
    connection = pika.BlockingConnection(parameters)

    return connection