from dotenv import load_dotenv
import os
import streamlit as st
from langchain_google_genai import ChatGoogleGenerativeAI  # For interacting with Google Gemini via LangChain
from langgraph.prebuilt import create_react_agent  # For creating a ReAct agent
from langchain_core.messages import HumanMessage, AIMessage  # For message formatting
from langchain_core.tools import tool  # For creating tools

load_dotenv()

# Import our database
from database import text_to_sql, init_database, get_database_info

# --- 1. Page Configuration and Title ---

# Set the title and a caption for the web page
st.title("Perpustakaan Digital")
st.caption("A chatbot that can answer questions about library data")

result = init_database()
print(result)
google_api_key = os.getenv("API_KEY")
messages = []

@tool
def execute_sql(sql_query: str):
    """
    Execute a SQL query against the library database.
    
    Args:
        sql_query: The SQL query to execute. Must be a valid SQL query string.
              For example: "SELECT * FROM anggota", "SELECT b.id_buku, b.judul, COUNT(p.id_buku) AS jumlah_dipinjam FROM buku b JOIN peminjaman p ON b.id_buku = p.id_buku GROUP BY b.id_buku, b.judul ORDER BY jumlah_dipinjam DESC LIMIT 5;", etc.
    """
    result = text_to_sql(sql_query)
    formatted_result = f"```sql\n{sql_query}\n```\n\nQuery Results:\n{result}"
    return formatted_result

@tool
def get_schema_info():
    """
    Get information about the database schema and sample data to help with query construction.
    This tool returns the schema of all tables and sample data (first 3 rows) from each table.
    Use this tool before writing SQL queries to understand the database structure.
    """
    return get_database_info()

if ("agent" not in st.session_state):
    try:
        llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=google_api_key,
            temperature=0.2  # Lower temperature for more deterministic responses
        )
        
        st.session_state.agent = create_react_agent(
            model=llm,
            tools=[get_schema_info, execute_sql],
            prompt="""You are a helpful assistant that can answer questions about library data using SQL.
            
            IMPORTANT: When a user asks a question about library data, follow these steps:
            1. FIRST, use the get_schema_info tool to understand the database structure and see sample data
            2. THEN, write a SQL query based on the user's question and the database schema
            3. Execute the SQL query using the execute_sql tool
            4. Explain the results in a clear and concise way
            
            When writing SQL queries:
            - Use proper SQL syntax for SQLite
            - Use appropriate JOINs when querying across multiple tables
            - Use aliases for table names in complex queries (e.g., 'customers AS c')
            - Use aggregation functions (COUNT, SUM, AVG, etc.) when appropriate
            - Format the SQL query to be readable
            
            If you encounter any errors:
            - Explain what went wrong
            - Fix the SQL query and try again
            
            Remember: You must generate the SQL query yourself based on the user's question and the database schema.
            Do not ask the user to provide SQL queries.
            """
        )
        
        st.session_state.pop("messages", None)
    except Exception as e:
        st.error(f"Invalid API Key or configuration error: {e}")
        st.stop()

# --- 4. Chat History Management ---
if "messages" not in st.session_state:
    st.session_state.messages = []

# --- 5. Display Past Messages ---
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# --- 6. Handle User Input and Agent Communication ---
prompt = st.chat_input("Ask a question about the library data...")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    
    try:
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "assistant":
                messages.append(AIMessage(content=msg["content"]))
        
        with st.spinner("Thinking..."):
            response = st.session_state.agent.invoke({"messages": messages})
            if "messages" in response and len(response["messages"]) > 0:
                answer = response["messages"][-1].content
                print(response["messages"])
            else:
                answer = "I'm sorry, I couldn't generate a response."

    except Exception as e:
        answer = f"An error occurred: {e}"

    with st.chat_message("assistant"):
        st.markdown(answer)
    
    st.session_state.messages.append({"role": "assistant", "content": answer})