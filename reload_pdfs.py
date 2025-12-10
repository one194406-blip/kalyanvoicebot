"""
Force reload PDFs and rebuild RAG index
This will delete old chunks and recreate them from the pdfs folder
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
print("FORCE RELOAD PDFs")
print("=" * 60)

# Delete old files
files_to_delete = ['chunks.pkl', 'faiss_index.bin']
for file in files_to_delete:
    if os.path.exists(file):
        os.remove(file)
        print(f"[OK] Deleted old {file}")
    else:
        print(f"[INFO] {file} not found (already clean)")

print("\n" + "=" * 60)
print("Initializing PDFs from folder...")
print("=" * 60)

if not API_KEY:
    print("[ERROR] GOOGLE_API_KEY not found in .env file")
    sys.exit(1)

success, message = rag.initialize_pdfs_from_folder(API_KEY)

print("\n" + "=" * 60)
if success:
    print("[SUCCESS]")
    print(f"Message: {message}")
else:
    print("[FAILED]")
    print(f"Error: {message}")
print("=" * 60)

# Now test retrieval
print("\n" + "=" * 60)
print("Testing retrieval...")
print("=" * 60)

context = rag.get_relevant_context("What is the gold rate?", API_KEY)
if context:
    print(f"\n[OK] Context retrieved ({len(context)} chars)")
    print("\nFirst 300 characters:")
    print(context[:300])
    
    if "2025-11-24" in context:
        print("\n[OK] TODAY'S DATE FOUND!")
    else:
        print("\n[WARNING] Today's date NOT in context")
        
    if "11,470" in context or "11470" in context:
        print("[OK] Gold price FOUND!")
    else:
        print("[WARNING] Gold price NOT in context")
else:
    print("[ERROR] No context retrieved")

print("\n" + "=" * 60)
print("Done! You can now start your server.")
print("=" * 60)
