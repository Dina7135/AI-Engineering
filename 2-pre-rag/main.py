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
DOCS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fold_master_tutorial.md')

def load_documentation():
    try:
        with open(DOCS_PATH, 'r', encoding='utf-8') as file:
            content = file.read()
            print(f"Documentation loaded successfully. Length: {len(content)} characters")
            return content
    except Exception as e:
        print(f"CRITICAL ERROR loading documentation: {e}")
        print(f"Attempted path: {DOCS_PATH}")
        print(f"Current directory: {os.getcwd()}")
        print(f"__file__: {__file__}")
        return ""

CONTEXT = load_documentation()
if not CONTEXT:
    print("WARNING: No documentation context loaded!")

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: Optional[list[ChatMessage]] = None
    question: str
    product: Optional[str] = "FoldMaster 3000"
    language: Optional[str] = "hebrew"
    timestamp: Optional[str] = None

@app.get("/")
def hello_world():
    return {"message": "Hello, World!"}

@app.post("/api/chat")
async def chat(body: dict):
    try:
        # Get the documentation content
        print(f"context from md file: {CONTEXT[:100]}...")  # Print first 100 characters for debugging
        if not CONTEXT:
            raise HTTPException(status_code=500, detail="Failed to load documentation")
        
        # Extract question and conversation history from the body
        question = body.get('question')
        conversation_history = body.get('conversation_history', [])
        
        if not question:
            raise HTTPException(status_code=400, detail="No question found in request")
        
        # Prepare system prompt with context
        system_prompt = f"""אתה עוזר מומחה למוצר FoldMaster 3000. ענה על שאלות המשתמש בהתבסס על התיעוד הבא. 
        השתמש בעברית תקנית. אם התשובה לא נמצאת בתיעוד, אמור שאין לך מספיק מידע.
        
        תיעוד:
        {CONTEXT}"""
        
        # Prepare messages for the API
        messages = [
            {"role": "system", "content": system_prompt}
        ]
        
        # Add conversation history
        messages.extend([
            {"role": msg['role'], "content": msg['content']} 
            for msg in conversation_history
        ])
        
        # Add current user question
        messages.append({"role": "user", "content": question})
        
        # Call OpenAI API
        response = client.chat.completions.create(
            model="gpt-4o",
            messages=messages,
            max_tokens=1000,
            temperature=0.5,
            timeout=30.0
        )
        
        return {
            "response": response.choices[0].message.content,
            "success": True
        }
        
    except Exception as e:
        print(f"Error in chat endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
