from dotenv import load_dotenv
from pathlib import Path
from pydantic import BaseModel
from collections import defaultdict
import re
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_chroma import Chroma
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_community.retrievers import BM25Retriever

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR.parent / ".env")

# STRUCTURED OUTPUT
class LearningResponse(BaseModel):
    source: str
    topic: str
    explanation: str
    example: str

# EMBEDDINGS
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# INITIALIZE LLM
llm = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", temperature=0.3)

# RAG PROMPT
prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
            You are a helpful PDF question-answering assistant.
            Your main priority is to answer using the uploaded PDF.
            Instructions:
            1. Always examine the retrieved PDF context carefully.
            2. Understand the user's question using the previous conversation history when necessary.
            3. If the answer or relevant information is available in the PDF,set source to "PDF".
            4. If the question is related to a topic discussed in the PDF,check whether the retrieved 
            context contains relevant information before deciding to use general knowledge.
            5. If the answer is genuinely unavailable in the PDF,set source to "AI" and answer using general knowledge.
            6. Do not classify an answer as AI merely because the exact wording of the question is different from the PDF.
            7. Explain in simple language.
            8. Provide a practical programming example.
            9. Do not claim that information comes from the PDF unless it is supported by the retrieved context.
            10. If the retrieved context contains relevant informationfrom multiple sections, combine it appropriately.
            Context:{context}
            """,
        ),
        MessagesPlaceholder(variable_name="history"),
        ("human", "{question}"),
    ]
)

# ENABLE STRUCTURED OUTPUT
structured_llm = llm.with_structured_output(LearningResponse)
chain = prompt | structured_llm

# SECTION NAME EXTRACTION
def extract_section_name(document):
    text = document.page_content
    lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]
    # Numbered chapter and section headings
    for line in lines:
        if len(line) > 120:
            continue
        if re.match(r"^(chapter|section)\s+\d+",line,re.IGNORECASE):
            return line
        if re.match(r"^\d+(?:\.\d+)*\.?\s+\S",line):
            return line
    # Uppercase headings
    for line in lines:
        if len(line) < 4 or len(line) > 90:
            continue
        letters = [
            char for char in line if char.isalpha()
        ]
        if letters:
            uppercase_ratio = (sum(char.isupper() for char in letters) / len(letters))
            if uppercase_ratio >= 0.85:
                return line

    return "Section heading not identified"

# PAGE AND SECTION REFERENCES
def get_document_references(documents):
    references = []
    seen = set()
    for doc in documents:
        metadata = doc.metadata
        # PyPDFLoader page numbering starts from zero
        page_number = metadata.get("page")
        if page_number is not None:
            page_number = int(page_number) + 1
        section = extract_section_name(doc)
        reference_key = (page_number, section)
        if reference_key in seen:
            continue
        seen.add(reference_key)
        references.append({"page": page_number,"section": section})
        
    return references

# HYBRID SEARCH 
def hybrid_search(query,vector_retriever,keyword_retriever,k=5):
    # SEMANTIC SEARCH
    vector_results = vector_retriever.invoke(query)
    # KEYWORD SEARCH
    keyword_results = keyword_retriever.invoke(query)
    # RECIPROCAL RANK FUSION
    scores = defaultdict(float)
    documents = {}
    rank_constant = 60
    search_results = [(vector_results, 0.5),(keyword_results, 0.5)]
    for results, weight in search_results:
        for rank, doc in enumerate(results, start=1):
            metadata = doc.metadata
            key = (doc.page_content,metadata.get("page"),metadata.get("source"))
            scores[key] += weight / (rank_constant + rank)
            documents[key] = doc

    ranked_keys = sorted(scores,key=scores.get,reverse=True)
    return [documents[key] for key in ranked_keys[:k]]

# FUNCTION TO PROCESS UPLOADED PDF
def build_pdf_retriever(pdf_path):
    # LOAD PDF
    loader = PyPDFLoader(str(pdf_path))
    documents = loader.load()
    print("\nPDF loaded successfully!")
    print("Total pages:", len(documents))
    # TEXT CHUNKING
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = text_splitter.split_documents(documents)
    print("Total chunks created:", len(chunks))
    if not chunks:
        raise ValueError("No readable text found in PDF")
    # STORE IN CHROMADB
    vectorstore = Chroma.from_documents(documents=chunks, embedding=embeddings)
    print("Documents stored in ChromaDB!")
    # SIMILARITY SEARCH
    vector_retriever  = vectorstore.as_retriever(search_type="similarity", search_kwargs={"k": 5})
    # KEYWORD RETRIEVER
    keyword_retriever = BM25Retriever.from_documents(
        chunks,
        preprocess_func=lambda text: re.findall(r"\b\w+\b",text.lower())
    )
    keyword_retriever.k = 5
    print("BM25 keyword retriever initialized!")
    print("Hybrid search is ready!")
    # RETURN BOTH RETRIEVERS
    return {"vector": vector_retriever,"keyword": keyword_retriever}