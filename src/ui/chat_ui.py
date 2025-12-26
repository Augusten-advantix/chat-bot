import tkinter as tk
import customtkinter as ctk
import uuid
import datetime
import threading
import re

class ChatUI:
    def __init__(self, root, db_connection, user_id, username, rag_service, llm_service):
        self.root = root
        self.db = db_connection
        self.user_id = user_id
        self.username = username
        self.rag_service = rag_service
        self.llm_service = llm_service
        self.current_chat_id = None
        self.typing_animation_running = False

        # Theme colors - ChatGPT inspired
        self.bg_color = "#0F1419"
        self.sidebar_color = "#1A1F2E"
        self.user_bubble_color = "#2B5278"
        self.ai_bubble_color = "#2A2F3A"
        self.primary_color = "#3B82F6"
        self.hover_color = "#4B92FF"
        
        self.root.title(f"AI Chat - {username}")
        self.root.geometry("1400x800")
        self.root.configure(fg_color=self.bg_color)

        self._setup_ui()
        self._load_chat_history_list()

    def _setup_ui(self):
        # Main Layout
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)

        # --- Sidebar ---
        self.sidebar = ctk.CTkFrame(
            self.root, 
            width=300, 
            corner_radius=0,
            fg_color=self.sidebar_color
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(3, weight=1)
        self.sidebar.grid_propagate(False)

        # Sidebar header with avatar
        header_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew", padx=20, pady=20)
        
        # User avatar (circle)
        avatar_frame = ctk.CTkFrame(header_frame, width=50, height=50, corner_radius=25, fg_color=self.primary_color)
        avatar_frame.pack(side="left", padx=(0, 12))
        avatar_frame.pack_propagate(False)
        
        avatar_label = ctk.CTkLabel(
            avatar_frame,
            text=self.username[0].upper(),
            font=("Arial", 20, "bold"),
            text_color="#FFFFFF"
        )
        avatar_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # User info
        user_info = ctk.CTkFrame(header_frame, fg_color="transparent")
        user_info.pack(side="left", fill="both", expand=True)
        
        username_label = ctk.CTkLabel(
            user_info,
            text=self.username,
            font=("Arial", 16, "bold"),
            text_color="#FFFFFF",
            anchor="w"
        )
        username_label.pack(anchor="w")
        
        status_label = ctk.CTkLabel(
            user_info,
            text="● Online",
            font=("Arial", 11),
            text_color="#10B981",
            anchor="w"
        )
        status_label.pack(anchor="w")

        # New Chat Button
        self.new_chat_btn = ctk.CTkButton(
            self.sidebar,
            text="✨ New Conversation",
            command=self._start_new_chat,
            height=48,
            corner_radius=12,
            fg_color=self.primary_color,
            hover_color=self.hover_color,
            font=("Arial", 14, "bold"),
            border_width=0
        )
        self.new_chat_btn.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="ew")

        # Divider
        divider = ctk.CTkFrame(self.sidebar, height=1, fg_color="#2A2F3A")
        divider.grid(row=2, column=0, sticky="ew", padx=20, pady=(0, 15))

        # Chat List
        self.chat_list_frame = ctk.CTkScrollableFrame(
            self.sidebar,
            fg_color="transparent",
            scrollbar_button_color="#3A3F4A",
            scrollbar_button_hover_color="#4A4F5A"
        )
        self.chat_list_frame.grid(row=3, column=0, padx=15, pady=(0, 15), sticky="nsew")

        # --- Chat Area ---
        self.chat_area = ctk.CTkFrame(self.root, fg_color=self.bg_color, corner_radius=0)
        self.chat_area.grid(row=0, column=1, sticky="nsew")
        self.chat_area.grid_rowconfigure(1, weight=1)
        self.chat_area.grid_columnconfigure(0, weight=1)

        # Chat Header
        chat_header = ctk.CTkFrame(
            self.chat_area,
            height=70,
            fg_color=self.sidebar_color,
            corner_radius=0
        )
        chat_header.grid(row=0, column=0, sticky="ew")
        chat_header.grid_propagate(False)
        
        # AI Avatar in header
        ai_avatar = ctk.CTkFrame(chat_header, width=40, height=40, corner_radius=20, fg_color="#10B981")
        ai_avatar.place(x=25, y=15)
        ai_avatar.pack_propagate(False)
        
        ai_icon = ctk.CTkLabel(ai_avatar, text="🤖", font=("Arial", 18))
        ai_icon.place(relx=0.5, rely=0.5, anchor="center")
        
        header_title = ctk.CTkLabel(
            chat_header,
            text="AI Assistant",
            font=("Arial", 18, "bold"),
            text_color="#FFFFFF"
        )
        header_title.place(x=75, y=15)
        
        header_subtitle = ctk.CTkLabel(
            chat_header,
            text="Rag integrated",
            font=("Arial", 11),
            text_color="#6B7280"
        )
        header_subtitle.place(x=75, y=38)

        # Messages Container (Canvas for custom message bubbles)
        messages_container = ctk.CTkFrame(self.chat_area, fg_color=self.bg_color)
        messages_container.grid(row=1, column=0, sticky="nsew", padx=0, pady=0)
        messages_container.grid_rowconfigure(0, weight=1)
        messages_container.grid_columnconfigure(0, weight=1)
        
        # Scrollable frame for messages
        self.messages_frame = ctk.CTkScrollableFrame(
            messages_container,
            fg_color=self.bg_color,
            scrollbar_button_color="#3A3F4A",
            scrollbar_button_hover_color="#4A4F5A"
        )
        self.messages_frame.grid(row=0, column=0, sticky="nsew", padx=30, pady=20)
        self.messages_frame.grid_columnconfigure(0, weight=1)

        # Input Area
        input_container = ctk.CTkFrame(self.chat_area, fg_color=self.bg_color)
        input_container.grid(row=2, column=0, sticky="ew", padx=30, pady=(0, 25))
        input_container.grid_columnconfigure(0, weight=1)
        
        self.input_frame = ctk.CTkFrame(
            input_container,
            fg_color=self.sidebar_color,
            corner_radius=16,
            border_width=2,
            border_color="#2A2F3A"
        )
        self.input_frame.grid(row=0, column=0, sticky="ew")
        self.input_frame.grid_columnconfigure(0, weight=1)

        # Entry box
        self.entry_box = ctk.CTkEntry(
            self.input_frame,
            placeholder_text="Message AI Assistant...",
            height=55,
            border_width=0,
            fg_color="transparent",
            text_color="#FFFFFF",
            font=("Arial", 14),
            placeholder_text_color="#6B7280"
        )
        self.entry_box.grid(row=0, column=0, sticky="ew", padx=20, pady=15)
        self.entry_box.bind("<Return>", lambda e: self._send_message())

        # Send button
        self.send_btn = ctk.CTkButton(
            self.input_frame,
            text="↑",
            width=45,
            height=45,
            corner_radius=23,
            fg_color=self.primary_color,
            hover_color=self.hover_color,
            command=self._send_message,
            font=("Arial", 20, "bold")
        )
        self.send_btn.grid(row=0, column=1, padx=(0, 15), pady=10)

    def _create_message_bubble(self, sender, message, is_user=True):
        """Create a ChatGPT-style message bubble"""
        # Container for the message
        msg_container = ctk.CTkFrame(self.messages_frame, fg_color="transparent")
        msg_container.grid(sticky="ew", pady=8)
        msg_container.grid_columnconfigure(1, weight=1)
        
        # Avatar
        avatar_size = 32
        avatar = ctk.CTkFrame(
            msg_container,
            width=avatar_size,
            height=avatar_size,
            corner_radius=avatar_size//2,
            fg_color=self.user_bubble_color if is_user else "#10B981"
        )
        
        if is_user:
            avatar.grid(row=0, column=0, padx=(0, 12), sticky="n", pady=5)
            avatar_text = self.username[0].upper()
        else:
            avatar.grid(row=0, column=0, padx=(0, 12), sticky="n", pady=5)
            avatar_text = "🤖"
        
        avatar.grid_propagate(False)
        avatar_label = ctk.CTkLabel(
            avatar,
            text=avatar_text,
            font=("Arial", 14, "bold"),
            text_color="#FFFFFF"
        )
        avatar_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # Message bubble
        bubble_color = self.user_bubble_color if is_user else self.ai_bubble_color
        
        bubble_frame = ctk.CTkFrame(msg_container, fg_color="transparent")
        bubble_frame.grid(row=0, column=1, sticky="ew")
        bubble_frame.grid_columnconfigure(0, weight=1)
        
        # Sender name and timestamp
        header_frame = ctk.CTkFrame(bubble_frame, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="w", pady=(0, 4))
        
        sender_label = ctk.CTkLabel(
            header_frame,
            text=sender,
            font=("Arial", 12, "bold"),
            text_color="#FFFFFF" if is_user else "#10B981"
        )
        sender_label.pack(side="left", padx=(0, 8))
        
        time_label = ctk.CTkLabel(
            header_frame,
            text=datetime.datetime.now().strftime("%I:%M %p"),
            font=("Arial", 10),
            text_color="#6B7280"
        )
        time_label.pack(side="left")
        
        # Message content (Using standard tk.Text for font support)
        message_bubble = tk.Text(
            bubble_frame,
            bg=bubble_color,
            fg="#FFFFFF",
            font=("Arial", 12),
            wrap="word",
            bd=0,
            highlightthickness=0,
            padx=15,
            pady=10,
            relief="flat"
        )
        message_bubble.grid(row=1, column=0, sticky="ew")
        
        # Configure formatting tags
        message_bubble.tag_config("bold", font=("Arial", 13, "bold"))
        message_bubble.tag_config("italic", font=("Arial", 13, "italic"))
        message_bubble.tag_config("code", font=("Consolas", 12), background="#3A3F4A", foreground="#E6E6E6")
        message_bubble.tag_config("code_block", font=("Consolas", 12), background="#1E1E1E", foreground="#DCDCDC", lmargin1=20, lmargin2=20, rmargin=20)
        message_bubble.tag_config("h1", font=("Arial", 16, "bold"), spacing3=10)
        message_bubble.tag_config("h2", font=("Arial", 14, "bold"), spacing3=10)

        # Parse and insert content with markdown
        self._insert_markdown(message_bubble, message)
        
        message_bubble.configure(state="disabled")
        
        # Auto-resize textbox (height is in lines for tk.Text)
        lines = message.count('\n') + 1 + (len(message) // 80)
        # Add extra lines for code blocks (simplistic estimation)
        lines += message.count('```')
        height = min(max(lines, 1), 20) # Top out at 20 lines
        message_bubble.configure(height=height)
        
        
        # Scroll to bottom with a slight delay to allow rendering
        self.root.after(10, self._scroll_to_bottom)
        
        return msg_container

    def _scroll_to_bottom(self):
        """Force scroll to the bottom of the chat"""
        self.messages_frame._parent_canvas.yview_moveto(1.0)

    def _show_typing_indicator(self):
        """Show animated typing indicator"""
        self.typing_frame = ctk.CTkFrame(self.messages_frame, fg_color="transparent")
        self.typing_frame.grid(sticky="ew", pady=8)
        self.typing_frame.grid_columnconfigure(1, weight=1)
        
        # AI Avatar
        avatar = ctk.CTkFrame(
            self.typing_frame,
            width=32,
            height=32,
            corner_radius=16,
            fg_color="#10B981"
        )
        avatar.grid(row=0, column=0, padx=(0, 12), sticky="n", pady=5)
        avatar.grid_propagate(False)
        
        avatar_label = ctk.CTkLabel(avatar, text="🤖", font=("Arial", 14))
        avatar_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # Typing bubble
        typing_bubble = ctk.CTkFrame(
            self.typing_frame,
            fg_color=self.ai_bubble_color,
            corner_radius=12,
            height=50
        )
        typing_bubble.grid(row=0, column=1, sticky="w")
        
        self.typing_label = ctk.CTkLabel(
            typing_bubble,
            text="●  ●  ●",
            font=("Arial", 16),
            text_color="#6B7280"
        )
        self.typing_label.pack(padx=20, pady=12)
        
        self.typing_animation_running = True
        self._animate_typing()
        
        # Scroll to bottom
        self.root.after(10, self._scroll_to_bottom)

    def _animate_typing(self, state=0):
        """Animate typing dots"""
        if not self.typing_animation_running:
            return
        
        patterns = ["●  ○  ○", "○  ●  ○", "○  ○  ●", "○  ●  ○"]
        if hasattr(self, 'typing_label') and self.typing_label.winfo_exists():
            self.typing_label.configure(text=patterns[state % len(patterns)])
            self.root.after(400, lambda: self._animate_typing((state + 1) % len(patterns)))

    def _hide_typing_indicator(self):
        """Hide typing indicator"""
        self.typing_animation_running = False
        if hasattr(self, 'typing_frame') and self.typing_frame.winfo_exists():
            self.typing_frame.destroy()

    def _start_new_chat(self):
        new_id = str(uuid.uuid4())
        cursor = self.db.cursor()
        cursor.execute("INSERT INTO chats (chat_id, user_id, title) VALUES (%s, %s, %s)",
                       (new_id, self.user_id, "New Chat"))
        self.db.commit()
        
        self.current_chat_id = new_id
        self.chat_message_count = 0  # Track message count for auto-titling
        self._load_chat_history_list()
        
        # Clear messages
        for widget in self.messages_frame.winfo_children():
            widget.destroy()
            
        self.messages_frame._parent_canvas.yview_moveto(0.0)
        
        self.entry_box.focus()

    def _load_chat_history_list(self):
        for widget in self.chat_list_frame.winfo_children():
            widget.destroy()

        cursor = self.db.cursor()
        cursor.execute("SELECT chat_id, title FROM chats WHERE user_id = %s ORDER BY start_time DESC LIMIT 20", (self.user_id,))
        chats = cursor.fetchall()

        for chat_id, title in chats:
            is_active = chat_id == self.current_chat_id
            
            btn = ctk.CTkButton(
                self.chat_list_frame,
                text=title[:35] + "..." if len(title) > 35 else title,
                fg_color="#2A2F3A" if is_active else "transparent",
                hover_color="#3A3F4A",
                corner_radius=8,
                anchor="w",
                font=("Arial", 12),
                text_color="#FFFFFF" if is_active else "#9CA3AF",
                command=lambda cid=chat_id: self._load_chat(cid),
                height=40
            )
            btn.pack(fill="x", pady=2, padx=5)

    def _load_chat(self, chat_id):
        self.current_chat_id = chat_id
        
        # Clear messages
        for widget in self.messages_frame.winfo_children():
            widget.destroy()
        
        # Force frame update to reset scroll region
        self.messages_frame.update_idletasks()
        self.messages_frame._parent_canvas.yview_moveto(0.0)
        
        cursor = self.db.cursor()
        cursor.execute("SELECT sender, content FROM messages WHERE chat_id = %s ORDER BY timestamp ASC", (chat_id,))
        messages = cursor.fetchall()
        
        # Set message count to prevent re-titling existing chats
        self.chat_message_count = len([m for m in messages if m[0] == 'user'])
        
        for sender, content in messages:
            if sender == "user":
                self._create_message_bubble("You", content, is_user=True)
            else:
                self._create_message_bubble("AI Assistant", content, is_user=False)
        
        self._load_chat_history_list()
        
        # Scroll to bottom after loading chat, but ensuring layout is ready
        self.root.after(100, self._scroll_to_bottom)

    def _send_message(self):
        if not self.current_chat_id:
            self._start_new_chat()

        text = self.entry_box.get().strip()
        if not text:
            return
        
        self.entry_box.delete(0, "end")
        
        # Show user message
        self._create_message_bubble("You", text, is_user=True)
        self._save_message(self.current_chat_id, "user", text)

        # Show typing indicator
        self._show_typing_indicator()
        
        # Disable send button
        self.send_btn.configure(state="disabled")
        
        # Process in background
        threading.Thread(target=self._process_ai_response, args=(text,), daemon=True).start()

    def _process_ai_response(self, user_text):
        try:
            context = self.rag_service.retrieve_context(user_text)
            
            cursor = self.db.cursor(dictionary=True)
            cursor.execute("SELECT sender as role, content FROM messages WHERE chat_id = %s ORDER BY timestamp DESC LIMIT 10", (self.current_chat_id,))
            history = cursor.fetchall()
            
            response = self.llm_service.generate_response(user_text, context, history)
            
            self.root.after(0, lambda: self._handle_ai_success(response))
            
        except Exception as e:
            self.root.after(0, lambda: self._handle_ai_error(str(e)))

    def _handle_ai_success(self, response):
        self._hide_typing_indicator()
        self._create_message_bubble("AI Assistant", response, is_user=False)
        self._save_message(self.current_chat_id, "ai", response)
        self.send_btn.configure(state="normal")
        self.entry_box.focus()
        
        # Auto-generate title after first exchange
        if not hasattr(self, 'chat_message_count'):
            self.chat_message_count = 0
        
        self.chat_message_count += 1
        
        if self.chat_message_count == 1:  # After first AI response
            threading.Thread(target=self._generate_chat_title, daemon=True).start()

    def _handle_ai_error(self, error):
        self._hide_typing_indicator()
        self._create_message_bubble("System", f"⚠️ Error: {error}", is_user=False)
        self.send_btn.configure(state="normal")

    def _save_message(self, chat_id, sender, content):
        try:
            cursor = self.db.cursor()
            cursor.execute("INSERT INTO messages (chat_id, sender, content) VALUES (%s, %s, %s)",
                           (chat_id, sender, content))
            self.db.commit()
        except Exception as e:
            print(f"Failed to save message: {e}")

    def _insert_markdown(self, widget, text):
        """Simplistic markdown parser for Tkinter"""
        # Split by code blocks first
        parts = re.split(r'(```.*?```)', text, flags=re.DOTALL)
        
        for part in parts:
            if part.startswith("```") and part.endswith("```"):
                # Clean up code block
                code_content = part[3:-3].strip()
                # Remove language identifier if present (e.g., python)
                if '\n' in code_content:
                    first_line = code_content.split('\n')[0]
                    if ' ' not in first_line and len(first_line) < 15: # heuristic for lang tag
                        code_content = code_content[len(first_line)+1:]
                
                widget.insert("end", "\n" + code_content + "\n", "code_block")
            else:
                # Process inline formatting
                self._insert_inline_markdown(widget, part)

    def _insert_inline_markdown(self, widget, text):
        # bold (**text**)
        # italic (*text*)
        # inline code (`text`)
        # headers (# Text)
        
        # Regex for tokens: `code` OR **bold** OR *italic* OR \n
        token_pattern = r'(`[^`]+`|\*\*[^*]+\*\*|\*[^*]+\*|\n)'
        tokens = re.split(token_pattern, text)
        
        for token in tokens:
            if not token:
                continue
                
            if token.startswith("`") and token.endswith("`"):
                widget.insert("end", token[1:-1], "code")
            elif token.startswith("**") and token.endswith("**"):
                widget.insert("end", token[2:-2], "bold")
            elif token.startswith("*") and token.endswith("*"):
                widget.insert("end", token[1:-1], "italic")
            elif token.startswith("#"):
                 # Simple header check (at start of line usually, but simplify here)
                 if token.strip().startswith("# "):
                     widget.insert("end", token.strip()[2:] + "\n", "h1")
                 elif token.strip().startswith("## "):
                     widget.insert("end", token.strip()[3:] + "\n", "h2")
                 else:
                     widget.insert("end", token)
            else:
                widget.insert("end", token)
    
    def _generate_chat_title(self):
        """Generate a dynamic chat title based on the first message"""
        try:
            # Get the first user message
            cursor = self.db.cursor()
            cursor.execute(
                "SELECT content FROM messages WHERE chat_id = %s AND sender = 'user' ORDER BY timestamp ASC LIMIT 1",
                (self.current_chat_id,)
            )
            result = cursor.fetchone()
            
            if result:
                first_message = result[0]
                
                # Generate a short title using the LLM
                title_prompt = f"""Generate a very short (3-5 words max) title for a chat that starts with this message: "{first_message}"
                
Rules:
- Maximum 5 words
- No quotes or punctuation
- Capitalize first letter only
- Be descriptive and specific

Title:"""
                
                title = self.llm_service.model.invoke(title_prompt).content.strip()
                
                # Clean up the title
                title = title.replace('"', '').replace("'", '').strip()
                if len(title) > 50:
                    title = title[:47] + "..."
                
                # Update the database
                cursor.execute(
                    "UPDATE chats SET title = %s WHERE chat_id = %s",
                    (title, self.current_chat_id)
                )
                self.db.commit()
                
                # Refresh the sidebar
                self.root.after(0, self._load_chat_history_list)
                
        except Exception as e:
            print(f"Failed to generate chat title: {e}")
