
import os
import re
import time

import duckdb
import pandas as pd
import streamlit as st
from google import genai


# ==================================================
# 1. PAGE CONFIGURATION
# ==================================================

st.set_page_config(
    page_title="Ask the Data",
    page_icon="💬",
    layout="wide"
)

st.markdown("""<style>
.hero{background:linear-gradient(120deg,#171347,#4B32B8);color:#fff;padding:1.4rem 1.8rem;border-radius:16px;margin-bottom:1rem}
.hero h1{color:#fff;margin:0;padding:0}.hero p{margin:.3rem 0 0;color:#FFD37A}
[data-testid="stChatMessage"]{background:rgba(108,76,241,.08);border-radius:14px;padding:1rem}
.stButton button{border:1.5px solid #6C4CF1;border-radius:20px}
</style>
<div class="hero"><h1>💬 Ask the Data</h1>
<p>Ask in plain English and get a short, simple answer.</p></div>""", unsafe_allow_html=True)

MODEL = "gemini-3.5-flash-lite"


# ==================================================
# 2. DATASET SCHEMA
# ==================================================

SCHEMA = """
Table: orders

This table contains cleaned, delivered, non-test orders.

Columns:
- order_id
- customer_id
- store_id
- city
- ts: order timestamp in IST
- gmv
- discount
- delivery_fee
- promised_minutes
- delivered_minutes
- refund
- night: TRUE for orders from 00:00 to before 04:00 IST
- post: TRUE for orders since launch on 28 September 2026
- grp: 'free_delivery' or 'control'
- net_rev
- rider
- store_cost
- cm: contribution margin per order; refunds are not deducted

Definitions:
- Night: night = TRUE
- Day: night = FALSE
- Since launch: post = TRUE
- Night contribution margin/order: AVG(cm)
- Day contribution margin/order: AVG(cm)
- On-time: delivered_minutes <= promised_minutes
- AOV: AVG(gmv)
- Order count: COUNT(*)
"""


# ==================================================
# 3. GEMINI CLIENT
# ==================================================

@st.cache_resource
def get_client():

    api_key = (
        st.secrets.get("GEMINI_API_KEY")
        or os.getenv("GEMINI_API_KEY")
    )

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is missing. "
            "Check .streamlit/secrets.toml."
        )

    return genai.Client(api_key=api_key)


try:
    client = get_client()

except Exception as e:
    st.error(f"Gemini configuration error: {e}")
    st.stop()


# ==================================================
# 4. RETRY GEMINI WHEN TEMPORARILY UNAVAILABLE
# ==================================================

def generate_with_retry(prompt):

    max_attempts = 3

    for attempt in range(max_attempts):

        try:

            response = client.models.generate_content(
                model=MODEL,
                contents=prompt
            )

            if not response.text:
                raise ValueError(
                    "Gemini returned an empty response."
                )

            return response.text.strip()

        except Exception as e:

            error_text = str(e).upper()

            temporary_error = (
                "503" in error_text
                or "UNAVAILABLE" in error_text
                or "HIGH DEMAND" in error_text
                or "429" in error_text
                or "RESOURCE_EXHAUSTED" in error_text
            )

            if temporary_error and attempt < max_attempts - 1:

                wait_seconds = 2 ** (attempt + 1)

                time.sleep(wait_seconds)

                continue

            raise


# ==================================================
# 5. SAFE SQL EXECUTION
# ==================================================

def run_sql(sql):

    sql = sql.strip()

    # Remove Markdown SQL fences
    sql = re.sub(
        r"^```(?:sql)?\s*|\s*```$",
        "",
        sql,
        flags=re.IGNORECASE
    ).strip()

    sql = sql.rstrip(";")

    # Only one SQL statement
    statements = duckdb.extract_statements(sql)

    if len(statements) != 1:
        raise ValueError(
            "Only one SQL statement is allowed."
        )

    # Only SELECT statements
    if statements[0].type != duckdb.StatementType.SELECT:
        raise ValueError(
            "Only SELECT queries are allowed."
        )

    con = duckdb.connect()

    try:

        # Load trusted dataset first
        con.execute("""
            CREATE TABLE orders AS
            SELECT *
            FROM 'data/clean_orders.parquet'
        """)

        # Disable external access after loading
        con.execute(
            "SET enable_external_access = false"
        )

        result = con.execute(sql).df()

        return result.head(200), sql

    finally:
        con.close()


# ==================================================
# 6. CONVERSATION HISTORY
# ==================================================

if "messages" not in st.session_state:
    st.session_state.messages = []


def build_history():

    history_parts = []

    for message in st.session_state.messages[-16:]:

        part = (
            f'{message["role"].upper()}: '
            f'{message["content"]}'
        )

        if message.get("result") is not None:

            part += (
                "\nPrevious query result:\n"
                + str(message["result"])
            )

        history_parts.append(part)

    return "\n\n".join(history_parts)


# ==================================================
# 7. GENERATE SQL FROM QUESTION
# ==================================================

def generate_sql(question, history):

    prompt = f"""
You are the SQL analyst for the Zippto Night Owl project.

Generate one DuckDB SELECT query to answer the latest question.

CONVERSATION RULES:

1. Read the previous conversation carefully.
2. Understand follow-up questions using previous questions,
   answers and actual query results.
3. Resolve references such as:
   - it
   - that city
   - the second city
   - the second-most-negative city
   - the other one
   - compare it
   - what about daytime
4. If the user asks about "that city", use the city identified
   in the previous conversation.
5. If the user asks "what about daytime?" after a night metric,
   calculate the daytime metric for the same city.
6. Do not silently change the city or metric.
7. For comparisons, return all compared names and values.
8. If a ranking is requested, use the correct ranking.
9. For most negative, sort ascending.
10. For highest, sort descending.
11. Use post = TRUE for questions about since launch.
12. If the question cannot be resolved from the history,
    return exactly NONE.

SQL RULES:

1. Generate exactly one SELECT query.
2. Use only the orders table.
3. Use only the columns in the schema.
4. Do not generate INSERT, UPDATE, DELETE, DROP, CREATE,
   ALTER, COPY, ATTACH or other non-SELECT statements.
5. Do not access external files or URLs.
6. Return SQL only, without Markdown code fences.
7. Use meaningful column aliases.
8. Include city in the result whenever a city-specific question
   is asked.
9. For city-specific contribution margin questions, use AVG(cm).

SCHEMA:

{SCHEMA}

CONVERSATION HISTORY:

{history}

LATEST QUESTION:

{question}

Return one SELECT query or exactly NONE.
"""

    sql = generate_with_retry(prompt)

    sql = re.sub(
        r"^```(?:sql)?\s*|\s*```$",
        "",
        sql,
        flags=re.IGNORECASE
    ).strip()

    return sql


# ==================================================
# 8. CREATE A HUMAN-READABLE ANSWER USING PYTHON
# ==================================================

def format_value(column, value):

    column_lower = column.lower()

    if pd.isna(value):
        return "Not available"

    if isinstance(value, (int, float)):

        if any(word in column_lower for word in [
            "cm", "margin", "gmv", "revenue", "aov",
            "price", "cost", "amount", "spend"
        ]):
            return f"₹{value:,.2f}"

        if any(word in column_lower for word in [
            "pct", "percentage", "rate", "lift", "share"
        ]):
            return f"{value:,.2f}%"

        if any(word in column_lower for word in [
            "count", "orders", "users"
        ]):
            return f"{value:,.0f}"

        return f"{value:,.2f}"

    return str(value)


def table_answer(result):

    lines = []

    for _, row in result.head(5).iterrows():

        lines.append("- " + ", ".join(
            f"{c.replace('_', ' ').capitalize()}: **{format_value(c, v)}**"
            for c, v in row.items()
        ))

    return "\n".join(lines)


def generate_answer(question, result):

    if result.empty:
        return "I found no matching orders for that question."

    prompt = f"""
Answer the question in 1 to 3 short sentences of simple English.
Start with the answer itself. Use only the numbers in the result.
Money is in Indian rupees. Columns named pct or rate are percentages.
Do not mention SQL, tables or column names.

QUESTION: {question}
RESULT (first 20 of {len(result)} rows):
{result.head(20).to_string(index=False)}
"""

    try:
        return generate_with_retry(prompt)

    except Exception:
        return table_answer(result)


# ==================================================
# 9. CLEAR CONVERSATION
# ==================================================

if st.button("🗑️ Clear conversation"):

    st.session_state.messages = []

    st.rerun()


# ==================================================
# 10. DISPLAY PREVIOUS CONVERSATION
# ==================================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message.get("result") is not None:

            previous_df = pd.DataFrame(
                message["result"]
            )

            if not previous_df.empty:

                with st.expander("See the numbers"):
                    st.dataframe(
                    previous_df,
                    use_container_width=True
                )

        if message.get("sql"):

            with st.expander("View generated SQL"):

                st.code(
                    message["sql"],
                    language="sql"
                )


# ==================================================
# 11. CHAT INPUT
# ==================================================

question = st.chat_input(
    "Ask a question or a follow-up question..."
)

if not st.session_state.messages:

    st.markdown("**Try one of these:**")

    examples = [
        "Which city loses the most money at night?",
        "Is night delivery on time more often than day?",
        "Did free delivery increase night orders?"
    ]

    for box, example in zip(st.columns(3), examples):
        if box.button(example, use_container_width=True):
            question = example


# ==================================================
# 12. PROCESS QUESTION
# ==================================================

if question:

    # Build history BEFORE adding the latest question
    history = build_history()

    # Save user question
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    try:

        with st.chat_message("assistant"):

            # Generate SQL
            with st.spinner(
                "Understanding your question..."
            ):

                sql = generate_sql(
                    question,
                    history
                )

            if sql.upper() == "NONE":

                answer = (
                    "I cannot confidently resolve this question "
                    "from the available data and conversation. "
                    "Please clarify which city or metric you mean."
                )

                st.info(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            else:

                # Execute SQL
                with st.spinner(
                    "Analysing your data..."
                ):

                    result, clean_sql = run_sql(sql)

                # Generate explanation locally
                answer = generate_answer(
                    question,
                    result
                )

                st.markdown(answer)

                # Show actual query results
                if not result.empty:

                    with st.expander("See the numbers"):
                        st.dataframe(
                            result,
                            use_container_width=True
                        )

                    with st.expander("View generated SQL"):

                        st.code(
                            clean_sql,
                            language="sql"
                        )

                # Save answer and results
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "result": result.to_dict(
                        orient="records"
                    ),
                    "sql": clean_sql
                })

    except Exception as e:

        error_text = str(e)

        if (
            "503" in error_text
            or "UNAVAILABLE" in error_text.upper()
            or "HIGH DEMAND" in error_text.upper()
        ):

            error_message = (
                "Gemini is temporarily experiencing high demand. "
                "I tried again automatically, but the service "
                "is still unavailable. Please try your question "
                "again in a little while. Your previous chat "
                "history is still available."
            )

        else:

            error_message = (
                f"Could not answer: {error_text}"
            )

        with st.chat_message("assistant"):
            st.error(error_message)

        st.session_state.messages.append({
            "role": "assistant",
            "content": error_message
        })
