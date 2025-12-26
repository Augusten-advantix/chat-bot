import os
from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

class LLMService:
    def __init__(self):
        self.api_key = os.getenv("MISTRAL_API_KEY")
        self.model = None
        self._initialize_model()

    def _initialize_model(self):
        if self.api_key:
            self.model = ChatMistralAI(
                model="mistral-tiny", 
                temperature=0.7,
                mistral_api_key=self.api_key
            )
        else:
            # Placeholder for local model logic (e.g. using Ollama or LlamaCpp)
            print("MISTRAL_API_KEY missing. AI will not function correctly without configuration.")
            # For robustness, we could mock it or set up a local LLM fallback
            # self.model = ChatOllama(model="mistral") 

    def generate_response(self, user_query, context, chat_history):
        if not self.model:
            return "Error: AI model not configured."

        # Format history string
        history_str = "\n".join([f"{msg['role']}: {msg['content']}" for msg in chat_history])

        template = """Answer the user's question based on the following context and conversation history.
        
        Context:
        {context}
        
        History:
        {history}
        
        User: {question}
        AI:"""

        prompt = ChatPromptTemplate.from_template(template)
        chain = prompt | self.model | StrOutputParser()

        try:
            return chain.invoke({
                "context": context,
                "history": history_str,
                "question": user_query
            })
        except Exception as e:
            return f"Error generating response: {str(e)}"
