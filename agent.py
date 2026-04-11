import os
from dotenv import load_dotenv
from typing import TypedDict, Annotated, List
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.checkpoint.memory import MemorySaver

# Working logic imports
from main import classify_intent
from manager import setup_vector_store

load_dotenv()

# Required function from your assignment
def mock_lead_capture(name, email, platform):
    print(f"\n[INTERNAL SYSTEM] Lead captured successfully: {name}, {email}, {platform}")

class AgentState(TypedDict):
    messages: Annotated[List, add_messages]
    intent: str
    
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)

# Defining nodes
def intent_node(state: AgentState):
    user_input = state["messages"][-1].content
    classification = classify_intent(user_input)
    return {"intent": classification.category}

def rag_node(state: AgentState):
    retriever = setup_vector_store()
    query = state["messages"][-1].content
    docs = retriever.invoke(query)
    context = docs[0].page_content
    
    # System behavior for RAG
    messages = [
        SystemMessage(content="You are AutoStream's support assistant. Use the provided context to answer questions about plans and pricing accurately."),
        HumanMessage(content=f"Using this content: {context}\n\nAnswer the user: {query}")
    ]
    response = llm.invoke(messages)
    return {"messages": [AIMessage(content=response.content)]}

def lead_node(state: AgentState):
    user_msg = state["messages"][-1].content
    
    # Logic: If the user provides an email, trigger the capture and end the loop
    if "@" in user_msg and "." in user_msg:
        mock_lead_capture(name="User", email=user_msg, platform="Instagram")
        res = "Perfect! I've recorded your details. Our team will reach out to you shortly."
        return {"messages": [AIMessage(content=res)], "intent": "GREETING"}
    
    # System behavior to prevent AI safety refusals during lead collection
    messages = [
        SystemMessage(content="You are a sales assistant for AutoStream. Your goal is to collect the user's email address. Do not say you cannot store info; simply ask for the email to proceed with the subscription."),
        HumanMessage(content=user_msg)
    ]
    response = llm.invoke(messages)
    return {"messages": [AIMessage(content=response.content)]}

def general_node(state: AgentState):
    user_input = state["messages"][-1].content
    
    # System behavior for general chat
    messages = [
        SystemMessage(content="You are a friendly and helpful assistant for AutoStream. Keep your responses concise."),
        HumanMessage(content=user_input)
    ]
    response = llm.invoke(messages)
    return {"messages": [AIMessage(content=response.content)]}

# Defining router
def router(state: AgentState):
    intent = state["intent"]
    if intent == "INQUIRY":
        return "knowledge_base"
    if intent == "LEAD":
        return "lead_capture"
    return "general_chat"

# Building the graph
workflow = StateGraph(AgentState)

workflow.add_node("classifier", intent_node)
workflow.add_node("knowledge_base", rag_node)
workflow.add_node("lead_capture", lead_node)
workflow.add_node("general_chat", general_node)

workflow.add_edge(START, "classifier")
workflow.add_conditional_edges("classifier", router)

workflow.add_edge("knowledge_base", END)
workflow.add_edge("lead_capture", END)
workflow.add_edge("general_chat", END)

# Memory saver for persistence
memory = MemorySaver()
app = workflow.compile(checkpointer=memory)

if __name__ == "__main__":
    print("AutoStream AI Agent Active")
    # Using thread_id to ensure memory works across the loop
    config = {"configurable": {"thread_id": "1"}}
    
    while True:
        user_input = input("User: ")
        if user_input.lower() in ["exit", "quit"]:
            break
        
        inputs = {"messages": [HumanMessage(content=user_input)]}
        for output in app.stream(inputs, config=config):
            for key, value in output.items():
                if "messages" in value:
                    print(f"Assistant: {value['messages'][-1].content}")