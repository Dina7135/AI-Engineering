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
from data.query import fetch_all_data

# Load environment variables
load_dotenv()

app = FastAPI(title="Multi-Mode Chat API")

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

# Load documentation contents
FOLD_MASTER_DOCS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fold_master_tutorial.md')
HOME_ROBOT_DOCS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'home_robot_tutorial.md')

def load_documentation(path):
    try:
        with open(path, 'r', encoding='utf-8') as file:
            content = file.read()
            print(f"Documentation loaded successfully from {path}. Length: {len(content)} characters")
            return content
    except Exception as e:
        print(f"CRITICAL ERROR loading documentation from {path}: {e}")
        return ""

FOLD_MASTER_CONTEXT = load_documentation(FOLD_MASTER_DOCS_PATH)
HOME_ROBOT_CONTEXT = load_documentation(HOME_ROBOT_DOCS_PATH)

if not FOLD_MASTER_CONTEXT:
    print("WARNING: No FoldMaster documentation context loaded!")
if not HOME_ROBOT_CONTEXT:
    print("WARNING: No Home Robot documentation context loaded!")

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
    return {"message": "Multi-Mode Chat API"}

@app.post("/api/chat")
async def chat(body: dict):
    try:
        # Extract question and conversation history from the body
        question = body.get('question')
        conversation_history = body.get('conversation_history', [])
        product = body.get('product', 'FoldMaster 3000')
        
        if not question:
            raise HTTPException(status_code=400, detail="No question found in request")
        
        # Determine context and system prompt based on product
        if product == 'FoldMaster 3000':
            context = FOLD_MASTER_CONTEXT
            system_prompt = f"""אתה עוזר מומחה למוצר FoldMaster 3000. ענה על שאלות המשתמש בהתבסס על התיעוד הבא. 
            השתמש בעברית תקנית. אם התשובה לא נמצאת בתיעוד, אמור שאין לך מספיק מידע.
            
            תיעוד:
            {context}"""
        elif product == 'Home Robot System':
            # שליפת נתונים מהמסד במקום קובץ MD
            data = fetch_all_data()
            
            system_prompt = f"""אתה מערכת ניהול חכמה של רובוטים ביתיים. ענה על שאלות המשתמש בהתבסס על הנתונים הבאים ממסד הנתונים.
            השתמש בעברית תקנית. אם התשובה לא נמצאת בנתונים, אמור שאין לך מספיק מידע.
            
            נתונים:
            {data}"""
        else:
            raise HTTPException(status_code=400, detail="Invalid product")
        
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
            model="gpt-4.1-nano",
            messages=messages,
            max_tokens=1000,
            temperature=0.5,
            timeout=30.0
        )
        
        return {
            "answer": response.choices[0].message.content,
            "success": True
        }
        
    except Exception as e:
        print(f"Error in chat endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
