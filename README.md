# social-to-lead-Agentic-Workflow
An intelligent, stateful AI assistant designed to handle customer inquiries via RAG and automate lead generation for AutoStream.

How to Run Locally
Clone the Repo:

Bash
git clone https://github.com/Siddharth5723/social-to-lead-Agentic-Workflow.git
cd social-to-lead-Agentic-Workflow
Environment Setup:
Create a .env file in the root directory and add your API key:

Plaintext

GOOGLE_API_KEY=your_gemini_api_key

Install Dependencies:

Bash
pip install -r requirements.txt

Launch the Agent:

Bash
python agent.py


1. Architecture Explanation
For this project, I chose LangGraph because it provides a granular, low-level control over cyclic transitions that are common in customer support. Unlike linear chains, LangGraph allows the agent to move between inquiry handling and lead capture seamlessly based on user intent.

2. State Management:
State is managed using a centralized TypedDict that stores the conversation history (messages) and metadata (intent). I implemented a Persistence Layer using LangGraph’s MemorySaver. This allows the agent to maintain "short-term memory" across a single session via a thread_id. By checkpointing the state after every node execution, the agent can remember previously provided information (like a user's name or specific plan interest), even if the model hits a rate limit or the user asks an unrelated question mid-flow. The RAG pipeline is integrated as a dedicated node, using FAISS for vector retrieval to ensure that the "Knowledge Base" responses are grounded in the provided company data, effectively minimizing hallucinations.

3. Workflow Diagram
The following diagram illustrates the internal state machine of the AutoStream AI Agent, built with LangGraph. It shows how the Core Loop uses the LLM to classify intent, how the Router directs the flow to specialized tools, and how the Persistence Layer maintains context across iterations.
'''mermaid
%%{init: {'theme': 'base', 'themeVariables': { 'primaryColor': '#e1f5fe', 'edgeLabelBackground':'#ffffff', 'tertiaryColor': '#fff'}}}%%
graph TD
    %% Define Nodes
    Start((Start))
    User[User Input]
    
    subgraph "Core Agentic Loop"
        ClassifierNode(intent_node<br/><i>LLM Classifier</i>)
        Router{router<br/><i>Logic Gate</i>}
    end
    
    subgraph "Tool Execution"
        RAGNode(rag_node<br/><i>RAG Pipeline / FAISS</i>)
        LeadNode(lead_node<br/><i>Lead Capture / Info Extraction</i>)
        GeneralNode(general_node<br/><i>General Chat LLM</i>)
    end
    
    EndNode((End))

    %% Define Edges & Flow
    Start --> User
    User -->|'thread_id' config| ClassifierNode
    
    ClassifierNode -->|Updates State<br/>'intent'| Router
    
    %% Routing Logic
    Router -->|'INQUIRY'| RAGNode
    Router -->|'LEAD'| LeadNode
    Router -->|'GENERAL_CHAT'| GeneralNode
    
    %% Tool Output back to user
    RAGNode -->|Updates State<br/>'messages'| EndNode
    LeadNode -->|Updates State<br/>'messages'| EndNode
    GeneralNode -->|Updates State<br/>'messages'| EndNode
    
    %% Persistence Layer
    subgraph "Persistence (Short-Term Memory)"
        Memory Saver[(MemorySaver<br/>Checkpointer)]
    end
    
    ClassifierNode -.->|Reads/Writes<br/>State| MemorySaver
    RAGNode -.->|Writes State| MemorySaver
    LeadNode -.->|Writes State| MemorySaver
    GeneralNode -.->|Writes State| MemorySaver
    
    style Start fill:#4caf50,stroke:#333,stroke-width:2px,color:white
    style EndNode fill:#f44336,stroke:#333,stroke-width:2px,color:white
    style Router fill:#fff9c4,stroke:#333,stroke-width:2px
    style MemorySaver fill:#e1bee7,stroke:#333,stroke-width:2px,stroke-dasharray: 5 5
   '''



5. WhatsApp Deployment
To deploy this agent on WhatsApp, I would use the Meta Graph API or Twilio Messaging API combined with a Webhook architecture:

Webhook Endpoint: I would develop a FastAPI/Flask server that exposes a POST endpoint (e.g., /webhook).

Verification: Register this endpoint with Meta’s developer portal to handle the initial challenge-response verification.

Handling Inbound Messages: When a user sends a WhatsApp message, Meta sends a JSON payload to our webhook. I would extract that From (phone number) and the Body (text).

Session Mapping: The user's phone number would act as the thread_id in LangGraph. This ensures that every time the same person messages, the agent retrieves their specific conversation history from the checkpointer.

Outbound Response: Once the LangGraph app processes the message, the resulting text would be sent back to the user using an HTTP POST request to the WhatsApp API.
