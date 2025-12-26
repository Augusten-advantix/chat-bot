"""
Test script to verify RAG service functionality
"""
import os
from src.backend.rag_service import RAGService

def test_rag():
    print("=" * 50)
    print("Testing RAG Service")
    print("=" * 50)
    
    # Create test data directory if it doesn't exist
    test_dir = "test_data"
    if not os.path.exists(test_dir):
        os.makedirs(test_dir)
        print(f"\n✓ Created {test_dir} directory")
        
        # Create a sample document
        with open(f"{test_dir}/sample.txt", "w") as f:
            f.write("""
            This is a sample document for RAG testing.
            The AI Chat Application uses Retrieval-Augmented Generation to provide context-aware responses.
            Mistral is a powerful language model that can understand and generate human-like text.
            """)
        print(f"✓ Created sample document in {test_dir}/sample.txt")
    
    # Initialize RAG service
    print("\n1. Initializing RAG service...")
    rag = RAGService(persist_directory="./test_rag_db")
    print("   ✓ RAG service initialized")
    
    # Ingest documents
    print(f"\n2. Ingesting documents from {test_dir}...")
    rag.ingest_documents(test_dir)
    
    # Test retrieval
    print("\n3. Testing context retrieval...")
    query = "What is RAG?"
    context = rag.retrieve_context(query)
    
    if context:
        print(f"   ✓ Retrieved context for query: '{query}'")
        print(f"\n   Context preview:")
        print(f"   {context[:200]}...")
    else:
        print("   ✗ No context retrieved")
    
    print("\n" + "=" * 50)
    print("RAG service test completed!")
    print("=" * 50)

if __name__ == "__main__":
    test_rag()
