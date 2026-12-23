"""
main.py
The FastAPI server. It only show the page, receive uploads, answer questions,user regsitarion and login,JWT authentication.
Run it with:  uvicorn main:app --reload
"""
import os
import shutil
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
from database import users
from database import memberships
from database import documents
from vector_store import delete_document


#JWT 
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from bson import ObjectId
import jwt

#for user mongo
from pwdlib import PasswordHash
from database import organizations

from config import UPLOAD_FOLDER
#ampq
from rag_pipeline import answer_question
from rabbitmq.producer import send_message

app = FastAPI()

# JWT configuration
SECRET_KEY = "mysecretkey"
ALGORITHM = "HS256"

# OAuth2 receives the access token from the user
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
password_hash = PasswordHash.recommended()
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def get_current_user(token: str = Depends(oauth2_scheme)):
    data = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")
    user = users.find_one({"_id": ObjectId(data["user_id"])})
    return user

class Question(BaseModel):
    """The question and selected document sent by the frontend."""
    question: str
    org_id: str

#mongo

class User(BaseModel):
    name: str
    email: str
    password: str

class Organization(BaseModel):
    name: str

@app.get("/")
def home():
    """Show the web page."""
    return FileResponse("static/index.html")

#ampq FastAPI → RabbitMQ Queue → Worker


@app.post("/upload")
def upload(
    org_id: str,
    file: UploadFile = File(...),
    user=Depends(get_current_user)
):
    # Check organization membership
    check_membership(user["_id"], org_id)

    file_name = os.path.basename(file.filename)

    if not file_name.lower().endswith((".pdf", ".txt")):
        raise HTTPException(status_code=400, detail="Please upload a PDF or TXT file")

    file_path = os.path.join(UPLOAD_FOLDER, file_name)

    # Save uploaded file
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # Save document details in MongoDB
    document_id = documents.insert_one({
        "file_name": file_name,
        "org_id": org_id,
        "status": "pending"
    }).inserted_id

    # Send file details to RabbitMQ
    try:
        send_message(file_path, file_name, org_id)
    except Exception as error:
        raise HTTPException(status_code=500, detail=f"RabbitMQ error: {error}")

    return {
        "message": f"{file_name} uploaded successfully! Processing is queued.",
        "organization_id": org_id
    }


@app.post("/login")
def login(form: OAuth2PasswordRequestForm = Depends()):

    user = users.find_one({"email": form.username})

    if not user or not password_hash.verify(form.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    token = jwt.encode(
        {"user_id": str(user["_id"])},
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    return {"access_token": token, "token_type": "bearer"}

@app.post("/ask")
def ask(body: Question, user=Depends(get_current_user)):

    # Check whether user belongs to this organization
    check_membership(user["_id"], body.org_id)

    # Check if question is empty
    if not body.question.strip():
        raise HTTPException(status_code=400, detail="Please type a question")

    try:
        # Search documents within this organization
        return answer_question(body.question, body.org_id)

    except Exception as error:
        raise HTTPException(status_code=500, detail=str(error))
@app.post("/register")
def register(user: User):

    if users.find_one({"email": user.email}):
        raise HTTPException(status_code=400, detail="Email already exists")

    hashed_password = password_hash.hash(user.password)

    users.insert_one({
        "name": user.name,
        "email": user.email,
        "password": hashed_password
    })

    return {"message": "Registration successful"}

#for creating organization API


@app.post("/organizations")
def create_organization(org: Organization, user=Depends(get_current_user)):

    result = organizations.insert_one({
        "name": org.name,
        "created_by": user["_id"]
    })

    membership = memberships.insert_one({
        "user_id": user["_id"],
        "organization_id": result.inserted_id,
        "role": "admin"
    })

    return {
        "message": "Organization created successfully!",
        "membership_id": str(membership.inserted_id)
    }

# Get all organizations of the logged-in user
@app.get("/my-organizations")
def get_my_organizations(user=Depends(get_current_user)):

    user_memberships = memberships.find({
        "user_id": user["_id"]
    })

    result = []

    for membership in user_memberships:
        org = organizations.find_one({
            "_id": membership["organization_id"]
        })

        if org:
            result.append({
                "organization_id": str(org["_id"]),
                "name": org["name"],
                "role": membership["role"]
            })

    return result
def check_membership(user_id, org_id):

    membership = memberships.find_one({
        "user_id": user_id,
        "organization_id": ObjectId(org_id)
    })

    if not membership:
        raise HTTPException(status_code=403, detail="Access denied")

    return membership
# Check document processing status
@app.get("/documents/{document_id}/status")
def get_document_status(
    document_id: str,
    user=Depends(get_current_user)
):
    # Find document in MongoDB
    document = documents.find_one({
        "_id": ObjectId(document_id)
    })

    if not document:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    # Check organization membership
    check_membership(user["_id"], document["org_id"])

    return {
        "file_name": document["file_name"],
        "status": document["status"]
    }
# Get all documents of an organization
@app.get("/organizations/{org_id}/documents")
def get_documents(
    org_id: str,
    user=Depends(get_current_user)
):
    # Check organization membership
    check_membership(user["_id"], org_id)

    # Find organization documents
    all_documents = documents.find({"org_id": org_id})

    result = []

    for doc in all_documents:
        result.append({
            "document_id": str(doc["_id"]),
            "file_name": doc["file_name"],
            "status": doc["status"]
        })

    return result

# Delete an organization document
@app.delete("/documents/{document_id}")
def delete_uploaded_document(
    document_id: str,
    user=Depends(get_current_user)
):
    # Find document in MongoDB
    document = documents.find_one({
        "_id": ObjectId(document_id)
    })

    if not document:
        raise HTTPException(status_code=404, detail="Document not found")

    # Get organization ID
    org_id = document["org_id"]

    # Check organization membership
    check_membership(user["_id"], org_id)

    # Delete chunks from ChromaDB
    delete_document(document["file_name"], org_id)

    # Delete uploaded file
    file_path = os.path.join(UPLOAD_FOLDER, document["file_name"])

    if os.path.exists(file_path):
        os.remove(file_path)

    # Delete document record from MongoDB
    documents.delete_one({"_id": document["_id"]})

    return {"message": "Document deleted successfully"}