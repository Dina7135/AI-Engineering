# FoldMaster 3000 Q&A Assistant

This is a simple Q&A chat application that uses OpenAI's GPT-3.5-turbo model to answer questions about the FoldMaster 3000 based on the provided documentation.

## Setup

1. Make sure you have Python 3.7 or higher installed.
2. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Create a `.env` file in the project directory and add your OpenAI API key:
   ```
   OPENAI_API_KEY=your-api-key-here
   ```
   Replace `your-api-key-here` with your actual OpenAI API key.

## Usage

1. Run the application:
   ```
   python qa_chat.py
   ```
2. Type your question about the FoldMaster 3000 and press Enter.
3. The assistant will provide an answer based on the documentation.
4. Type 'exit' or 'quit' to end the session.

## Features

- Answers questions based on the FoldMaster 3000 documentation
- Colorful console interface for better readability
- Error handling for missing files or API keys
- Simple and easy to use

## Note

This application requires an internet connection to access the OpenAI API. Your questions and the document content will be sent to OpenAI's servers for processing.
