from langchain_core.prompts import PromptTemplate
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_ollama import ChatOllama
from langchain_google_genai import ChatGoogleGenerativeAI
import os
import logging

#this logger inherit the root logger's configuration, which we configured in main.py.
logger = logging.getLogger("my_app.LLMCall")

api_key = ""

def my_prompt(context, query):

    logger.info("creating the prompt")
    tempelate = ChatPromptTemplate.from_messages([
        ("system", """
You are an excellent RAG assitant, who can answer the question based on the given context only.
If you don't find relevant answer to the question from the given context, then just say "Could not find the relevant answer in given context".

context:\n{context}"""),

        ("human", "{query}")
    ])

    prompt = tempelate.invoke({"context": context, "query": query})
    logger.info("prompt created successfully")

    return prompt

def call_LLM(prompt, model_provider = "ollama"):

    global api_key
    if model_provider == "ollama":
        logger.info("initializing ollama LLM")
        llm = ChatOllama(model="qwen3.5:2b", num_ctx=2048, num_predict=512,
                        temperature=0.8, reasoning=False)

        #prompting the model
        logger.info("prompting ollama LLM")
        answer = llm.invoke(prompt)
        logger.info("response received successfully from ollama")

        return answer


    elif model_provider == "google":
        if not api_key: #fetch api key for the first time
            logger.info("fetching google api key from environment variable")
            api_key = os.environ.get("gemini_api_key")
            logger.info(f"api key: {api_key[:10]}*** fetched")

        logger.info("initializing google LLM")
        llm = ChatGoogleGenerativeAI(model = "gemini-3.5-flash-lite", api_key=api_key)
        try:
            logger.info("prompting google LLM")
            answer = llm.invoke(prompt)
            logger.info("response received successfully from gemini-3.5-flash-lite")

            return answer
        
        except Exception as e:
            logger.exception("Error calling google llm")
        
    else:
        logger.exception("not a valid model name | available models: 'ollama', 'google'")
        raise