import tkinter as tk
import customtkinter as ctk
from database.db import create_connection, init_db
from backend.rag_service import RAGService
from backend.llm_service import LLMService
from ui.auth_ui import AuthUI
from ui.chat_ui import ChatUI
import os

ctk.set_appearance_mode("System")
ctk.set_default_color_theme("blue")

class App:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("AI Chat Application")
        self.root.geometry("400x500") # Start small for login

        # Initialize Services
        print("Initializing Database...")
        init_db()
        self.db = create_connection()
        
        print("Initializing RAG Service...")
        self.rag_service = RAGService()
        # Auto-ingest if data folder exists
        if os.path.exists("data"):
            print("Ingesting documents from 'data' folder...")
            self.rag_service.ingest_documents("data")
            
        print("Initializing LLM Service...")
        self.llm_service = LLMService()

        # Start with Auth UI
        self.show_auth()

    def show_auth(self):
        self.auth = AuthUI(self.root, self.db, self.on_login_success)

    def on_login_success(self, user_id, username):
        # Switch to Chat UI
        self.root.geometry("1000x600")
        self.chat_ui = ChatUI(self.root, self.db, user_id, username, self.rag_service, self.llm_service)

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    app = App()
    app.run()
