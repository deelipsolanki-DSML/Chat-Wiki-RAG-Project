from FetchWiki import fetch_wikipedia_article
from VectorStore import chunk, embed_store
from DocRetrieval import qeury_retriever
from LLMCall import my_prompt, call_LLM
from Process import clean_content

import streamlit as st
import logging

# set log configuration once in main.py
logger = logging.getLogger("my_app")
logger.setLevel(logging.INFO)
logger.propagate = False

if not logger.handlers:
    file_handler = logging.FileHandler(
        "logs/app.log",
        encoding="utf-8"
    )

    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

# --------------------------------------------------
# Page Configuration
# --------------------------------------------------

st.set_page_config(
    page_title="Chat Wiki",
    page_icon="📚",
    layout="centered"
)

# --------------------------------------------------
# Session State Initialization
# --------------------------------------------------

if "vectorstore" not in st.session_state:
    st.session_state.vectorstore = None

if "wiki_url" not in st.session_state:
    st.session_state.wiki_url = ""

if "index_ready" not in st.session_state:
    st.session_state.index_ready = False

if "answer" not in st.session_state:
    st.session_state.answer = None


# --------------------------------------------------
# RAG Functions (Replace with your actual logic)
# --------------------------------------------------

def create_vector_database(url):
    """
    Fetch Wikipedia article, split documents,
    generate embeddings and create vector database.

    Return your vectorstore object here.
    """

    # Add your Wikipedia loading and
    # vector database creation logic here.
    fetch_wikipedia_article(url)
    clean_content() # clean the fetched text 
    vs = embed_store()

    return vs


def get_google_answer(query, vectorstore):
    """
    Retrieve relevant documents and generate
    an answer using your LLM.
    """

    #Add your RAG chain here.
    relevant_docs = qeury_retriever(query=query, database=vectorstore, topn_result=4)
    context = "\n\n".join([doc.page_content for doc, _ in relevant_docs])

    prompt = my_prompt(context = context, query=query)
    answer = call_LLM(prompt=prompt, model_provider = "google")
    answer = "".join(
                block["text"]
                for block in answer.content  # google responds in blocks, not as a single string
                if block["type"] == "text"
                )

    return (
        f"**AI Answer:**\n\n{answer}\n\n"
        f"---\n\n"
        f"**Context:**\n\n{context}"
    )

def get_ollama_answer(query, vectorstore):
    """
    Retrieve relevant documents and generate
    an answer using your LLM.
    """

    #Add your RAG chain here.
    relevant_docs = qeury_retriever(query=query, database=vectorstore, topn_result=4)
    context = "\n\n".join([doc.page_content for doc, _ in relevant_docs])

    prompt = my_prompt(context = context, query=query)
    answer = call_LLM(prompt=prompt, model_provider = "ollama")

    return (
        f"**AI Answer:**\n\n{answer.content}\n\n"
        f"---\n\n"
        f"**Context:**\n\n{context}"
    )


# --------------------------------------------------
# Custom CSS
# --------------------------------------------------

st.markdown("""
<style>

.main-title {
    text-align: center;
    font-size: 42px;
    font-weight: 700;
    margin-bottom: 5px;
}

.subtitle {
    text-align: center;
    color: #888888;
    font-size: 16px;
    margin-bottom: 30px;
}

.section-title {
    font-size: 21px;
    font-weight: 600;
    margin-bottom: 12px;
}

div.stButton > button {
    width: 100%;
    border-radius: 8px;
    height: 43px;
    font-weight: 600;
}

div[data-testid="stTextInput"] input {
    border-radius: 8px;
}

.answer-box {
    padding: 20px;
    border-radius: 10px;
    border: 1px solid rgba(128,128,128,0.3);
    margin-top: 15px;
}

</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# Application Header
# --------------------------------------------------

st.markdown(
    '<div class="main-title">📚 Chat Wiki</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">Get answers from a wikipedia article</div>',
    unsafe_allow_html=True
)

st.divider()

st.write("")


# --------------------------------------------------
# Wikipedia URL Section
# --------------------------------------------------

st.markdown(
    '<div class="section-title">🔗 Wikipedia Article</div>',
    unsafe_allow_html=True
)

# Show current article status
if st.session_state.index_ready:

    st.success("Vector database is ready, you can now ask your question in the below section")

    st.caption(f"Current source: {st.session_state.wiki_url}")
    st.caption(f"Total documents: {st.session_state.vectorstore._collection.count()}")

    if st.button("✏️ Change URL"):  #to change URL
        st.session_state.vectorstore = None
        st.session_state.wiki_url = ""
        st.session_state.index_ready = False
        st.session_state.answer = None
        st.rerun()

else:

    with st.form("wiki_form"):

        wiki_url = st.text_input(
            "Enter Wikipedia URL",
            placeholder="https://en.wikipedia.org/wiki/Artificial_intelligence"
        )

        submit_url = st.form_submit_button(
            "Submit link",
            type="primary"
        )

    if submit_url:

        if not wiki_url.strip():
            st.warning("Please enter a Wikipedia URL.")

        elif "wikipedia.org/wiki/" not in wiki_url:  #verify its a wikipedia URL
            st.error("Please enter a valid Wikipedia article URL.")

        else:

            try:
                with st.spinner("Fetching article and creating vector database (this will take a minute)"):
                    #your code to create vector db
                    vectorstore = create_vector_database(wiki_url)

                st.session_state.vectorstore = vectorstore
                st.session_state.wiki_url = wiki_url
                st.session_state.index_ready = True
                st.session_state.answer = None

                st.rerun()

            except Exception as e:
                st.error(f"Something went wrong: {e}")


# --------------------------------------------------
# Query Section
# --------------------------------------------------

st.divider()
st.write("")

st.markdown(
    '<div class="section-title">💬 Ask a Question</div>',
    unsafe_allow_html=True
)

if st.session_state.index_ready:

    with st.form("query_form"):

        query = st.text_input(
            "Your Query",
            placeholder="Ask anything about this Wikipedia article..."
        )

        submit_query = st.form_submit_button(
            "Ask",
            type="primary"
        )

    if submit_query:

        if not query.strip():
            st.warning("Please enter a question.")

        else:

            with st.spinner("generating answer..."):

                st.session_state.answer = get_ollama_answer(
                    query,
                    st.session_state.vectorstore
                )

    # Display answer
    if st.session_state.answer:

        st.markdown("#### 📝 Answer")

        with st.container(border=True):
            st.markdown(
                st.session_state.answer
            )

else:
    st.info(
        "Please submit a Wikipedia article URL first "
        "to initialize the knowledge base."
    )


# --------------------------------------------------
# Footer
# --------------------------------------------------

st.write("")
st.divider()

st.caption(
    "Chat Wiki | Powered by Retrieval Augmented Generation (RAG)"
)
