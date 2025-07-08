from typing import List, Tuple, Dict, AsyncGenerator
from transformers import pipeline
import re
import logging
import json
import asyncio

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(message)s',
    datefmt='%H:%M:%S'
)

class TextProcessor:
    def __init__(self, summarizer_model: str = r"C:\Users\user1\Documents\Ma.Bruk\HuggingFaceModels\distilbart-cnn-12-6",
                 translator_model: str = r"C:\Users\user1\Documents\Ma.Bruk\HuggingFaceModels\opus-mt-en-he"):
        
        self.summarizer = pipeline("summarization", model=summarizer_model)
        self.translator = pipeline("translation_en_to_he", model=translator_model)

    def split_into_paragraphs(self, text: str) -> List[str]:
        
        # Clean up the text
        text = text.strip()
        
        # For regular English text, use sentence-based splitting
        return self._split_english_text(text)
    
    def _split_english_text(self, text: str) -> List[str]:

        # Split text into sentences (handling common abbreviations)
        sentences = []
        current_sentence = []
        
        # Split by periods but handle common abbreviations
        parts = text.split('.')
        for part in parts:
            part = part.strip()
            if not part:
                continue
            
            # Add the period back and clean up whitespace
            current_sentence.append(part + '.')
            sentences.append(' '.join(current_sentence))
            current_sentence = []
        
        # Group sentences into paragraphs (2 sentences per paragraph)
        paragraphs = []
        current_paragraph = []
        
        for sentence in sentences:
            current_paragraph.append(sentence)
            if len(current_paragraph) == 4:
                paragraphs.append(' '.join(current_paragraph))
                current_paragraph = []
        
        # Add any remaining sentences as the last paragraph
        if current_paragraph:
            paragraphs.append(' '.join(current_paragraph))
        
        return paragraphs

    def summarize_paragraph(self, text: str, max_length: int = 150, min_length: int = 50) -> str:
        
        # For very short segments, return as is
        if len(text.split()) < min_length:
            return text
            
        # For longer segments, ensure they contain meaningful content
        meaningful_words = len([w for w in text.split() if len(w) > 3])
        if meaningful_words < min_length // 2:
            return text
        
        try:
            summary = self.summarizer(text, 
                                    max_length=max_length, 
                                    min_length=min_length, 
                                    do_sample=False)[0]["summary_text"]
            return summary
        except Exception as e:
            print(f"Warning: Summarization failed for text: {text[:50]}... Error: {str(e)}")
            return text

    def translate_to_hebrew(self, text: str) -> str:
        
        try:
            return self.translator(text)[0]["translation_text"]
        except Exception as e:
            print(f"Warning: Translation failed for text: {text[:50]}... Error: {str(e)}")
            return text

    async def process_text_stream(self, text: str, max_length: int = 130, min_length: int = 30) -> AsyncGenerator[str, None]:
        
        if not text.strip():
            return

        # Process English text
        paragraphs = self.split_into_paragraphs(text)
        total_paragraphs = len(paragraphs)
        
        logging.info(f"Found {total_paragraphs} segments to process")
        
        for i, paragraph in enumerate(paragraphs, 1):
            logging.info(f"\nProcessing segment {i}/{total_paragraphs}")
            logging.info(f"Original text ({len(paragraph.split())} words):\n{paragraph[:100]}...")
            
            # Process each paragraph
            summary_en = self.summarize_paragraph(paragraph, max_length, min_length)
            logging.info(f"English summary ({len(summary_en.split())} words):\n{summary_en}")
            
            logging.info("Translating to Hebrew...")
            summary_he = self.translate_to_hebrew(summary_en)
            logging.info(f"Hebrew translation:\n{summary_he}")
            logging.info("-" * 80)
            
            # Stream the result immediately
            result = {
                "index": i,
                "total": total_paragraphs,
                "original": paragraph,
                "summary_en": summary_en,
                "summary_he": summary_he,
            }
            yield json.dumps(result)
            
            # Add a small delay to prevent overwhelming the client
            await asyncio.sleep(0.1)