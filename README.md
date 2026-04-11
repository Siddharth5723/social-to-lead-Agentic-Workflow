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

![image alt](https://github.com/Siddharth5723/social-to-lead-Agentic-Workflow/blob/a2e8f1fb2b2e2d4f7f854efbc864fda19d54db43/shapes%20at%2026-04-12%2001.07.59.png)


5. WhatsApp Deployment:
   
To deploy this agent on WhatsApp, I would use the Meta Graph API or Twilio Messaging API combined with a Webhook architecture:

Webhook Endpoint: I would develop a FastAPI/Flask server that exposes a POST endpoint (e.g., /webhook).

Verification: Register this endpoint with Meta’s developer portal to handle the initial challenge-response verification.

Handling Inbound Messages: When a user sends a WhatsApp message, Meta sends a JSON payload to our webhook. I would extract that From (phone number) and the Body (text).

Session Mapping: The user's phone number would act as the thread_id in LangGraph. This ensures that every time the same person messages, the agent retrieves their specific conversation history from the checkpointer.

Outbound Response: Once the LangGraph app processes the message, the resulting text would be sent back to the user using an HTTP POST request to the WhatsApp API.
