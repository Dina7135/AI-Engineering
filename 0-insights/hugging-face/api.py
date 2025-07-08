from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from pydantic import BaseModel, Field
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from typing import Dict, Optional, List, AsyncGenerator
import json
from text_processor import TextProcessor
import uvicorn

app = FastAPI(
    title="Text Processing API",
    description="API for text summarization and translation to Hebrew from uploaded files",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins for demo
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the text processor
processor = TextProcessor()

class ProcessingParams(BaseModel):
    max_length: Optional[int] = Field(40, ge=30, le=60, description="Maximum length of each summary")
    min_length: Optional[int] = Field(10, ge=10, le=20, description="Minimum length of each summary")

class ParagraphSummary(BaseModel):
    original: str
    summary_en: Optional[str] = None
    summary_he: str

class TextResponse(BaseModel):
    paragraphs: Dict[str, ParagraphSummary]
    total_paragraphs: int


@app.get("/health")
async def health_check():
    return {"status": "healthy", "models_loaded": True}


@app.post("/process-stream")
async def process_text_stream(
    file: UploadFile = File(...),
    max_length: Optional[int] = Form(40, description="Maximum length of each summary"),
    min_length: Optional[int] = Form(10, description="Minimum length of each summary")
):
    
    if not file.filename.endswith('.txt'):
        raise HTTPException(
            status_code=400,
            detail="Only .txt files are supported"
        )
    
    try:
        # Read file content
        content = await file.read()
        text = content.decode('utf-8')
        
        # Create async generator for streaming results
        async def generate() -> AsyncGenerator[str, None]:
            async for result in processor.process_text_stream(
                text=text,
                max_length=max_length,
                min_length=min_length
            ):
                yield result + '\n'
        
        # Return streaming response
        return StreamingResponse(
            generate(),
            media_type='application/x-ndjson',
            headers={
                'X-Content-Type-Options': 'nosniff',
                'Cache-Control': 'no-cache'
            }
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error processing text: {str(e)}"
        )

if __name__ == "__main__":
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
