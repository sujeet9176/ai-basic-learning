# app.py
# STEP 1-7 of the RAG project: upload PDF, extract text, chunk, embed, store in vector DB, search, and use LLM.
# We use Flask, a lightweight Python web framework.

import os  # "os" lets us work with folders and file paths
import json  # for saving chunks and embeddings as JSON
from datetime import datetime  # used to add a timestamp to saved file names
import numpy as np  # for working with embedding arrays
import signal  # for timeout handling

from flask import Flask, render_template, request  # Flask pieces we need
from werkzeug.utils import secure_filename  # cleans up file names so they are safe to save
from pypdf import PdfReader  # extracts text from PDF files
from langchain_text_splitters import RecursiveCharacterTextSplitter  # splits text into chunks
from sentence_transformers import SentenceTransformer  # converts text to embeddings (vectors)
import chromadb  # vector database (STEP 5)
from anthropic import Anthropic  # Claude API for RAG (STEP 7)
from dotenv import load_dotenv  # loads environment variables from .env file

# Load API key from .env file
load_dotenv()

# Create the Flask application. __name__ tells Flask where to find the "templates" folder.
app = Flask(__name__)

# Folder where uploaded PDFs will be saved.
# os.path.dirname(__file__) = the folder this app.py file lives in.
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")

# Folder where extracted text from PDFs will be saved (STEP 2).
TXT_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "txt_files")

# Folder where text chunks will be saved as JSON (STEP 3).
CHUNKS_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chunks")

# Folder where Chroma vector database will be stored (STEP 5).
CHROMA_DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chroma_db")

# Maximum upload size: 10 MB. Flask automatically rejects anything bigger.
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

# Create the folders if they do not exist yet.
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(TXT_FOLDER, exist_ok=True)
os.makedirs(CHUNKS_FOLDER, exist_ok=True)
os.makedirs(CHROMA_DB_PATH, exist_ok=True)

# STEP 4: Load the embedding model (runs once when app starts)
# This model converts text into 384-dimensional vectors
# 'all-MiniLM-L6-v2' = fast, accurate, and free
# First run will download the model (~50 MB)
print("Loading embedding model... (this takes a few seconds on first run)")
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
print("✓ Embedding model loaded!")

# STEP 5: Initialize Chroma client
# Chroma stores vectors on disk in CHROMA_DB_PATH
# We'll create a new collection for each PDF
print("Initializing Chroma vector database...")
chroma_client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
print("✓ Chroma database ready!")

# STEP 7: Initialize Claude client (Anthropic API)
# Claude will generate intelligent answers based on search results
print("Initializing Claude API client...")
claude_client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
print("✓ Claude API ready!")


def is_pdf(file_storage):
    """Return True if the uploaded file really is a PDF (not just named .pdf)."""
    # Every real PDF file starts with the bytes "%PDF-". We read the first 5 bytes to check.
    header = file_storage.stream.read(5)
    # Move the read position back to the start, otherwise saving later would skip those 5 bytes.
    file_storage.stream.seek(0)
    return header == b"%PDF-"


def extract_text_from_pdf(pdf_path):
    """Extract all text from a PDF file.

    Args:
        pdf_path: Full path to the PDF file

    Returns:
        A tuple: (extracted_text, num_pages, word_count)
        - extracted_text: All text from the PDF as a single string
        - num_pages: How many pages the PDF has
        - word_count: How many words were extracted
    """
    # PdfReader opens the PDF file
    reader = PdfReader(pdf_path)

    # Get the number of pages
    num_pages = len(reader.pages)

    # Loop through each page and extract text
    all_text = ""
    for page_num, page in enumerate(reader.pages):
        # extract_text() gets all text from this page
        page_text = page.extract_text()
        # Add a marker so we know where each page starts
        all_text += f"\n--- Page {page_num + 1} ---\n"
        all_text += page_text

    # Count words: split by whitespace and count the pieces
    word_count = len(all_text.split())

    return all_text, num_pages, word_count


def save_extracted_text(text, pdf_filename):
    """Save extracted text to a .txt file.

    Args:
        text: The extracted text to save
        pdf_filename: Original PDF filename (used to create output filename)

    Returns:
        The filename of the saved text file (without the full path)
    """
    # Remove ".pdf" from the filename
    name_without_extension = pdf_filename.rsplit(".", 1)[0]

    # Create a .txt filename with the same name as the PDF
    # Example: "20261206_120000_notes.pdf" -> "20261206_120000_notes.txt"
    txt_filename = name_without_extension + ".txt"

    # Make sure the txt_files folder exists (safety check)
    os.makedirs(TXT_FOLDER, exist_ok=True)

    # Build the full path where we'll save the text file
    txt_path = os.path.join(TXT_FOLDER, txt_filename)

    # Write the text to the file
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(text)

    return txt_filename


def split_text_into_chunks(text):
    """Split extracted text into smaller chunks (STEP 3).

    Why chunks?
    - Large PDFs have thousands of words
    - We need smaller pieces to create embeddings (vectors)
    - Chunks allow us to search specific parts of the PDF
    - Overlap helps keep context between chunks

    Args:
        text: The full extracted text from the PDF

    Returns:
        A list of text chunks
        Example: ["chunk 1 text...", "chunk 2 text...", ...]
    """
    # RecursiveCharacterTextSplitter is from langchain
    # It splits text smartly by looking for paragraph breaks, sentence ends, etc.
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,          # Each chunk is ~500 characters
        chunk_overlap=50,        # Chunks overlap by 50 characters for context
        separators=["\n\n", "\n", ". ", " ", ""]  # Try to split at these points first
    )

    # split_text() returns a list of text chunks
    chunks = splitter.split_text(text)

    return chunks


def save_chunks(chunks, pdf_filename):
    """Save text chunks to a JSON file for later use (STEP 3).

    Args:
        chunks: List of text chunks
        pdf_filename: Original PDF filename (used to create output filename)

    Returns:
        A tuple: (chunks_filename, num_chunks)
    """
    # Remove ".pdf" from the filename
    name_without_extension = pdf_filename.rsplit(".", 1)[0]

    # Create a .json filename with the same name as the PDF
    # Example: "20261206_120000_notes.pdf" -> "20261206_120000_notes.json"
    chunks_filename = name_without_extension + ".json"

    # Make sure the chunks folder exists (safety check)
    os.makedirs(CHUNKS_FOLDER, exist_ok=True)

    # Build the full path where we'll save the chunks file
    chunks_path = os.path.join(CHUNKS_FOLDER, chunks_filename)

    # Create a dictionary with metadata and chunks
    chunks_data = {
        "filename": pdf_filename,
        "num_chunks": len(chunks),
        "chunks": chunks  # List of text chunks
    }

    # Write the chunks to a JSON file
    with open(chunks_path, "w", encoding="utf-8") as f:
        json.dump(chunks_data, f, indent=2, ensure_ascii=False)

    return chunks_filename, len(chunks)


def create_embeddings(chunks):
    """Convert text chunks into embeddings (vectors) - STEP 4.

    What are embeddings?
    - Text converted to 384 numbers
    - Each number represents one aspect of the text's meaning
    - Similar texts have similar embeddings
    - Later, we search by comparing embeddings

    Args:
        chunks: List of text chunks from split_text_into_chunks()

    Returns:
        A list of embeddings, where each embedding is a list of 384 numbers
        Example: [[0.123, -0.456, ...], [0.100, -0.450, ...], ...]
    """
    # embedding_model.encode() converts text to vectors
    # It runs the neural network that understands language meaning
    embeddings = embedding_model.encode(chunks, show_progress_bar=False)

    # Convert numpy arrays to Python lists (so we can save to JSON)
    embeddings_list = embeddings.tolist()

    return embeddings_list


def save_embeddings(chunks, embeddings, pdf_filename):
    """Save chunks and their embeddings to a JSON file - STEP 4.

    Why save embeddings?
    - We'll use them in Step 5 to store in vector DB
    - We'll use them in Step 6 to search

    Args:
        chunks: List of text chunks
        embeddings: List of embedding vectors
        pdf_filename: Original PDF filename

    Returns:
        A tuple: (embeddings_filename, num_embeddings)
    """
    # Remove ".pdf" from the filename
    name_without_extension = pdf_filename.rsplit(".", 1)[0]

    # Create a filename for embeddings
    # Example: "20261206_120000_notes.pdf" -> "20261206_120000_notes_embeddings.json"
    embeddings_filename = name_without_extension + "_embeddings.json"

    # Make sure the chunks folder exists (safety check)
    os.makedirs(CHUNKS_FOLDER, exist_ok=True)

    # Build the full path where we'll save the embeddings file
    embeddings_path = os.path.join(CHUNKS_FOLDER, embeddings_filename)

    # Create a dictionary with chunks and their embeddings
    embeddings_data = {
        "filename": pdf_filename,
        "num_chunks": len(chunks),
        "embedding_dimension": 384,  # Each embedding has 384 numbers
        "chunks": chunks,  # Original text chunks
        "embeddings": embeddings  # 384-number vectors for each chunk
    }

    # Write to JSON file
    with open(embeddings_path, "w", encoding="utf-8") as f:
        json.dump(embeddings_data, f, indent=2, ensure_ascii=False)

    return embeddings_filename, len(embeddings)


def store_in_chroma(chunks, embeddings, pdf_filename):
    """Store chunks and embeddings in Chroma vector database - STEP 5.

    Why Chroma?
    - Stores embeddings (vectors) for fast searching
    - Runs locally (no cloud needed)
    - Can search: "find chunks similar to this question"
    - This is the foundation of RAG search

    Args:
        chunks: List of text chunks
        embeddings: List of embedding vectors (384 numbers each)
        pdf_filename: Original PDF filename (used to create collection name)

    Returns:
        A dictionary with info about what was stored
    """
    # Create a unique collection name from the PDF filename
    # Collection = a group of vectors for one PDF
    # Example: "20261206_120000_notes" (remove timestamp and extensions)
    collection_name = pdf_filename.replace(".pdf", "").replace("-", "_").replace(" ", "_")
    # Remove timestamp from start (first 15 chars: "20261206_120000_")
    if len(collection_name) > 15 and collection_name[:8].isdigit():
        collection_name = collection_name[16:]  # Remove timestamp

    # Normalize collection name: lowercase, remove special chars
    collection_name = collection_name.lower().replace(".", "_")

    # Create or get the collection
    # If collection exists, we'll add to it
    # If it doesn't exist, Chroma creates it
    collection = chroma_client.get_or_create_collection(
        name=collection_name,
        metadata={"source": "pdf", "filename": pdf_filename}
    )

    # Prepare data for Chroma
    # Chroma needs: IDs, embeddings, documents (texts), and metadata
    ids = [f"chunk_{i}" for i in range(len(chunks))]  # Unique ID for each chunk
    metadatas = [
        {"source": "pdf", "filename": pdf_filename, "chunk_index": i}
        for i in range(len(chunks))
    ]  # Metadata about each chunk

    # Add embeddings and chunks to Chroma
    # This stores the vectors and their associated text
    collection.add(
        ids=ids,
        embeddings=embeddings,
        documents=chunks,
        metadatas=metadatas
    )

    # Return info about what was stored
    return {
        "collection_name": collection_name,
        "num_vectors": len(embeddings),
        "chunks_stored": len(chunks)
    }


def search_in_chroma(query_text, collection_name, num_results=3):
    """Search Chroma for chunks similar to a query - STEP 6.

    How it works:
    1. Convert query_text to embedding (using same model as chunks)
    2. Search Chroma: find vectors most similar to query vector
    3. Return top chunks with similarity scores

    Args:
        query_text: User's question (e.g., "What is machine learning?")
        collection_name: Name of Chroma collection to search (e.g., "ml_guide")
        num_results: How many chunks to return (default 3)

    Returns:
        A list of dictionaries with:
        - chunk: The text of the chunk
        - distance: How similar (0-1, lower = more similar)
        - metadata: Info about the chunk (source, index, etc.)
    """
    try:
        # Get the collection to search
        collection = chroma_client.get_collection(name=collection_name)
    except Exception as e:
        # Collection doesn't exist
        return {
            "error": f"Collection '{collection_name}' not found",
            "message": "No PDFs uploaded for this collection yet",
            "results": []
        }

    # Convert the query to an embedding (same model, same 384 dimensions)
    query_embedding = embedding_model.encode(query_text)

    # Search Chroma: find the most similar chunks
    # distance: 0 = identical, 1 = completely different
    search_results = collection.query(
        query_embeddings=[query_embedding.tolist()],  # Convert to list for Chroma
        n_results=num_results,
        include=["documents", "metadatas", "distances"]
    )

    # Format results for display
    formatted_results = []
    if search_results['documents'] and len(search_results['documents']) > 0:
        for i, doc in enumerate(search_results['documents'][0]):
            # Chroma uses L2 (Euclidean) distance: 0 = identical, higher = more different
            # Convert distance to similarity (0-1 range) using: similarity = 1 / (1 + distance)
            distance = search_results['distances'][0][i]
            similarity = 1 / (1 + distance)  # Ranges from 0 to 1
            similarity_percent = round(similarity * 100, 1)

            formatted_results.append({
                "rank": i + 1,
                "chunk": doc,
                "similarity": similarity_percent,
                "distance": round(search_results['distances'][0][i], 4),
                "metadata": search_results['metadatas'][0][i] if search_results['metadatas'] else {}
            })

    return {
        "query": query_text,
        "collection": collection_name,
        "num_results": len(formatted_results),
        "results": formatted_results
    }


def ask_claude(question, collection_name, num_results=3):
    """Use Claude to answer a question based on PDF chunks - STEP 7 (THE RAG MAGIC!).

    This is the core of RAG:
    1. Search Chroma for relevant chunks
    2. Send chunks + question to Claude
    3. Claude reads chunks and generates intelligent answer

    Args:
        question: User's question (e.g., "What is machine learning?")
        collection_name: Name of Chroma collection to search
        num_results: How many chunks to send to Claude

    Returns:
        A dictionary with:
        - answer: Claude's response based on the chunks
        - chunks: The chunks that were used
        - error: Error message (if any)
    """
    # Step 1: Search for relevant chunks
    search_results = search_in_chroma(question, collection_name, num_results=num_results)

    # Check if search failed
    if "error" in search_results:
        return {
            "error": search_results["error"],
            "answer": None,
            "chunks": []
        }

    # Step 2: Extract chunks from search results
    chunks = [result["chunk"] for result in search_results["results"]]

    # If no chunks found, return error
    if not chunks:
        return {
            "error": f"No relevant chunks found in '{collection_name}'",
            "answer": None,
            "chunks": []
        }

    # Step 3: Create a prompt for Claude
    # The prompt includes the question + relevant chunks
    # Claude uses the chunks to generate an answer
    context = "\n\n".join([
        f"Chunk {i+1}:\n{chunk}"
        for i, chunk in enumerate(chunks)
    ])

    prompt = f"""You are a helpful assistant answering questions based on provided document chunks.

User Question: {question}

Here are the relevant chunks from the documents:

{context}

Based ONLY on the provided chunks above, please answer the user's question.
If the answer is not in the chunks, say "I don't have information about this in the provided documents."
Keep your answer concise and clear."""

    # Step 4: Send to Claude API
    try:
        message = claude_client.messages.create(
            model="claude-opus-5-5",
            max_tokens=1024,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        # Extract the answer from Claude's response
        # claude-opus-5-5 may include ThinkingBlocks, so find the TextBlock
        answer = None
        for block in message.content:
            if hasattr(block, 'text'):
                answer = block.text
                break

        if answer is None:
            raise ValueError("No text response from Claude")

        return {
            "error": None,
            "answer": answer,
            "chunks": chunks,
            "num_chunks_used": len(chunks)
        }

    except Exception as e:
        # If Claude API fails, return error
        return {
            "error": f"Claude API error: {str(e)}",
            "answer": None,
            "chunks": chunks
        }


# @app.route connects a URL to a Python function.
# "/" is the home page. methods=["GET", "POST"]:
#   GET  -> the browser just opens the page (show the form)
#   POST -> the user submitted the form (handle the upload)
@app.route("/", methods=["GET", "POST"])
def upload_pdf():
    message = None  # text to show the user (None = show nothing)
    message_type = None  # "success" or "error", used for coloring the message

    # Only process the upload when the form was submitted.
    if request.method == "POST":
        # request.files holds uploaded files. "pdf_file" must match name="pdf_file" in the HTML form.
        file = request.files.get("pdf_file")

        # 1. No file sent, or user submitted without choosing one (empty file name).
        if file is None or file.filename == "":
            message, message_type = "Please choose a file.", "error"

        # 2. File name must end with .pdf (lower() makes ".PDF" also work).
        elif not file.filename.lower().endswith(".pdf"):
            message, message_type = "Only .pdf files are allowed.", "error"

        # 3. Check the real content of the file.
        elif not is_pdf(file):
            message, message_type = "The file is not a valid PDF.", "error"

        # 4. All checks passed: save the file.
        else:
            # secure_filename removes dangerous parts like "../" and odd characters.
            safe_name = secure_filename(file.filename)
            # Add a timestamp so two files with the same name don't overwrite each other.
            # Example: 20261129_105012_notes.pdf
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            new_name = f"{timestamp}_{safe_name}"
            # Build the full path: .../uploads/20261129_105012_notes.pdf
            save_path = os.path.join(UPLOAD_FOLDER, new_name)

            # Make sure the uploads folder exists (safety check before saving)
            os.makedirs(UPLOAD_FOLDER, exist_ok=True)

            # Write the uploaded file to disk.
            file.save(save_path)

            # STEP 2: Extract text from the uploaded PDF
            try:
                extracted_text, num_pages, word_count = extract_text_from_pdf(save_path)
                txt_filename = save_extracted_text(extracted_text, new_name)

                # STEP 3: Split text into chunks for RAG
                chunks = split_text_into_chunks(extracted_text)
                chunks_filename, num_chunks = save_chunks(chunks, new_name)

                # STEP 4: Create embeddings (convert chunks to 384-number vectors)
                embeddings = create_embeddings(chunks)
                embeddings_filename, num_embeddings = save_embeddings(chunks, embeddings, new_name)

                # STEP 5: Store embeddings in Chroma vector database
                chroma_info = store_in_chroma(chunks, embeddings, new_name)

                # Success message now includes all processing steps
                message = (
                    f"Upload successful! Extracted {word_count} words from {num_pages} pages "
                    f"into {num_chunks} chunks with {num_embeddings} embeddings. "
                    f"Stored in Chroma collection: '{chroma_info['collection_name']}'. "
                    f"Files: {new_name}, {txt_filename}, {chunks_filename}, {embeddings_filename}"
                )
                message_type = "success"
            except Exception as e:
                # If extraction/chunking fails, still count it as uploaded (PDF is saved)
                # but let the user know what didn't work
                message = (
                    f"File uploaded as {new_name}, but processing failed: {str(e)}"
                )
                message_type = "error"

    # render_template fills templates/index.html with our variables and returns the HTML page.
    return render_template("index.html", message=message, message_type=message_type)


# STEP 6: Search route - User searches for chunks similar to their question
@app.route("/search", methods=["GET", "POST"])
def search():
    """Search for chunks similar to a user's query - STEP 6."""
    search_results = None
    error_message = None
    query_text = ""
    collection_name = ""

    # Only process when the user submits the search form
    if request.method == "POST":
        query_text = request.form.get("query", "").strip()
        collection_name = request.form.get("collection", "").strip()

        # Validate inputs
        if not query_text:
            error_message = "Please enter a search query."
        elif not collection_name:
            error_message = "Please select a collection to search."
        else:
            # Perform the search
            search_results = search_in_chroma(query_text, collection_name, num_results=3)

    # Get list of available collections (so user can choose which PDF to search)
    available_collections = []
    try:
        collections = chroma_client.list_collections()
        available_collections = [col.name for col in collections]
    except Exception as e:
        available_collections = []

    return render_template(
        "search.html",
        search_results=search_results,
        error_message=error_message,
        query_text=query_text,
        collection_name=collection_name,
        available_collections=available_collections
    )


# STEP 7: Ask Claude route - User asks a question, Claude answers based on PDFs
@app.route("/ask", methods=["GET", "POST"])
def ask():
    """Ask Claude a question about the uploaded PDFs - STEP 7."""
    claude_response = None
    error_message = None
    question_text = ""
    collection_name = ""

    # Only process when the user submits the question form
    if request.method == "POST":
        question_text = request.form.get("question", "").strip()
        collection_name = request.form.get("collection", "").strip()

        # Validate inputs
        if not question_text:
            error_message = "Please enter a question."
        elif not collection_name:
            error_message = "Please select a collection (PDF) to ask about."
        else:
            # Get Claude's answer based on PDF chunks
            claude_response = ask_claude(question_text, collection_name, num_results=3)

    # Get list of available collections (so user can choose which PDF)
    available_collections = []
    try:
        collections = chroma_client.list_collections()
        available_collections = [col.name for col in collections]
    except Exception as e:
        available_collections = []

    return render_template(
        "ask.html",
        claude_response=claude_response,
        error_message=error_message,
        question_text=question_text,
        collection_name=collection_name,
        available_collections=available_collections
    )


# Flask calls this automatically when a file is bigger than MAX_CONTENT_LENGTH (HTTP error 413).
@app.errorhandler(413)
def file_too_large(error):
    # Show the same page with an error message. 413 is returned as the HTTP status code.
    return render_template("index.html", message="File is larger than 10 MB.", message_type="error"), 413


# This block runs only when you start the file directly: python3 app.py
if __name__ == "__main__":
    # debug=True: auto-reload when you edit code, and show detailed errors. Use only while learning/developing.
    app.run(debug=True, port=5050)
