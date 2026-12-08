# RAG Project - Learning Step by Step

This is a **Retrieval-Augmented Generation (RAG)** project where we build an application to upload PDFs and later create a smart search system. We'll learn each step one at a time.

---

## What is RAG?

RAG = **Retrieval-Augmented Generation**

Simple explanation:
- You upload your PDFs (like research papers, notes, books)
- The system extracts text and stores it as "vectors" (numbers that represent meaning)
- Later, when you ask a question, it finds the most relevant parts of your PDFs
- It sends those parts + your question to an AI (like ChatGPT)
- The AI reads your PDFs and gives you an answer based on them

**Why RAG?**
- Normal ChatGPT only knows things until its training date
- RAG lets ChatGPT answer questions about YOUR documents
- Your data stays private (doesn't go to OpenAI if you use local embeddings)

---

## Project Progress

### ✅ STEP 1: Upload PDF (DONE)
- User opens the web app
- Clicks "Choose file" and selects a PDF
- Clicks "Upload"
- PDF is saved to `uploads/` folder

**Files involved:**
- `app.py` - Flask web server
- `templates/index.html` - The web page

**How it works:**
```
User browser
    ↓ (opens http://localhost:5050)
Flask app (app.py)
    ↓ (shows upload form)
User selects PDF and clicks Upload
    ↓ (submits form via POST)
Flask app (upload_pdf function)
    ↓ (checks the file)
Save to uploads/ folder
    ↓ (success message)
User sees: "Uploaded successfully as: 20261206_120000_notes.pdf"
```

### ✅ STEP 2: Extract Text from PDF (DONE)
- When PDF is uploaded, automatically extract all text from it
- Save the text to a `.txt` file in `txt_files/` folder

**What we added:**
- New function in `app.py`: `extract_text_from_pdf()` - Extracts text page by page
- New function in `app.py`: `save_extracted_text()` - Saves to txt file
- Uses library: `pypdf`

**Flow:**
```
Upload PDF → Extract text → Count words/pages → Save to txt_files/
```

**Success message now shows:**
```
"Upload successful! Extracted 29 words from 1 pages. 
Saved as: 20261206_103558_learning.pdf and 20261206_103558_learning.txt"
```

### ✅ STEP 3: Split Text into Chunks (DONE)
- PDFs can be hundreds of pages
- Split text into small pieces (500 chars per chunk)
- Each chunk can be processed independently for RAG
- Chunks overlap for context

**What we added:**
- New function in `app.py`: `split_text_into_chunks()` - Splits using langchain
- New function in `app.py`: `save_chunks()` - Saves chunks to JSON
- Uses library: `langchain-text-splitters`

**Flow:**
```
Extracted text (105 words)
    ↓
Split into chunks (500 chars per chunk, 50 char overlap):
  - Chunk 1: "Chapter 1: Machine learning is a subset..."
  - Chunk 2: "Reinforcement learning uses rewards..."
    ↓
Saved to JSON: chunks/filename.json
```

**Success message shows:** `"...into 2 chunks..."`

### ✅ STEP 4: Create Embeddings (DONE)
- Embeddings = convert text into 384 numbers (vectors)
- Each chunk becomes a vector of 384 numbers
- These numbers represent the "meaning" of the text
- Similar texts have similar vectors (high dot product)

**What we added:**
- New function in `app.py`: `create_embeddings()` - Uses sentence-transformers model
- New function in `app.py`: `save_embeddings()` - Saves chunks + embeddings to JSON
- Uses library: `sentence-transformers` (all-MiniLM-L6-v2 model)

**Flow:**
```
Chunk 1: "Machine learning is a subset of AI"
    ↓
Embedding model (sentence-transformers)
    ↓
Vector: [-0.0412, -0.0158, -0.0118, 0.0131, 0.0359, ... 384 numbers]

Chunk 2: "It enables computers to learn from data"
    ↓
Vector: [-0.0669, 0.0466, 0.0240, -0.0026, -0.0173, ... 384 numbers]
    ↓
Similarity: 0.6053 (high = related topics)
```

**Success message shows:** `"...into 2 chunks with 2 embeddings..."`

### ✅ STEP 5: Store in Vector DB (DONE)
- Save all chunks + embeddings to a database
- Database: **Chroma** (runs on your computer, free, fast)
- Collections: One collection per PDF, searchable by similarity
- Each chunk stored with its 384-dimensional embedding

**What we added:**
- New function in `app.py`: `store_in_chroma()` - Stores embeddings in Chroma
- Chroma client initialized on app startup
- Create `chroma_db/` folder to store database files
- Uses library: `chromadb`

**Flow:**
```
Chunks + 384-dim embeddings
    ↓
Chroma collection (e.g., "ml_guide")
    ↓
Stored with metadata (source, filename, chunk_index)
    ↓
Ready for search! (Step 6)
```

**Success message shows:** `"Stored in Chroma collection: 'ml_guide'"`

**Database structure:**
```
chroma_db/
├── chroma.sqlite3           # Main database file
└── [collection-id]/         # Data for each collection
    ├── embeddings.parquet   # Vectors
    ├── metadatas.parquet    # Metadata
    └── documents.parquet    # Text chunks
```

### ✅ STEP 6: Search the Vector DB (DONE)
- User asks a question
- Convert question to embedding (same model as chunks)
- Find similar chunks in Chroma database
- Return top 3 most relevant chunks with similarity scores

**What we added:**
- New Flask route: `/search` - Shows search interface
- New function in `app.py`: `search_in_chroma()` - Performs similarity search
- New template: `templates/search.html` - Search page with results
- Updated `index.html` - Added navigation link to search

**Flow:**
```
User visits: /search
    ↓
Selects collection (which PDF) + enters question
    ↓
Question converted to embedding
    ↓
Chroma searches: find vectors most similar to question vector
    ↓
Return top 3 results:
  - Result 1: "Machine learning is a subset of AI..." (52.7% similar)
  - Result 2: "Data is the foundation..." (45.2% similar)
  - Result 3: "Features must be selected..." (38.1% similar)
```

**Success example:**
```
Query: "What is machine learning?"
    ↓
Result 1: 52.7% similar - "Machine learning is a subset of AI..."
Result 2: 45.2% similar - "Data is the foundation..."
Result 3: 38.1% similar - "Features must be selected..."
```

### ✅ STEP 7: Use LLM for RAG (DONE!)
- Search for relevant chunks in Chroma
- Send chunks + question to Claude API
- Claude generates intelligent answer based on PDFs
- Display answer + the chunks used

**What we added:**
- New Flask route: `/ask` - Shows Q&A interface
- New function in `app.py`: `ask_claude()` - THE RAG MAGIC!
- New template: `templates/ask.html` - Q&A page
- Updated navigation in all templates

**Flow (THE COMPLETE RAG SYSTEM!):**
```
User asks: "What is machine learning?"
    ↓
System searches Chroma for relevant chunks
    ↓
Top 3 chunks sent to Claude with question
    ↓
Claude reads chunks and generates answer
    ↓
Show to user:
  - Claude's intelligent answer
  - The chunks Claude used
```

**Success example:**
```
User Question: "What is machine learning?"
    ↓
Claude's Answer:
  "Machine learning is a subset of artificial intelligence...
   It enables computers to learn from data without being 
   explicitly programmed. There are three main paradigms..."
    ↓
Chunks Used (3):
  1. "Machine learning is a subset of artificial intelligence..."
  2. "It allows systems to improve their performance..."
  3. "There are three main paradigms..."
```

**To use Step 7, you need a Claude API key:**

1. Get API key from: https://console.anthropic.com/
2. Set environment variable:
   ```bash
   export ANTHROPIC_API_KEY="sk-ant-..."
   ```
3. Or add to your shell profile (~/.zshrc or ~/.bash_profile)

---

## Current Setup (Step 1)

### Project Structure
```
readPDF/
├── app.py                 # Main Flask app (STEP 1-7) - ALL THE RAG MAGIC!
├── templates/
│   ├── index.html        # Upload form page
│   ├── search.html       # Search page (STEP 6)
│   └── ask.html          # Q&A page with Claude (STEP 7)
├── uploads/              # Where PDFs are saved (STEP 1)
├── txt_files/            # Where extracted text is saved (STEP 2)
├── chunks/               # Where chunks and embeddings are saved (STEP 3-4)
├── chroma_db/            # Vector database files (STEP 5)
│   ├── chroma.sqlite3    # Main database
│   └── [collection-id]/  # Vectors for each PDF
└── README.md             # This file

Files created per upload:
├── uploads/20261206_120000_ml_guide.pdf
├── txt_files/20261206_120000_ml_guide.txt
├── chunks/20261206_120000_ml_guide.json
└── chunks/20261206_120000_ml_guide_embeddings.json
```

### File Explanations

**app.py** (Main application)
```python
# Top section: imports (libraries we're using)
from flask import Flask, render_template, request
from werkzeug.utils import secure_filename

# Middle section: configuration (settings)
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # Max 10 MB

# Function section: what happens when user visits /
@app.route("/", methods=["GET", "POST"])
def upload_pdf():
    # GET: show the form
    # POST: user submitted the form, save the file

# Bottom section: start the server
if __name__ == "__main__":
    app.run(debug=True, port=5050)
```

**templates/index.html** (Web page)
```html
<!-- Shows the upload form -->
<!-- When user clicks Upload, it POSTs to app.py -->
<form method="post" enctype="multipart/form-data">
    <input type="file" name="pdf_file" accept="application/pdf" required>
    <button type="submit">Upload</button>
</form>
```

---

## Installation & Running

### 1. Install Python Libraries (One time)
```bash
pip install flask werkzeug pypdf langchain-text-splitters sentence-transformers numpy chromadb anthropic
```

**Libraries:**
- `flask` - Web framework
- `werkzeug` - File upload handling
- `pypdf` - PDF text extraction (STEP 2)
- `langchain-text-splitters` - Text chunking (STEP 3)
- `sentence-transformers` - Convert text to embeddings (STEP 4)
- `numpy` - Working with embedding arrays (STEP 4)
- `chromadb` - Vector database (STEP 5)
- `anthropic` - Claude API for RAG (STEP 7)

### 2. Run the App
```bash
cd /Users/sujeetrai/Desktop/python-mentor/readPDF
python3 app.py
```

You should see:
```
 * Running on http://127.0.0.1:5050
 * Debug mode: on
```

### 3. Open in Browser
Go to: **http://localhost:5050**

### 4. Test Upload
- Click "Choose File" → select any PDF → Click "Upload"
- You should see: "Uploaded successfully as: [filename].pdf"
- The PDF is now in `uploads/` folder

### 5. Stop the Server
Press `Ctrl + C` in the terminal

---

## Common Issues

**Issue: "Port 5050 already in use"**
- Change line in app.py: `app.run(debug=True, port=5051)`
- Or use: `lsof -i :5050` to find what's using it

**Issue: "No such file or directory: templates/index.html"**
- Make sure you're in the right folder
- Check: `ls templates/index.html` should work

**Issue: PDF upload fails**
- Make sure it's a real PDF (starts with `%PDF-`)
- File must be under 10 MB
- Check folder permissions: `ls -la uploads/`

---

## Learning Path (What You'll Learn)

By following this step by step, you'll learn:

1. **Step 1** ✅ - Web forms, file uploads, Flask basics
2. **Step 2** ✅ - PDF text extraction with pypdf
3. **Step 3** ✅ - Text splitting into chunks with langchain
4. **Step 4** ✅ - Vector embeddings with sentence-transformers
5. **Step 5** ✅ - Vector databases with Chroma
6. **Step 6** ✅ - Vector search, finding similar content
7. **Step 7** ✅ - LLM integration with Claude, complete RAG system

Each step builds on the previous one!

---

## 🎉 CONGRATULATIONS! YOU BUILT A COMPLETE RAG SYSTEM!

You've successfully created:
- ✅ PDF upload & storage
- ✅ Text extraction & processing
- ✅ Vector embeddings (ML)
- ✅ Vector database (Chroma)
- ✅ Semantic search
- ✅ LLM integration (Claude)

**You have a production-ready RAG chatbot!** 🚀

### How to Get Your Claude API Key

1. Visit: https://console.anthropic.com/
2. Sign up or log in
3. Go to "API Keys" section
4. Click "Create Key"
5. Copy your API key (starts with `sk-ant-`)

### Set Up Your API Key

**Option 1: Environment Variable (Recommended)**
```bash
export ANTHROPIC_API_KEY="sk-ant-your-key-here"
python3 app.py
```

**Option 2: Add to ~/.zshrc (or ~/.bash_profile)**
```bash
echo 'export ANTHROPIC_API_KEY="sk-ant-your-key-here"' >> ~/.zshrc
source ~/.zshrc
python3 app.py
```

### Try It Out!

```bash
1. python3 app.py
2. Open http://localhost:5050
3. Upload a PDF
4. Go to "Ask Claude" tab
5. Ask questions about your PDF!
```

### What You've Learned

**Technology Stack:**
- Flask (web framework)
- sentence-transformers (embeddings)
- Chroma (vector DB)
- Claude API (LLM)
- langchain (text processing)

**RAG Concepts:**
- Embeddings & vectors
- Semantic search
- Retrieval & generation
- Prompt engineering
- Vector databases

**What's Next?**
- Deploy to cloud (Heroku, Railway, AWS)
- Add multiple PDF search
- Build a chat history feature
- Use different LLMs (GPT-4, Llama, etc.)
- Add filters & metadata search
- Implement caching for faster searches

### Production Improvements

```python
# Ideas to implement:
1. Database for storing search history
2. User authentication
3. Multiple PDFs per user
4. Conversation memory (follow-ups)
5. PDF URL support
6. OCR for scanned PDFs
7. Streaming responses
8. Rate limiting & usage tracking
9. Admin dashboard
10. Analytics
```

**You're ready to build amazing RAG applications!** 🎓

---

## References

- **Flask** (web framework): https://flask.palletsprojects.com/
- **Chroma** (vector DB): https://docs.trychroma.com/
- **LangChain** (text processing): https://python.langchain.com/
- **Sentence Transformers** (embeddings): https://www.sbert.net/
- **RAG Explanation**: https://docs.anthropic.com/en/docs/build-a-rag-chatbot-with-claude

---

**Made for learning. Happy coding! 🚀**
