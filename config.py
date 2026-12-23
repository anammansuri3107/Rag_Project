"""
config.py
All the settings of the project are kept here, so you can change them in one place.
"""
import os
from dotenv import load_dotenv

# Read the .env file (it holds our secret Groq key)
# override=True means: the .env file always wins over Windows system variables
load_dotenv(override=True)

# .strip() removes hidden spaces; the .replace calls remove quotes if you added any
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip().replace('"', "").replace("'", "")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
# Embedding model: runs on your own computer, free, no API key needed
EMBEDDING_MODEL = "all-MiniLM-L6-v2"

# Chunking settings (sizes are in characters)
CHUNK_SIZE = 800      # how big one chunk is
CHUNK_OVERLAP = 150   # how much of the previous chunk we repeat (keeps meaning together)

# How many best-matching chunks we send to the LLM
TOP_K = 4

# Folders
UPLOAD_FOLDER = "uploads"
VECTOR_DB_FOLDER = "vector_db"

#rabbitmq
# RabbitMQ connection
CLOUDAMQP_URL = os.getenv("CLOUDAMQP_URL", "").strip()
RABBITMQ_QUEUE = "document_ingestion"
