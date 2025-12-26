import os
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_mistralai import MistralAIEmbeddings
# Fallback to HuggingFace if no API key for embeddings
from langchain_community.embeddings import HuggingFaceEmbeddings

class RAGService:
    def __init__(self, persist_directory="./rag_db"):
        self.persist_directory = persist_directory
        self.vector_store = None
        self._initialize_embeddings()

    def _initialize_embeddings(self):
        api_key = os.getenv("MISTRAL_API_KEY")
        if api_key:
            self.embeddings = MistralAIEmbeddings(model="mistral-embed")
        else:
            print("Warning: MISTRAL_API_KEY not found. Using HuggingFace embeddings (all-MiniLM-L6-v2).")
            self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    def ingest_documents(self, source_directory):
        """
        Ingest documents from a directory (PDF, TXT)
        """
        if not os.path.exists(source_directory):
            print(f"Directory {source_directory} does not exist.")
            return

        loaders = [
            DirectoryLoader(source_directory, glob="**/*.txt", loader_cls=TextLoader),
            DirectoryLoader(source_directory, glob="**/*.pdf", loader_cls=PyPDFLoader)
        ]
        
        documents = []
        for loader in loaders:
            try:
                documents.extend(loader.load())
            except Exception as e:
                print(f"Error loading documents: {e}")

        if not documents:
            print("No documents found to ingest.")
            return

        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        splits = text_splitter.split_documents(documents)

        # Create/Update Vector Store using FAISS (doesn't require NumPy < 2)
        self.vector_store = FAISS.from_documents(splits, self.embeddings)
        
        # Save to disk
        self.vector_store.save_local(self.persist_directory)
        print(f"Ingested {len(splits)} chunks into RAG memory.")

    def get_retriever(self):
        if not self.vector_store:
            if os.path.exists(self.persist_directory):
                self.vector_store = FAISS.load_local(
                    self.persist_directory, 
                    self.embeddings,
                    allow_dangerous_deserialization=True
                )
            else:
                return None
        
        return self.vector_store.as_retriever(search_kwargs={"k": 3})

    def retrieve_context(self, query):
        retriever = self.get_retriever()
        if not retriever:
            return ""
        
        docs = retriever.invoke(query)
        return "\n\n".join([doc.page_content for doc in docs])
