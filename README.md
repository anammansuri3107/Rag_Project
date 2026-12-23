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
