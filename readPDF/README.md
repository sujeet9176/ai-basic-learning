# RAG Project - Learning Step by Step 🚀

A **Retrieval-Augmented Generation (RAG)** system that lets you upload PDFs and ask intelligent questions about them using Claude AI!

---

## What is RAG? (Simple Explanation for Beginners)

**RAG = Retrieval-Augmented Generation**

Think of it like this:

```
Normal ChatGPT:
   User: "What's in my company's private document?"
   ChatGPT: "I don't know. I never saw it. I only know things until 2024."
   
RAG System:
   User: "What's in my company's private document?"
   System: (searches YOUR documents)
   System: (finds relevant parts)
   Claude: (reads those parts and answers YOUR question!)
```

**How it works:**
1. You upload your PDFs (notes, research papers, books, etc.)
2. System extracts text and converts it to "numbers" (embeddings/vectors)
3. When you ask a question, system finds the most relevant parts
4. Those parts are sent to Claude AI
5. Claude reads YOUR documents and gives you an answer

**Why RAG?**
- ✅ Normal AI doesn't know your private documents
- ✅ Your data stays on your computer (doesn't go to OpenAI)
- ✅ You can ask questions about ANY PDF
- ✅ Answers are based on YOUR documents, not the internet

---

## Technology Explained for Beginners

### What Technologies Are We Using?

```
┌─────────────────────────────────────────────────────────────┐
│          RAG SYSTEM TECHNOLOGY STACK                        │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  STEP 1-2: Text Processing                                │
│  ┌────────────────────────────────────────────────────┐   │
│  │ Flask (web framework)   - Web page you visit       │   │
│  │ PyPDF (library)         - Reads PDF files          │   │
│  │ LangChain (library)     - Splits text into chunks  │   │
│  └────────────────────────────────────────────────────┘   │
│                                                             │
│  STEP 3-4: Embeddings (Converting Text to Numbers)        │
│  ┌────────────────────────────────────────────────────┐   │
│  │ Sentence-Transformers   - Converts text to vectors │   │
│  │ (all-MiniLM-L6-v2)      - Each text = 384 numbers │   │
│  │                         - Similar text = similar  │   │
│  │                           numbers                 │   │
│  └────────────────────────────────────────────────────┘   │
│                                                             │
│  STEP 5: Vector Database (Storing Data)                  │
│  ┌────────────────────────────────────────────────────┐   │
│  │ Chroma - Stores all vectors for fast searching    │   │
│  │         - SQLite database (runs on your computer) │   │
│  │         - Free and fast!                          │   │
│  └────────────────────────────────────────────────────┘   │
│                                                             │
│  STEP 6-7: Search & Generate (The Magic!)                │
│  ┌────────────────────────────────────────────────────┐   │
│  │ Similarity Search - Find relevant text chunks     │   │
│  │ Claude API       - Generate intelligent answers   │   │
│  │ (Anthropic)      - Reads chunks and answers       │   │
│  └────────────────────────────────────────────────────┘   │
│                                                             │
└─────────────────────────────────────────────────────────────┘
```

---

## Understanding Embeddings (The Core Idea)

**What are embeddings?**

Embeddings are vectors (lists of numbers) that represent the MEANING of text.

```
Text: "Machine learning is a subset of AI"
         ↓ (goes through sentence-transformers model)
Embedding: [-0.0412, -0.0158, -0.0118, 0.0131, 0.0359, ... 384 numbers total]

Text: "AI enables computers to learn from data"
         ↓ (same model)
Embedding: [-0.0669, 0.0466, 0.0240, -0.0026, -0.0173, ... 384 numbers]

SIMILARITY:
If two texts have similar embeddings = they talk about similar topics!
Example: 60% similar (Chroma calculates this automatically)
```

**Why 384 numbers?**
- The sentence-transformers model chose 384 dimensions
- More numbers = more accurate = slower
- 384 is the perfect balance for speed and accuracy

**How does search work?**
1. User asks: "What is machine learning?"
2. System converts question to embedding (using same model)
3. Chroma compares question embedding with all chunk embeddings
4. Returns top 3 most similar chunks
5. Those chunks are sent to Claude with the question

---

## What is RAG?

RAG = **Retrieval-Augmented Generation**

Simple explanation:
- You upload your PDFs (like research papers, notes, books)
- The system extracts text and stores it as "vectors" (numbers that represent meaning)
- Later, when you ask a question, it finds the most relevant parts of your PDFs
- It sends those parts + your question to an AI (like Claude)
- The AI reads your PDFs and gives you an answer based on them

**Why RAG?**
- Normal Claude only knows things until its training date
- RAG lets Claude answer questions about YOUR documents
- Your data stays private (doesn't go to Anthropic servers)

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

### Quick Start (3 Steps for Beginners)

```bash
# Step 1: Install libraries (one time)
pip install flask werkzeug pypdf langchain-text-splitters sentence-transformers numpy chromadb anthropic python-dotenv

# Step 2: Create .env file with your API key
cd /Users/sujeetrai/Desktop/python-mentor/readPDF
nano .env
# Add this line: ANTHROPIC_API_KEY=sk-ant-your-key-here
# Replace with your REAL key from https://console.anthropic.com/

# Step 3: Run the app
python3 app.py

# Step 4: Open browser and go to http://localhost:5050
```

---

### Detailed Installation

#### 1. Install Python Libraries (One time)
```bash
pip install flask werkzeug pypdf langchain-text-splitters sentence-transformers numpy chromadb anthropic python-dotenv
```

**What each library does:**
- `flask` - Web server (shows the web page)
- `werkzeug` - Handles file uploads
- `pypdf` - Reads PDF files (STEP 2)
- `langchain-text-splitters` - Splits text into chunks (STEP 3)
- `sentence-transformers` - Converts text to embeddings (STEP 4)
- `numpy` - Works with numbers/arrays (STEP 4)
- `chromadb` - Vector database (STEP 5)
- `anthropic` - Claude API (STEP 7)
- `python-dotenv` - Loads .env file with API key

#### 2. Create .env File (VERY IMPORTANT!)

Navigate to project root:
```bash
cd /Users/sujeetrai/Desktop/python-mentor/readPDF
```

Create .env file:
```bash
nano .env
```

Add your Claude API key (get it from https://console.anthropic.com/):
```
ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
```

**Replace `sk-ant-your-actual-key-here` with YOUR key!**

Save and exit (Ctrl + X, then Y, then Enter)

**Verify file location:**
```bash
ls -la .env     # Should show .env in current directory
cat .env        # Should show ANTHROPIC_API_KEY=sk-ant-...
```

#### 3. Run the App
```bash
python3 app.py
```

You should see:
```
Loading embedding model... (this takes a few seconds on first run)
✓ Embedding model loaded!
Initializing Chroma vector database...
✓ Chroma database ready!
Initializing Claude API client...
✓ Claude API ready!
 * Running on http://127.0.0.1:5050
 * Debug mode: on
```

#### 4. Open in Browser
Go to: **http://localhost:5050**

#### 5. Test the System

**Test Step 1 (Upload):**
- Click "📤 Upload"
- Select a PDF file
- Click "Upload"
- You should see success message

**Test Step 6 (Search):**
- Click "🔍 Search"
- Select the PDF you uploaded
- Type a question: "What is this document about?"
- Click "Search"
- You should see chunks with similarity scores

**Test Step 7 (Ask Claude) - Full RAG:**
- Click "💬 Ask Claude"
- Select the PDF you uploaded
- Type a question: "What is this document about?"
- Click "Ask Claude"
- Claude should generate an intelligent answer based on your PDF!

#### 6. Stop the Server
Press `Ctrl + C` in the terminal

---

### Troubleshooting

| Problem | Solution |
|---------|----------|
| "Port 5050 already in use" | Change line in app.py: `app.run(debug=True, port=5051)` |
| ".env file not found" | Make sure .env is in project ROOT, not in templates/ |
| "ANTHROPIC_API_KEY not found" | Make sure .env file has correct line: `ANTHROPIC_API_KEY=sk-ant-...` |
| "Model not found" | Check your API key is valid at https://console.anthropic.com/ |
| "PDF upload fails" | Make sure it's a real PDF (starts with `%PDF-`) and under 10 MB |
| "Embedding model slow on first run" | Normal! It downloads ~50 MB model the first time. Wait a few seconds. |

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

---

## Complete RAG Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     THE COMPLETE RAG SYSTEM                     │
└─────────────────────────────────────────────────────────────────┘

STEP 1: UPLOAD PDF
┌──────────────────┐
│  User's Computer │
│  (web browser)   │
└────────┬─────────┘
         │ Opens http://localhost:5050
         ▼
┌──────────────────────┐
│  Flask Web App       │
│  (index.html form)   │
└────────┬─────────────┘
         │ User clicks "Upload PDF"
         ▼
┌──────────────────────┐
│  PDF File Selected   │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│  uploads/ folder     │
│  Saved: file.pdf     │
└──────────────────────┘

                    ↓ Automatically triggers...

STEP 2: EXTRACT TEXT
┌──────────────────────┐
│  pypdf library       │
│  Reads: file.pdf     │
│  Extracts: all text  │
└────────┬─────────────┘
         │
         ▼
┌──────────────────────┐
│  txt_files/ folder   │
│  Saved: file.txt     │
│  (29 words, 1 page)  │
└──────────────────────┘

                    ↓ Automatically triggers...

STEP 3: SPLIT INTO CHUNKS
┌──────────────────────────────────┐
│  LangChain TextSplitter          │
│  Input: 29 words                 │
│  Splits into: 500 chars/chunk    │
│  With 50 char overlap            │
└────────┬─────────────────────────┘
         │
         ▼
┌──────────────────────────────────┐
│  Chunk 1: "Machine learning..."  │
│  Chunk 2: "Reinforcement learn..." │
│  Saved to: chunks/file.json      │
└──────────────────────────────────┘

                    ↓ Automatically triggers...

STEP 4: CREATE EMBEDDINGS (CONVERT TEXT TO NUMBERS)
┌──────────────────────────────────┐
│  Sentence-Transformers Model     │
│  (all-MiniLM-L6-v2)              │
│  Input: "Machine learning is..." │
│  Output: [-0.041, -0.015, ...]   │
│  (384 numbers representing       │
│   the MEANING of the text)       │
└────────┬─────────────────────────┘
         │
         ▼
┌──────────────────────────────────┐
│  Embedding 1: [-0.041, -0.015...]│
│  Embedding 2: [-0.066, 0.046...]│
│  Saved: chunks/file_embeddings   │
└──────────────────────────────────┘

                    ↓ Automatically triggers...

STEP 5: STORE IN VECTOR DATABASE
┌──────────────────────────────────┐
│  Chroma Vector Database          │
│  Creates collection for this PDF │
│  Stores all chunks + embeddings  │
│  Ready for fast searching!       │
└────────┬─────────────────────────┘
         │
         ▼
┌──────────────────────────────────┐
│  chroma_db/ folder               │
│  ├─ chroma.sqlite3 (database)    │
│  └─ [collection-id]/             │
│     ├─ embeddings.parquet        │
│     ├─ metadatas.parquet         │
│     └─ documents.parquet         │
└──────────────────────────────────┘

═════════════════════════════════════════════════════════════════

NOW YOU CAN SEARCH AND ASK QUESTIONS!

STEP 6: SEARCH
┌──────────────────────────────────┐
│  User clicks "/search" page      │
│  Types: "What is ML?"            │
└────────┬─────────────────────────┘
         │
         ▼
┌──────────────────────────────────┐
│  Convert question to embedding   │
│  Using same model as before      │
│  Question becomes: [-0.012, ...]│
└────────┬─────────────────────────┘
         │
         ▼
┌──────────────────────────────────┐
│  Chroma searches ALL embeddings  │
│  Finds most similar chunks       │
│  Returns top 3 results:          │
│  1. 52.7% similar                │
│  2. 45.2% similar                │
│  3. 38.1% similar                │
└──────────────────────────────────┘

STEP 7: ASK CLAUDE (COMPLETE RAG!)
┌──────────────────────────────────┐
│  User clicks "/ask" page         │
│  Asks: "What is ML?"             │
└────────┬─────────────────────────┘
         │
         ▼
┌──────────────────────────────────┐
│  System searches Chroma          │
│  Gets top 3 relevant chunks      │
└────────┬─────────────────────────┘
         │
         ▼
┌──────────────────────────────────┐
│  Claude API (Anthropic)          │
│  Sends: question + 3 chunks      │
│  Claude reads chunks and         │
│  generates intelligent answer    │
└────────┬─────────────────────────┘
         │
         ▼
┌──────────────────────────────────┐
│  User sees:                      │
│  ✓ Claude's answer               │
│  ✓ The 3 chunks used             │
│  ✓ Similarity scores             │
│                                  │
│  MAGIC! 🎉                       │
└──────────────────────────────────┘
```

---

## Environment Setup (.env File)

### ⚠️ IMPORTANT: Where to Put .env File

The `.env` file should be in the **PROJECT ROOT DIRECTORY**, NOT in the `templates/` folder!

```
readPDF/                    ← PROJECT ROOT
├── .env                    ← .env goes HERE! ✅
├── app.py
├── templates/
│   ├── ask.html
│   ├── index.html
│   └── search.html
├── uploads/
├── txt_files/
├── chunks/
└── chroma_db/
```

### How to Get Your Claude API Key

1. Visit: https://console.anthropic.com/
2. Sign up or log in
3. Go to "API Keys" section
4. Click "Create Key"
5. Copy your API key (starts with `sk-ant-`)
6. **NEVER share this key!** It's like your password!

### Set Up Your API Key (3 Steps)

#### Step 1: Create .env file in project root
```bash
cd /Users/sujeetrai/Desktop/python-mentor/readPDF
nano .env
```

#### Step 2: Add your API key to .env
```
ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
```

**Replace `sk-ant-your-actual-key-here` with your REAL key from console.anthropic.com**

#### Step 3: Save and run the app
```bash
python3 app.py
```

The app will automatically load the API key from `.env` file!

### Verify Your Setup

Test if your API key works:
```bash
export ANTHROPIC_API_KEY="sk-ant-your-key"
curl https://api.anthropic.com/v1/messages \
  -H "x-api-key: $ANTHROPIC_API_KEY" \
  -H "anthropic-version: 2026-10-21" \
  -H "content-type: application/json" \
  -d '{"model": "claude-opus-5-5", "max_tokens": 100, "messages": [{"role": "user", "content": "Say hello"}]}'
```

If you see a response with text, your API key works! ✅

### Try It Out!

```bash
1. Create .env file (see above)
2. python3 app.py
3. Open http://localhost:5050
4. Upload a PDF
5. Go to "Ask Claude" tab
6. Ask questions about your PDF!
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

## Deployment: Docker & AKS (For Junior Devs)

### Why Docker?

**Docker = Package your app in a box that works everywhere**

```
Your Computer (Windows/Mac/Linux):
App runs ✅

Your friend's Computer:
App runs ✅

Production Server:
App runs ✅

Same box, same setup, same behavior everywhere!
```

### What You Need to Know

```
LOCAL DEVELOPMENT          →  DOCKER CONTAINER       →  AKS (Azure Cloud)
┌──────────────────────┐    ┌──────────────────────┐    ┌──────────────────┐
│ Python 3.9           │    │ Python 3.9           │    │ Runs your        │
│ Flask                │    │ Flask                │    │ Docker container │
│ All libraries        │    │ All libraries        │    │ in the cloud     │
│ app.py               │    │ app.py               │    │ (managed by      │
│ Running on :5050     │    │ Running on :5050     │    │  Kubernetes)     │
│ http://localhost:... │    │ Inside a container   │    │                  │
└──────────────────────┘    └──────────────────────┘    └──────────────────┘
```

### Step-by-Step (Junior Dev Guide)

#### Step 1: Create Dockerfile

Create a file named `Dockerfile` in project root:

```dockerfile
# Start with official Python image
FROM python:3.9-slim

# Set working directory inside container
WORKDIR /app

# Copy all project files into container
COPY . /app

# Install Python libraries
RUN pip install --no-cache-dir flask werkzeug pypdf langchain-text-splitters sentence-transformers numpy chromadb anthropic python-dotenv

# Expose port 5050
EXPOSE 5050

# Run the app
CMD ["python3", "app.py"]
```

**What this does:**
- Takes Python 3.9 as base
- Copies your app into container
- Installs all libraries
- Runs your app

#### Step 2: Create .dockerignore

Create a file named `.dockerignore`:

```
.env
uploads/
txt_files/
chunks/
chroma_db/
__pycache__/
*.pyc
.DS_Store
```

**Why?** Don't copy unnecessary files into container (keeps it small!)

#### Step 3: Build Docker Image

```bash
cd /Users/sujeetrai/Desktop/python-mentor/readPDF
docker build -t rag-app:latest .
```

**What it does:**
- Reads your Dockerfile
- Creates an "image" (blueprint) of your app

#### Step 4: Test Locally with Docker

```bash
# Run container locally
docker run -p 5050:5050 \
  -e ANTHROPIC_API_KEY="sk-ant-your-key" \
  rag-app:latest

# Open browser: http://localhost:5050
# App should work! ✅
```

#### Step 5: Push to Azure Container Registry (ACR)

```bash
# Login to ACR
az acr login --name your-registry-name

# Tag image for ACR
docker tag rag-app:latest your-registry-name.azurecr.io/rag-app:latest

# Push to ACR
docker push your-registry-name.azurecr.io/rag-app:latest
```

#### Step 6: Deploy to AKS

Create a file named `deployment.yaml`:

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: rag-app
spec:
  replicas: 2  # Run 2 copies of the app
  selector:
    matchLabels:
      app: rag-app
  template:
    metadata:
      labels:
        app: rag-app
    spec:
      containers:
      - name: rag-app
        image: your-registry-name.azurecr.io/rag-app:latest
        ports:
        - containerPort: 5050
        env:
        - name: ANTHROPIC_API_KEY
          valueFrom:
            secretKeyRef:
              name: api-secret
              key: anthropic-key
---
apiVersion: v1
kind: Service
metadata:
  name: rag-app-service
spec:
  type: LoadBalancer  # Make it accessible from internet
  ports:
  - port: 80
    targetPort: 5050
  selector:
    app: rag-app
```

Deploy to AKS:

```bash
# Create secret for API key
kubectl create secret generic api-secret \
  --from-literal=anthropic-key="sk-ant-your-key"

# Deploy
kubectl apply -f deployment.yaml

# Check status
kubectl get deployments
kubectl get services

# Get public IP
kubectl get service rag-app-service
# Look for EXTERNAL-IP
```

### Understanding the Flow

```
Your Local Computer
    ↓
Docker Image (rag-app:latest)
    ↓
Push to Azure Container Registry (ACR)
    ↓
AKS Pulls from ACR
    ↓
Kubernetes runs 2 copies (replicas) of your app
    ↓
Load balancer distributes traffic
    ↓
Your app accessible at: http://your-external-ip
```

### Key Concepts for Beginners

| Term | Meaning | Example |
|------|---------|---------|
| **Docker Image** | Blueprint of your app | `rag-app:latest` |
| **Container** | Running instance of image | Currently running your app |
| **Registry** | Storage for images | Azure Container Registry (ACR) |
| **Deployment** | "How many copies to run" | 2 replicas = 2 copies |
| **Service** | "How to access your app" | Load balancer on public IP |
| **Pod** | "One running container" | Kubernetes's basic unit |
| **Kubernetes** | "Orchestration system" | Manages all pods, scaling, etc |
| **AKS** | "Kubernetes on Azure" | Microsoft's managed Kubernetes |

### Next Steps

1. Install Docker Desktop: https://www.docker.com/products/docker-desktop
2. Install Azure CLI: https://docs.microsoft.com/en-us/cli/azure/install-azure-cli
3. Install kubectl: https://kubernetes.io/docs/tasks/tools/
4. Create Azure account: https://azure.microsoft.com/
5. Create AKS cluster
6. Follow deployment steps above!

---

## References

- **Flask** (web framework): https://flask.palletsprojects.com/
- **Chroma** (vector DB): https://docs.trychroma.com/
- **LangChain** (text processing): https://python.langchain.com/
- **Sentence Transformers** (embeddings): https://www.sbert.net/
- **RAG Explanation**: https://docs.anthropic.com/en/docs/build-a-rag-chatbot-with-claude
- **Docker**: https://docs.docker.com/
- **Azure AKS**: https://docs.microsoft.com/en-us/azure/aks/
- **Kubernetes**: https://kubernetes.io/docs/

---

**Made for learning. Happy coding! 🚀**
