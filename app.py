import streamlit as st
import sqlite3
import pandas as pd
import google.generativeai as genai
import plotly.express as px

# ---------- CONFIG ----------
# Paste your Gemini API key between the quotes below
import streamlit as st
GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]

genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-3.6-flash')

DB_PATH = "company.db"

# ---------- HELPER FUNCTIONS ----------

def get_schema():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT sql FROM sqlite_master WHERE type='table'")
    schema = cursor.fetchall()
    conn.close()
    return "\n".join([s[0] for s in schema if s[0]])


def question_to_sql(question, schema):
    prompt = f"""You are a SQL expert. Given this database schema:

{schema}

Convert this question into a single valid SQLite SQL query.
Only return the SQL query itself, with no explanation, no markdown, no backticks.

Question: {question}

SQL Query:"""

    response = model.generate_content(prompt)
    sql = response.text.strip()
    sql = sql.replace("```sql", "").replace("```", "").strip()
    return sql


def run_query(sql):
    conn = sqlite3.connect(DB_PATH)
    try:
        df = pd.read_sql_query(sql, conn)
        return df, None
    except Exception as e:
        return None, str(e)
    finally:
        conn.close()


def should_show_chart(df):
    if df is None or len(df) < 2:
        return False
    numeric_cols = df.select_dtypes(include='number').columns
    return len(numeric_cols) > 0


# ---------- STREAMLIT UI ----------

st.set_page_config(page_title="Ask Your Data", page_icon="💬", layout="centered")

st.title("💬 Ask Your Data")
st.caption("Type a question in plain English. No SQL knowledge needed.")

with st.expander("💡 Example questions you can ask"):
    st.write("""
    - How many orders did we get last month?
    - What are the top 5 best-selling products?
    - Show total revenue by status
    - Which customer spent the most money?
    - How many orders were cancelled?
    """)

question = st.text_input("Ask a question about your orders data:")

if st.button("Ask") and question:
    with st.spinner("Thinking..."):
        schema = get_schema()
        sql = question_to_sql(question, schema)

        st.subheader("Generated SQL")
        st.code(sql, language="sql")

        df, error = run_query(sql)

        if error:
            st.error(f"Something went wrong running that query: {error}")
        elif df is not None and len(df) > 0:
            st.subheader("Answer")
            st.dataframe(df, use_container_width=True)

            if should_show_chart(df):
                st.subheader("Chart")
                numeric_cols = df.select_dtypes(include='number').columns
                text_cols = df.select_dtypes(include='object').columns

                if len(text_cols) > 0 and len(numeric_cols) > 0:
                    fig = px.bar(df, x=text_cols[0], y=numeric_cols[0])
                    st.plotly_chart(fig, use_container_width=True)
                elif len(numeric_cols) >= 2:
                    fig = px.line(df, y=numeric_cols[0])
                    st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No results found for that question.")
