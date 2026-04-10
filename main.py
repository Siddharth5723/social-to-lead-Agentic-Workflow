import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field
from manager import setup_vector_store

load_dotenv()

#defining logic categories
class Intent(BaseModel):
    category: str = Field(description="One of: 'GREETING', 'INQUIRY','LEAD', 'OTHER'")
    
def classify_intent(user_input):
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0)
    structured_llm = llm.with_structured_output(Intent)
    
    prompt = ChatPromptTemplate.from_template(
        "you are an AI assitant for AutoStream. Classify the following user message: '{input}'\n"
        "GREETING: Casual hello/hi.\n"
        "INQUIRY : Asking about prices, plans, or features.\n"
        "LEAD: Expressing intent to buy, sign up, or 'talk to sales'.\n"
        "OTHER: Anything else unrelated."
    )
    
    chain = prompt | structured_llm
    return chain.invoke({"input": user_input})

if __name__ == "__main__":
    test_input = "i want to subscribe to the Pro plan"
    intent = classify_intent(test_input)
    print(f"Detected Intent: {intent.category}")