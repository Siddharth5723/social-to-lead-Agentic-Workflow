# # import json
# # from langchain_community.vectorstores import FAISS
# # from langchain_google_genai import GoogleGenerativeAIEmbeddings
# # from langchain_core.documents import Document
# # from dotenv import load_dotenv

# # load_dotenv() 

# # def setup_vector_store():
# #     with open("Data\stream_info.json", "r") as f:
# #         data = json.load(f)
        
# #     content = f"pricing: {json.dumps(data['pricing'])}. Policies: {json.dumps(data['policies'])}"
# #     doc = Document(page_content=content, metadata={"source": "local_kb"})
    
# #     embeddings = GoogleGenerativeAIEmbeddings(model="models/text-embedding-004")
    
# #     setup_vector_storevector_store = FAISS.from_documents([doc], embeddings)
# #     return setup_vector_storevector_store.as_retriever()



# # if __name__ == "__main__":
# #     retriever = setup_vector_store()
# #     results = retriever.invoke("How much is the Pro plan?")
# #     print(results[0].page_content)


# import json
# import os
# from dotenv import load_dotenv
# from langchain_community.vectorstores import FAISS
# from langchain_google_genai import GoogleGenerativeAIEmbeddings
# from langchain_core.documents import Document

# load_dotenv()

# def setup_vector_store():
#     file_path = os.path.join("Data", "stream_info.json")
    
#     with open(file_path, "r") as f:
#         data = json.load(f)
        
#     content = f"pricing: {json.dumps(data['pricing'])}. Policies: {json.dumps(data['policies'])}"
#     doc = Document(page_content=content, metadata={"source": "local_kb"})
    
#     embeddings = GoogleGenerativeAIEmbeddings(
#         model="models/text-embedding-004",
#         task_type="retrieval_document"
#     )
    
#     vector_store = FAISS.from_documents([doc], embeddings)
    
#     return vector_store.as_retriever()

# if __name__ == "__main__":
#     try:
#         retriever = setup_vector_store()
#         results = retriever.invoke("How much is the Pro plan?")
#         print(results[0].page_content)
#     except Exception as e:
#         print(f"Error: {e}")

import json
import os
from dotenv import load_dotenv
from langchain_community.vectorstores import FAISS
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_core.documents import Document

load_dotenv()

def setup_vector_store():
    file_path = os.path.join("Data", "stream_info.json")
    
    with open(file_path, "r") as f:
        data = json.load(f)
        
    content = f"pricing: {json.dumps(data['pricing'])}. Policies: {json.dumps(data['policies'])}"
    doc = Document(page_content=content, metadata={"source": "local_kb"})
    
    # 2026 Stable Model: gemini-embedding-001
    embeddings = GoogleGenerativeAIEmbeddings(
        model="models/gemini-embedding-001",
        task_type="retrieval_document",
        output_dimensionality=768
    )
    
    vector_store = FAISS.from_documents([doc], embeddings)
    
    return vector_store.as_retriever()

if __name__ == "__main__":
    try:
        retriever = setup_vector_store()
        results = retriever.invoke("How much is the Pro plan?")
        print(results[0].page_content)
    except Exception as e:
        print(f"Error: {e}")