# Ask My Documents (RAG project)

## How to run
1. Install Python 3.10+ and open a terminal in this folder.
2. (Recommended) Make a virtual environment:
   - Windows: `python -m venv venv` then `venv\Scripts\activate`
   - Mac/Linux: `python3 -m venv venv` then `source venv/bin/activate`
3. Install packages: `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and paste your Groq API key inside it.
5. Start the server: `uvicorn main:app --reload`
6. Open http://127.0.0.1:8000 in your browser.

Note: the first upload downloads a small embedding model (~90 MB). This happens only once.

## Run with Docker Compose
1. Set `GROQ_API_KEY` in your shell or in a `.env` file in the project directory.
2. Start the API, MongoDB, RabbitMQ, and document worker:
   ```sh
   docker compose up --build
   ```
3. Open http://localhost:8000.

Compose stores MongoDB data, uploaded files, and the vector database in named volumes.
The default RabbitMQ credentials are for local development; change them before exposing
the services outside your machine. Set `CLOUDAMQP_URL` to use an external RabbitMQ
instance instead of the local Compose service.
