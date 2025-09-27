import streamlit as st
import pyodbc as po
import google.generativeai as genai

# Configure Google Gemini API Key using Streamlit secrets
genai.configure(api_key=st.secrets["GOOGLE_API_KEY"])

# Function to get Gemini response
def get_gemini_response(question, prompt):
    model = genai.GenerativeModel('models/gemini-2.5-pro')  
    response = model.generate_content([prompt[0], question])
    return response.text

# Function to read SQL query using Streamlit secrets
def read_sql_query(query):
    server = st.secrets["HOST"]
    database = st.secrets["DATABASE"]
    trusted_connection = st.secrets["TRUSTED_CONNECTION"]

    try:
        cnxn = po.connect(
            f'DRIVER={{ODBC Driver 17 for SQL Server}};'
            f'SERVER={server};DATABASE={database};Trusted_Connection={trusted_connection};'
        )
        st.success(f"Connected to the database {database} successfully!")
        cursor = cnxn.cursor()
        cursor.execute(query)
        rows = cursor.fetchall()
        cursor.close()
        cnxn.close()
        return rows
    except Exception as e:
        st.error(f"Failed to connect or execute query: {e}")
        return []

# Prompt for Gemini
prompt = [
    """
    You are an expert in converting English questions to SQL queries!
    The database ASMGGAI has the following tables:

    1. Users(UserID, Name, Email, Department)
    2. Assets(AssetID, AssetName, Type, OwnerID, Status)
    3. Tickets(TicketID, UserID, IssueDescription, Status, Priority, CreatedDate, ResolvedDate)
    4. ChangeRequests(CRID, Description, Status, RequestDate, CompletedDate)

    Examples:
    - 'List all assets' => 
      SELECT A.AssetID, A.AssetName, A.Type, U.Name AS OwnerName, A.Status
      FROM Assets A
      JOIN Users U ON A.OwnerID = U.UserID;

    - 'Show all tickets for a user' => 
      SELECT * FROM Tickets WHERE UserID=1;

    - 'How many tickets are open?' => 
      SELECT COUNT(*) FROM Tickets WHERE Status='Open';

    SQL code should not include ``` and should not include the word 'SQL'.
    """
]

# Streamlit App
st.set_page_config(page_title="Google Generative AI Gemini + SQL Server")
st.header("Google Generative AI Gemini App to Retrieve Data from SQL Server directly")

question = st.text_input("Input your question here:", key="input")
submit = st.button("Ask the question")

if submit and question:
    with st.spinner("Processing your question..."):
        # Generate SQL query using Gemini
        sql_query = get_gemini_response(question, prompt)
        st.write("Generated SQL Query:")
        st.code(sql_query, language="sql")

        # Execute query
        results = read_sql_query(sql_query)
        if results:
            st.subheader("Query Results:")
            for row in results:
                st.write(row)
        else:
            st.info("No results found or failed to execute query.")

# Sidebar
with st.sidebar:
    st.subheader("Database Settings (Windows Auth)")
    st.write("This app connects using Windows Authentication (no password needed).")
    st.info("Ensure your SQL Server instance and database are correct.")
