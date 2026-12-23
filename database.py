
from pymongo import MongoClient
import os

# STEP 1: Connect to MongoDB
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017/")

client = MongoClient(MONGO_URL)

# STEP 2: Select our database
db = client["knowledge_management"]

# STEP 3: Create collection references
users = db["users"]

organizations = db["organizations"]

memberships= db["memberships"]

documents = db["documents"]

# STEP 4: Create indexes
users.create_index("email", unique=True)

memberships.create_index(
    [("user_id", 1), ("organization_id", 1)],
    unique=True
)

# STEP 5: Test MongoDB connection
try:
    client.admin.command("ping")
    print("MongoDB connected successfully!")

except Exception as error:
    print("MongoDB connection failed:", error)
