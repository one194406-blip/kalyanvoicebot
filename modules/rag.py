import os
import pickle
import numpy as np
import faiss
import google.generativeai as genai
from pypdf import PdfReader
import glob
import time

VECTOR_STORE_PATH = "faiss_index.bin"
CHUNKS_PATH = "chunks.pkl"
PDF_FOLDER = "pdfs"

def get_text_chunks(text, chunk_size=1000, chunk_overlap=200):
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end]
        chunks.append(chunk)
        start += chunk_size - chunk_overlap
    return chunks

def get_embeddings_batch(texts, api_key, batch_size=5, delay=2):
    """
    Get embeddings with rate limit handling
    """
    genai.configure(api_key=api_key)
    all_embeddings = []
    
    # Process in smaller batches with delays
    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        retries = 3
        
        while retries > 0:
            try:
                print(f"   Processing batch {i//batch_size + 1}/{(len(texts)-1)//batch_size + 1}...")
                result = genai.embed_content(
                    model="models/embedding-001",
                    content=batch,
                    task_type="retrieval_document",
                    title="Document chunks"
                )
                all_embeddings.extend(result['embedding'])
                
                # Add delay between batches to respect rate limits
                if i + batch_size < len(texts):
                    time.sleep(delay)
                break
                
            except Exception as e:
                error_str = str(e)
                if "429" in error_str or "quota" in error_str.lower():
                    retries -= 1
                    if retries > 0:
                        wait_time = (4 - retries) * 10  # 10s, 20s, 30s
                        print(f"   Rate limit hit. Waiting {wait_time}s before retry...")
                        time.sleep(wait_time)
                    else:
                        raise Exception(f"Rate limit exceeded. Please wait a few minutes and try again.\n{error_str}")
                else:
                    raise e
    
    return all_embeddings

def get_embeddings(texts, api_key):
    """Wrapper for backward compatibility"""
    return get_embeddings_batch(texts, api_key, batch_size=5, delay=2)

def process_document(file_path, api_key):
    if not api_key:
        return None, "API Key missing"
    
    try:
        text = ""
        if file_path.endswith(".pdf"):
            reader = PdfReader(file_path)
            for page in reader.pages:
                text += page.extract_text() + "\n"
        else:
            with open(file_path, "r", encoding="utf-8") as f:
                text = f.read()
        
        chunks = get_text_chunks(text)
        if not chunks:
            return None, "No text found in document"
            
        embeddings = get_embeddings(chunks, api_key)
        embeddings_np = np.array(embeddings).astype('float32')
        
        dimension = embeddings_np.shape[1]
        index = faiss.IndexFlatL2(dimension)
        index.add(embeddings_np)
        
        faiss.write_index(index, VECTOR_STORE_PATH)
        with open(CHUNKS_PATH, "wb") as f:
            pickle.dump(chunks, f)
            
        return True, "Success"
    except Exception as e:
        return None, str(e)

def initialize_pdfs_from_folder(api_key):
    """
    Automatically process all PDFs from the pdfs folder on startup
    """
    if not api_key:
        print("WARNING: API Key not set. Skipping PDF initialization.")
        return False, "API Key missing"
    
    # Check if pdfs folder exists
    if not os.path.exists(PDF_FOLDER):
        os.makedirs(PDF_FOLDER)
        print(f"Created {PDF_FOLDER} folder")
        return False, "No PDFs found"
    
    # Get all PDF files
    pdf_files = glob.glob(os.path.join(PDF_FOLDER, "*.pdf"))
    txt_files = glob.glob(os.path.join(PDF_FOLDER, "*.txt"))
    all_files = pdf_files + txt_files
    
    if not all_files:
        print(f"WARNING: No PDF or TXT files found in {PDF_FOLDER} folder")
        return False, "No documents found"
    
    print(f"Found {len(all_files)} document(s) in {PDF_FOLDER} folder")
    
    try:
        all_chunks = []
        
        # Process each file
        for file_path in all_files:
            print(f"Processing: {os.path.basename(file_path)}")
            
            text = ""
            if file_path.endswith(".pdf"):
                reader = PdfReader(file_path)
                for page in reader.pages:
                    text += page.extract_text() + "\n"
            else:
                with open(file_path, "r", encoding="utf-8") as f:
                    text = f.read()
            
            chunks = get_text_chunks(text)
            all_chunks.extend(chunks)
            print(f"   Extracted {len(chunks)} chunks")
        
        if not all_chunks:
            return False, "No text found in documents"
        
        # Save chunks first (so keyword search works even if embeddings fail)
        with open(CHUNKS_PATH, "wb") as f:
            pickle.dump(all_chunks, f)
        print(f"Saved {len(all_chunks)} chunks for keyword search")
        
        # Try to create embeddings (but don't fail if quota exceeded)
        try:
            print(f"Creating embeddings for {len(all_chunks)} total chunks...")
            print(f"This may take a while with rate limiting...")
            embeddings = get_embeddings(all_chunks, api_key)
            embeddings_np = np.array(embeddings).astype('float32')
            
            dimension = embeddings_np.shape[1]
            index = faiss.IndexFlatL2(dimension)
            index.add(embeddings_np)
            
            faiss.write_index(index, VECTOR_STORE_PATH)
            
            print(f"SUCCESS: Processed {len(all_files)} document(s) with {len(all_chunks)} chunks")
            print(f"Vector search enabled!")
            return True, f"Processed {len(all_files)} documents with vector search"
            
        except Exception as embed_error:
            error_str = str(embed_error)
            if "429" in error_str or "quota" in error_str.lower():
                print(f"WARNING: Embedding quota exceeded. Using keyword search only.")
                print(f"Your bot will still work! Embeddings will be created when quota resets.")
                return True, f"Processed {len(all_files)} documents (keyword search only - quota limit reached)"
            else:
                print(f"WARNING: Embedding failed: {embed_error}")
                print(f"Falling back to keyword search")
                return True, f"Processed {len(all_files)} documents (keyword search only)"
        
    except Exception as e:
        print(f"ERROR: Error processing PDFs: {e}")
        return False, str(e)

def get_relevant_context(query, api_key):
    if not os.path.exists(CHUNKS_PATH):
        return ""
    
    # Try vector search first if index exists
    if os.path.exists(VECTOR_STORE_PATH) and api_key:
        try:
            genai.configure(api_key=api_key)
            query_embedding = genai.embed_content(
                model="models/embedding-001",
                content=query,
                task_type="retrieval_query"
            )['embedding']
            
            query_np = np.array([query_embedding]).astype('float32')
            
            index = faiss.read_index(VECTOR_STORE_PATH)
            with open(CHUNKS_PATH, "rb") as f:
                chunks = pickle.load(f)
                
            D, I = index.search(query_np, k=3)
            
            relevant_chunks = [chunks[i] for i in I[0] if i < len(chunks)]
            return "\n".join(relevant_chunks)
        except Exception as e:
            error_str = str(e)
            if "429" in error_str or "quota" in error_str.lower():
                print(f"Rate limit on query embedding, falling back to keyword search...")
                # Fall through to keyword search
            else:
                print(f"Error in RAG: {e}")
                return ""
    
    # Fallback: Simple keyword-based search
    try:
        with open(CHUNKS_PATH, "rb") as f:
            chunks = pickle.load(f)
        
        # Improved keyword matching with price-specific logic
        query_lower = query.lower()
        query_words = set(query_lower.split())
        
        # Price-related keywords that should boost score
        price_indicators = ['₹', 'price', 'rate', 'cost', 'per gram', 'carat', 
                          'today', 'current', 'updated', '2025', 'daily']
        
        scored_chunks = []
        for chunk in chunks:
            chunk_lower = chunk.lower()
            chunk_words = set(chunk_lower.split())
            
            # Base score: matching words
            matches = len(query_words & chunk_words)
            
            if matches > 0:
                score = matches
                
                # Bonus for price indicators in chunk
                for indicator in price_indicators:
                    if indicator in chunk_lower:
                        score += 2
                
                # Extra bonus if chunk contains numbers (likely price data)
                if any(char.isdigit() for char in chunk):
                    score += 3
                
                # Extra bonus for date format (YYYY-MM-DD)
                if '2025-' in chunk:
                    score += 5
                
                scored_chunks.append((score, chunk))
        
        # Sort by score and return top 3
        scored_chunks.sort(reverse=True, key=lambda x: x[0])
        relevant_chunks = [chunk for score, chunk in scored_chunks[:3]]
        
        if relevant_chunks:
            print(f"Using keyword search (found {len(relevant_chunks)} relevant chunks)")
            # Debug: show scores
            top_scores = [score for score, chunk in scored_chunks[:3]]
            print(f"Top chunk scores: {top_scores}")
            return "\n".join(relevant_chunks)
        
        return ""
    except Exception as e:
        print(f"Error in keyword search: {e}")
        return ""
