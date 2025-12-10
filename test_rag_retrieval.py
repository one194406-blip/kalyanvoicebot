"""
Quick test script to verify RAG is retrieving price data correctly
"""
import os
import sys
from dotenv import load_dotenv

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from modules import rag

load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")

print("=" * 60)
print("RAG RETRIEVAL TEST - Price Data")
print("=" * 60)

# Test queries
test_queries = [
    "What is the gold rate?",
    "Tell me gold price",
    "How much is gold today?",
    "Gold rate per gram",
    "22 carat gold price"
]

for query in test_queries:
    print(f"\nQuery: '{query}'")
    print("-" * 60)
    
    context = rag.get_relevant_context(query, API_KEY)
    
    if context:
        print(f"[OK] Context retrieved ({len(context)} characters)")
        print("\nRetrieved Context:")
        print(context[:500])  # Show first 500 chars
        
        # Check if today's date is in context
        if "2025-11-24" in context:
            print("\n[OK] TODAY'S DATE (2025-11-24) FOUND IN CONTEXT!")
        else:
            print("\n[WARNING] Today's date NOT found in context")
            
        # Check if price is in context
        if "11,470" in context or "11470" in context:
            print("[OK] Gold price found in context")
        else:
            print("[WARNING] Gold price NOT found in context")
    else:
        print("[ERROR] No context retrieved!")
    
    print("-" * 60)

print("\n" + "=" * 60)
print("Test Complete!")
print("=" * 60)
