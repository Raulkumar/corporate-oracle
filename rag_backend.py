#1. rag_backend.py (The Engine)
#This file handles the heavy lifting: reading PDFs, chunking text, managing LanceDB, and talking to Gemini. 
#It is a class-based structure, which is how pros write it.


import lancedb
import google.generativeai as genai
import os
from pypdf import PdfReader
from dotenv import load_dotenv

# Load keys
load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

class RAGBrain:
    def __init__(self):
        # Initialize DB in a local folder
        self.db = lancedb.connect("./lancedb_data")
        self.table_name = "corp_knowledge"
        
        # Initialize Gemini Models
        self.embed_model = "models/text-embedding-004"
        self.chat_model = genai.GenerativeModel('models/gemini-2.5-flash-lite')

    def get_embedding(self, text, task_type="retrieval_document"):
        try:
            return genai.embed_content(
                model=self.embed_model,
                content=text,
                task_type=task_type
            )['embedding']
        except Exception as e:
            print(f"Embedding Error: {e}")
            return []

    def ingest_pdf(self, pdf_file):
        """Reads PDF -> Chunks -> Vectorizes -> Stores in DB"""
        print("📄 Reading PDF...")
        reader = PdfReader(pdf_file)
        full_text = ""
        for page in reader.pages:
            full_text += page.extract_text() + "\n"
            
        # Chunking (Simple overlap method)
        chunk_size = 1000
        overlap = 100
        chunks = []
        for i in range(0, len(full_text), chunk_size - overlap):
            chunks.append(full_text[i:i+chunk_size])
            
        print(f"🧩 Created {len(chunks)} chunks.")
        
        # Vectorize
        data_to_store = []
        for i, chunk in enumerate(chunks):
            vector = self.get_embedding(chunk, "retrieval_document")
            if vector:
                data_to_store.append({
                    "id": f"chunk_{i}",
                    "text": chunk,
                    "vector": vector,
                    "source": pdf_file.name
                })
        
        # Store in LanceDB (Overwrite previous knowledge for now)
        self.db.drop_table(self.table_name, ignore_missing=True)
        self.db.create_table(self.table_name, data_to_store)
        return len(chunks)

    def ask(self, query):
        """Searches DB -> Generates Answer"""
        try:
            tbl = self.db.open_table(self.table_name)
        except:
            return "Knowledge base is empty. Please upload a document first."

        # 1. Search Vector DB
        query_vec = self.get_embedding(query, "retrieval_query")
        results = tbl.search(query_vec).limit(3).to_list() # Get top 3 chunks
        
        if not results:
            return "I couldn't find any relevant info in the documents."
            
        # 2. Construct Context
        context_text = "\n\n".join([r['text'] for r in results])
        
        # 3. Generate Answer with RAG Prompt
        prompt = f"""
        You are a Corporate Oracle. Answer the user's question STRICTLY based on the context below.
        If the answer is not in the context, say "I don't know."
        
        CONTEXT:
        {context_text}
        
        USER QUESTION:
        {query}
        """
        
        response = self.chat_model.generate_content(prompt)
        return response.text