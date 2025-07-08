# Text Processing API

A FastAPI application that processes text by:
1. Splitting it into paragraphs
2. Summarizing each paragraph (for English text)
3. Translating summaries to Hebrew

## Features

- Automatic language detection (Hebrew/English)
- Paragraph-level text processing
- Configurable summary lengths
- RESTful API with OpenAPI documentation
- Error handling and input validation

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Run the API:
```bash
python api.py
```

The API will be available at http://localhost:8000

## API Documentation

Once running, visit:
- OpenAPI documentation: http://localhost:8000/docs
- Alternative documentation: http://localhost:8000/redoc

## API Endpoints

### POST /process

Process text with summarization and translation.

Request:
- Upload a .txt file using multipart/form-data
- Optionally provide processing parameters:
```json
{
    "max_length": 130,
    "min_length": 30
}
```

Example response:
```json
{
    "paragraphs": {
        "1": {
            "original": "Original paragraph text",
            "summary_en": "English summary",
            "summary_he": "Hebrew translation"
        }
    },
    "total_paragraphs": 1
}
```

### GET /health

Health check endpoint to verify API status.

## Error Handling

The API includes comprehensive error handling for:
- Invalid file format (only .txt files are supported)
- File reading errors
- Processing errors
- Model loading issues
- Invalid summary length parameters
