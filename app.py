import streamlit as st
import os
from langchain_openai import ChatOpenAI
from langchain.agents import create_openai_functions_agent, AgentExecutor
from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

st.set_page_config(page_title="My Agentic AI", page_icon="🚀")
st.title("My Proactive AI Agent 🚀")

# Sidebar for your "Secret Keys"
with st.sidebar:
    st.header("Setup")
    openai_key = st.text_input("OpenAI API Key", type="password")
    tavily_key = st.text_input("Tavily API Key", type="password")
    st.info("Get keys at platform.openai.com and app.tavily.com")

if openai_key and tavily_key:
    os.environ["OPENAI_API_KEY"] = openai_key
    os.environ["TAVILY_API_KEY"] = tavily_key

    # 1. Setup the "Brain" and "Eyes"
    llm = ChatOpenAI(model="gpt-4o", temperature=0)
    tools = [TavilySearchResults(k=5)]

    # 2. YOUR PROACTIVE INSTRUCTIONS
    system_message = """You are a Proactive Expert Assistant. 
    When a user asks for something (like a trip or a product):
    1. Use your search tool to find REAL-TIME deals (e.g., '50% off', 'budget').
    2. Be specific: find high-quality options near the requested location.
    3. Suggest local tips (food, transport) that save money.
    4. Always provide direct booking or purchase links.
    5. End with: 'do you need anything else??'"""

    prompt = ChatPromptTemplate.from_messages([
        ("system", system_message),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad"),
    ])

    # 3. Build the Agent
    agent = create_openai_functions_agent(llm, tools, prompt)
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True, handle_parsing_errors=True)

    # 4. Chat logic
    if "messages" not in st.session_state:
        st.session_state.messages = []

    for msg in st.session_state.messages:
        st.chat_message(msg["role"]).write(msg["content"])

    if user_input := st.chat_input("Ask me about Bali, shopping, or anything!"):
        st.session_state.messages.append({"role": "user", "content": user_input})
        st.chat_message("user").write(user_input)

        with st.chat_message("assistant"):
            history = [{"role": m["role"], "content": m["content"]} for m in st.session_state.messages[:-1]]
            response = agent_executor.invoke({"input": user_input, "chat_history": history})
            st.write(response["output"])
            st.session_state.messages.append({"role": "assistant", "content": response["output"]})
else:
    st.warning("Please enter your API keys in the sidebar to start!")
  
