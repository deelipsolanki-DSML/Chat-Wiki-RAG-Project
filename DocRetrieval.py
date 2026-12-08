import logging

#this logger inherit the root logger's configuration, which we configured in main.py.
logger = logging.getLogger("my_app.DocRetrieval")

def qeury_retriever(query, database, topn_result = 5):

    logger.info(f"Fething relevant documents for query: {query}")
    docs = database.similarity_search_with_score(query=query, k=topn_result) # 5 most similar documents
    logger.info(f"total docs fetched: {len(docs)}")
    
    return docs