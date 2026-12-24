import duckdb, os, re, streamlit as st
SCHEMA="""Table orders (delivered, cleaned): order_id, customer_id, store_id, city, ts (IST), gmv, discount, delivery_fee, promised_minutes, delivered_minutes, refund, night (00-04 IST), post (since launch 28 Sep 2026), grp ('free_delivery'/'control'), net_rev, rider, store_cost, cm (contribution margin, refunds not deducted)."""
def run_sql(sql):
    sql=sql.strip().rstrip(';')
    stmts=duckdb.extract_statements(sql)
    if len(stmts)!=1 or stmts[0].type!=duckdb.StatementType.SELECT: raise ValueError('Only one SELECT is allowed')
    c=duckdb.connect()
    c.execute("CREATE TABLE orders AS SELECT * FROM 'data/clean_orders.parquet'")
    c.execute('SET enable_external_access=false')
    return c.execute(sql).df().head(200)
st.title('Ask the data')
try: key=st.secrets['ANTHROPIC_API_KEY']
except Exception: key=os.getenv('ANTHROPIC_API_KEY')
if not key: st.info('Add ANTHROPIC_API_KEY in the app secrets to enable the chat.'); st.stop()
question=st.chat_input('e.g. Which city had the most night orders since launch?')
if question:
    st.chat_message('user').write(question)
    try:
        import anthropic
        r=anthropic.Anthropic(api_key=key).messages.create(model='claude-sonnet-5-5',max_tokens=2000,
            system='Write one DuckDB SELECT answering the question. Reply with SQL only. If it cannot be answered, reply NONE.\n'+SCHEMA,
            messages=[{'role':'user','content':question}])
        sql=re.sub(r'```(sql)?','',''.join(b.text for b in r.content if b.type=='text')).strip()
        if sql=='NONE': st.write('This data cannot answer that.')
        else:
            st.dataframe(run_sql(sql)); st.code(sql,language='sql')
    except Exception as e: st.error(f'Could not answer: {e}')
