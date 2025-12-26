# AI Chat Application

A professional, Python-based AI Chat application featuring a modern ChatGPT-style UI, RAG (Retrieval-Augmented Generation) capabilities, and persistent chat history.

## Features

- 🤖 **AI-Powered Chat**: Uses Mistral AI for intelligent responses.
- 🧠 **RAG Memory**: Upload documents (PDF/TXT) for the AI to reference context.
- 💬 **Modern UI**:
  - ChatGPT-style message bubbles
  - Animated typing indicators
  - Markdown rendering (Code blocks, bold, italic)
  - Dark mode with professional styling
  - Smooth scrolling and auto-scroll
- 💾 **Persistence**:
  - MySQL database stores users, chats, and messages.
  - Chat history sidebar with auto-generated titles.
- 🔒 **Secure Auth**: User registration and login system.

## Setup

1. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Configure Environment**:
   - Rename `.env.example` to `.env`
   - Add your Mistral API Key and Database credentials.

3. **Run the App**:
   ```bash
   python src/main.py
   ```

## Requirements
- Python 3.10+
- MySQL Server
