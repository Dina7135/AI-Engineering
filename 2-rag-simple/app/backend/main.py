from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional
import os
from pathlib import Path
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(title="FoldMaster 3000 Chat API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize OpenAI client
api_key = os.getenv('OPENAI_API_KEY')
if not api_key:
    raise ValueError("OPENAI_API_KEY not found in environment variables")
client = OpenAI(api_key=api_key)

# Load the documentation content
DOCS_PATH = os.path.join(os.path.dirname(__file__), '..', '..', 'fold_master_tutorial.md')

def load_documentation():
    try:
        with open(DOCS_PATH, 'r', encoding='utf-8') as file:
            return file.read()
    except Exception as e:
        print(f"Error loading documentation: {e}")
        return ""

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: list[ChatMessage]

@app.post("/api/chat")
async def chat(chat_request: ChatRequest):
    try:
        # Get the documentation content
        context = load_documentation()
        if not context:
            raise HTTPException(status_code=500, detail="Failed to load documentation")
        
        # Get the last user message
        user_message = next((msg for msg in reversed(chat_request.messages) if msg.role == "user"), None)
        if not user_message:
            raise HTTPException(status_code=400, detail="No user message found in chat")
        
        # Prepare system prompt with context
        system_prompt = f"""אתה עוזר מומחה למוצר FoldMaster 3000. ענה על שאלות המשתמש בהתבסס על התיעוד הבא. 
        השתמש בעברית תקנית. אם התשובה לא נמצאת בתיעוד, אמור שאין לך מספיק מידע.
        
        תיעוד:
        {context}"""
        
        # Prepare messages for the API
        messages = [
            {"role": "system", "content": system_prompt},
            *[{"role": msg.role, "content": msg.content} for msg in chat_request.messages]
        ]
        
        # Call OpenAI API
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            max_tokens=500,
            temperature=0.3
        )
        
        return {"role": "assistant", "content": response.choices[0].message.content}
        
    except Exception as e:
        print(f"Error in chat endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Serve React app
app.mount("/static", StaticFiles(directory="dist"), name="static")

@app.get("/{full_path:path}")
async def serve_react_app(full_path: str = ""):
    path = Path("dist/index.html")
    if not path.exists():
        return {"error": "Frontend not built"}
    return FileResponse(path)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
