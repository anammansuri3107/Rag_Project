
import pika
from config import CLOUDAMQP_URL

# Connect to CloudAMQP
params = pika.URLParameters(CLOUDAMQP_URL)
connection = pika.BlockingConnection(params)

print("RabbitMQ Connected Successfully!")

# Create a channel
channel = connection.channel()

# Create a queue
channel.queue_declare(queue="test_queue")

print("Queue Created Successfully!")

# Close connection
connection.close()
