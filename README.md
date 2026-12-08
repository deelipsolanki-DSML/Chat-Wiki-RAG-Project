# 📚 Chat Wiki

A Retrieval-Augmented Generation (RAG) app that answers questions about any Wikipedia article.

Paste a Wikipedia URL, and the app scrapes the article, builds a local vector database from it, and lets you ask questions that are answered strictly from the article's content.

## Features

- 🔗 **Any Wikipedia article** just paste the URL
- 🕸️ **Headless scraping** with Selenium + BeautifulSoup
- 🧹 **Text cleaning** to strip citations and bracketed noise
- 🧩 **Paragraph-level chunking**
- 🗄️ **Local vector store** ChromaDB persisted to disk
- 🔍 **Similarity search** top-k paragraphs
- 🤖 **Pluggable LLM** – Ollama (local) or Google Gemini (API)
- 💬 **Streamlit UI**

## How It Works

1. **Fetch** – Selenium opens the Wikipedia URL, waits for the page, and BeautifulSoup extracts the paragraph text (`FetchWiki.py`)
2. **Clean** – Regex removes `[citation]` / `(parenthetical)` noise (`Process.py`)
3. **Chunk & Embed** – Paragraphs are converted to documents and embedded with `sentence-transformers/all-MiniLM-L6-v2`, then stored in ChromaDB (`VectorStore.py`)
4. **Retrieve** – The question is embedded and the top-k most similar paragraphs are fetched (`DocRetrieval.py`)
5. **Generate** – The retrieved context + question go into a prompt sent to the LLM, which answers only from the context (`LLMCall.py`)
6. **Serve** – Streamlit drives the whole flow (`main.py`)

## 📁 Project Structure

```
.
├── main.py            # Streamlit UI and RAG pipeline
├── FetchWiki.py       # Selenium scraping of Wikipedia articles
├── Process.py         # Text cleaning
├── VectorStore.py     # Chunking, embeddings, ChromaDB storage
├── DocRetrieval.py    # Similarity search retrieval
├── LLMCall.py         # Prompt template + Ollama / Gemini calls
├── knowledge_base/    # Scraped text and persisted vector DB
└── logs/              # Application logs
```

## 🛠️ Tech Stack

- **UI:** Streamlit
- **Scraping:** Selenium, webdriver-manager, BeautifulSoup
- **RAG:** LangChain (text splitters, prompts, Chroma, HuggingFace embeddings)
- **Vector DB:** ChromaDB
- **Embeddings:** `sentence-transformers/all-MiniLM-L6-v2`
- **LLMs:** Ollama (`qwen3.5:2b`) or Google Gemini

## ✅ Prerequisites

- Python 3.10+
- Google Chrome driver installed (for Selenium)
- [Ollama](https://ollama.com/) running locally with the model pulled:
  ```bash
  ollama pull qwen3.5:2b
  ```
- *(Optional, for Gemini)* a Google AI API key

## 🚀 Installation

```bash
git clone https://github.com/deelipsolanki-DSML/Chat-Wiki-RAG-Project.git
cd "RAG project (Ask Wiki)"
pip install -r requirements.txt
```

## ⚙️ Configuration

The app reads API keys from environment variables:

| Variable | Used for |
|---|---|
| `gemini_api_key` | Google Gemini API access |

```bash
# Windows (PowerShell)
$env:gemini_api_key = "your-api-key-here"

# macOS / Linux
export gemini_api_key="your-api-key-here"
```

Make sure the `logs/` and `knowledge_base/` folders exist before running.

## ▶️ Usage

```bash
streamlit run main.py
```

1. Paste a Wikipedia URL (e.g. `https://en.wikipedia.org/wiki/Artificial_intelligence`)
2. Click **Submit link** and wait while the article is scraped and indexed
3. Ask question related to information in article
4. View the AI answer along with the retrieved context

## 📝 Notes

- The first run downloads the embedding model (if not cached locally) and the Chrome webdriver.
- Only paragraphs are indexed – tables, infoboxes and images are skipped.
- Each new URL rebuilds the vector collection, replacing the previous article's documents.
