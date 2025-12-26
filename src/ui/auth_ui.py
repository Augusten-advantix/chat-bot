import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
import hashlib

class AuthUI:
    def __init__(self, root, db_connection, on_login_success):
        self.root = root
        self.db = db_connection
        self.on_login_success = on_login_success
        
        # Configure theme colors
        self.primary_color = "#4A90E2"
        self.secondary_color = "#357ABD"
        self.success_color = "#5CB85C"
        self.bg_color = "#1E1E2E"
        self.card_color = "#2A2A3E"
        
        self.frame = ctk.CTkFrame(root, fg_color=self.bg_color)
        self.frame.pack(fill="both", expand=True)

        self._setup_ui()

    def _setup_ui(self):
        # Main container with centered content
        main_container = ctk.CTkFrame(self.frame, fg_color="transparent")
        main_container.place(relx=0.5, rely=0.5, anchor="center")
        
        # App Icon/Logo (using emoji as placeholder)
        logo_label = ctk.CTkLabel(
            main_container, 
            text="🤖", 
            font=("Arial", 72)
        )
        logo_label.pack(pady=(0, 10))
        
        # Title
        title_label = ctk.CTkLabel(
            main_container, 
            text="AI Chat Assistant", 
            font=("Arial", 32, "bold"),
            text_color="#FFFFFF"
        )
        title_label.pack(pady=(0, 5))
        
        # Subtitle
        subtitle_label = ctk.CTkLabel(
            main_container, 
            text="Smart conversations powered by RAG & Mistral AI", 
            font=("Arial", 12),
            text_color="#A0A0B0"
        )
        subtitle_label.pack(pady=(0, 30))
        
        # Login card
        login_card = ctk.CTkFrame(
            main_container, 
            fg_color=self.card_color,
            corner_radius=15,
            border_width=1,
            border_color="#3A3A4E"
        )
        login_card.pack(padx=40, pady=20)
        
        # Card content
        card_content = ctk.CTkFrame(login_card, fg_color="transparent")
        card_content.pack(padx=40, pady=30)
        
        # Username
        username_label = ctk.CTkLabel(
            card_content,
            text="Username",
            font=("Arial", 12, "bold"),
            text_color="#FFFFFF",
            anchor="w"
        )
        username_label.pack(fill="x", pady=(0, 5))
        
        self.username_entry = ctk.CTkEntry(
            card_content,
            placeholder_text="Enter your username",
            width=300,
            height=40,
            corner_radius=8,
            border_width=2,
            border_color=self.primary_color,
            fg_color="#2E2E42",
            text_color="#FFFFFF"
        )
        self.username_entry.pack(pady=(0, 15))
        self.username_entry.bind("<Return>", lambda e: self.password_entry.focus())
        
        # Password
        password_label = ctk.CTkLabel(
            card_content,
            text="Password",
            font=("Arial", 12, "bold"),
            text_color="#FFFFFF",
            anchor="w"
        )
        password_label.pack(fill="x", pady=(0, 5))
        
        self.password_entry = ctk.CTkEntry(
            card_content,
            placeholder_text="Enter your password",
            show="●",
            width=300,
            height=40,
            corner_radius=8,
            border_width=2,
            border_color=self.primary_color,
            fg_color="#2E2E42",
            text_color="#FFFFFF"
        )
        self.password_entry.pack(pady=(0, 20))
        self.password_entry.bind("<Return>", lambda e: self._login())
        
        # Login button
        self.login_btn = ctk.CTkButton(
            card_content,
            text="Login",
            command=self._login,
            width=300,
            height=45,
            corner_radius=8,
            fg_color=self.primary_color,
            hover_color=self.secondary_color,
            font=("Arial", 14, "bold"),
            text_color="#FFFFFF"
        )
        self.login_btn.pack(pady=(0, 15))
        
        # Divider
        divider_frame = ctk.CTkFrame(card_content, height=1, fg_color="#3A3A4E")
        divider_frame.pack(fill="x", pady=10)
        
        # Register button
        self.register_btn = ctk.CTkButton(
            card_content,
            text="Create Account",
            command=self._register,
            width=300,
            height=45,
            corner_radius=8,
            fg_color="transparent",
            hover_color="#3A3A4E",
            border_width=2,
            border_color=self.primary_color,
            font=("Arial", 14, "bold"),
            text_color=self.primary_color
        )
        self.register_btn.pack()
        
        # Focus on username by default
        self.username_entry.focus()

    def _hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def _login(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password")
            return

        cursor = self.db.cursor()
        cursor.execute("SELECT user_id, password_hash FROM users WHERE username = %s", (username,))
        result = cursor.fetchone()

        if result:
            user_id, stored_hash = result
            if stored_hash == self._hash_password(password):
                print(f"User {username} logged in successfully.")
                self.frame.destroy()
                self.on_login_success(user_id, username)
            else:
                messagebox.showerror("Error", "Invalid password")
        else:
            messagebox.showerror("Error", "User not found")

    def _register(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        if not username or not password:
            messagebox.showerror("Error", "Please enter username and password to register")
            return

        if len(password) < 6:
            messagebox.showerror("Error", "Password must be at least 6 characters long")
            return

        cursor = self.db.cursor()
        try:
            cursor.execute("INSERT INTO users (username, password_hash) VALUES (%s, %s)", 
                           (username, self._hash_password(password)))
            self.db.commit()
            messagebox.showinfo("Success", "Account created successfully! You can now login.")
            self.password_entry.delete(0, "end")
        except Exception as e:
            if "Duplicate entry" in str(e):
                messagebox.showerror("Error", "Username already exists. Please choose another.")
            else:
                messagebox.showerror("Error", f"Failed to register: {str(e)}")
