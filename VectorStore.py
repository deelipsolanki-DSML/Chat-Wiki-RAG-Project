from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document 
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
import logging

#this logger inherit the root logger's configuration, which we configured in main.py.
logger = logging.getLogger("my_app.VectorStore")

def chunk(path="knowledge_base/scraped_content.txt"):

    logger.info(f"Starting document chunking. Reading file: {path}")

    try:
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()

        logger.info(f"File read successfully. Total characters: {len(content)}")

        # Chunking
        docs = []
        x = 0

        for i in content.split("\n\n"):
            if i.strip():  # Skip empty paragraphs
                x += 1
                docs.append(
                    Document(
                        page_content=i,
                        metadata={'para_id': x}
                    )
                )

        logger.info(f"Chunking completed successfully. Total documents: {len(docs)}")

        return docs

    except Exception:
        logger.exception(f"Document chunking failed for file: {path}")
        raise

def embed_store(embedding_model="sentence-transformers/all-MiniLM-L6-v2"):

    try:
        # Initializing embedding model
        logger.info("Initializing embedding model")
        emb_model = HuggingFaceEmbeddings(
            model_name=embedding_model,
            model_kwargs={"local_files_only": True}
        )
        logger.info("Embedding model loaded successfully")

        # Initializing vector database
        logger.info("Initializing Chroma vector database")
        vs = Chroma(
            collection_name="wiki_article",
            persist_directory=r"knowledge_base/vector_db",
            embedding_function=emb_model
        )
        logger.info(
            f"Vector database initialized. Collection: {vs._collection.name}"
        )

        # Delete existing documents
        existing_count = vs._collection.count()

        if existing_count > 0:

            logger.info(
                f"Found {existing_count} existing documents. Deleting them."
            )

            existing_ids = vs.get()["ids"]
            vs.delete(ids=existing_ids)

            remaining_count = vs._collection.count()

            logger.info(
                f"Deletion completed. Remaining documents: {remaining_count}"
            )

        # Chunking
        docs = chunk()

        # Adding documents
        logger.info("Adding documents to Chroma vector database")
        vs.add_documents(docs)
        logger.info(f"Documents added successfully | total documents in databse: {vs._collection.count()}")

        return vs

    except Exception:
        logger.exception("Embedding and vector database initialization failed")
        raise