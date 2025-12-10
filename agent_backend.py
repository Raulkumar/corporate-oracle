import lancedb
import google.generativeai as genai
import os
from pypdf import PdfReader
from dotenv import load_dotenv

# Load keys
load_dotenv()
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

class AgentBrain:
    def __init__(self):
        # 1. Initialize DB
        self.db = lancedb.connect("./lancedb_data")
        self.table_name = "corp_knowledge"
        self.embed_model = "models/text-embedding-004"
        
        # 2. Define the Tools
        # NOW WE HAVE TWO TOOLS: Search + Calculator
        self.tools = [self.search_knowledge_base, self.calculate_math]
        
        # 3. Initialize Agent with Tools
        self.model = genai.GenerativeModel(
            'models/gemini-2.5-flash-lite',
            tools=self.tools
        )
        self.chat = self.model.start_chat(enable_automatic_function_calling=True)

    # ... (Keep get_embedding, ingest_pdf, and search_knowledge_base EXACTLY the same)

    # --- NEW TOOL: CALCULATOR ---
    def calculate_math(self, expression: str):
        """
        A safe calculator for mathematical operations. 
        Use this whenever you need to perform math, sum numbers, or calculate dates/limits.
        Input should be a simple math expression like "20 - 5" or "3 * 6".
        """
        print(f"\n🧮 AGENT THINKING: Calculating '{expression}'...")
        try:
            # We use Python's eval() responsibly here for a demo
            # In production, use a safer math parser
            # Filter to ensure only safe characters are used
            safe_chars = "0123456789+-*/(). "
            if not all(char in safe_chars for char in expression):
                return "Error: Unsafe characters in math expression."
                
            result = eval(expression)
            return str(result)
        except Exception as e:
            return f"Math Error: {e}"

    # ... (Keep the ask() function EXACTLY the same)

    def get_embedding(self, text, task_type="retrieval_query"):
        try:
            return genai.embed_content(
                model=self.embed_model,
                content=text,
                task_type=task_type
            )['embedding']
        except: return []

    # --- THE TOOL ---
    def search_knowledge_base(self, query: str):
        """
        Searches the internal Corporate/HR policy documents for relevant information.
        Use this tool whenever the user asks a question about company rules, manuals, or documents.
        """
        print(f"\n🕵️ AGENT THINKING: Searching database for '{query}'...") 
        
        try:
            tbl = self.db.open_table(self.table_name)
            query_vec = self.get_embedding(query)
            
            # Semantic Search
            results = tbl.search(query_vec).limit(3).to_list()
            
            if not results:
                return "No relevant information found in the database."
            
            # Return the raw text found
            return "\n\n".join([r['text'] for r in results])
            
        except Exception as e:
            return f"Error searching database: {e}"

    # --- INGESTION (Same as before) ---
    def ingest_pdf(self, pdf_file):
        reader = PdfReader(pdf_file)
        full_text = ""
        for page in reader.pages:
            full_text += page.extract_text() + "\n"
            
        chunk_size = 1000
        chunks = []
        for i in range(0, len(full_text), chunk_size - 100):
            chunks.append(full_text[i:i+chunk_size])
            
        data_to_store = []
        for i, chunk in enumerate(chunks):
            vec = self.get_embedding(chunk, "retrieval_document")
            if vec:
                data_to_store.append({
                    "id": f"chunk_{i}", 
                    "text": chunk, 
                    "vector": vec, 
                    "source": pdf_file.name
                })
        
        self.db.drop_table(self.table_name, ignore_missing=True)
        self.db.create_table(self.table_name, data_to_store)
        return len(chunks)

    # --- MAIN INTERFACE ---
    def ask(self, user_input):
        try:
            # The SDK automatically calls the tool if Gemini decides it needs it
            response = self.chat.send_message(user_input)
            return response.text
        except Exception as e:
            return f"Agent Error: {e}"