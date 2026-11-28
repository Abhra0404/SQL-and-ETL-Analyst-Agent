import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage

from agents.data_agent import data_agent


st.set_page_config(
    page_title="DataOps Copilot",
    page_icon="📊",
    layout="centered",
)

st.title("DataOps Copilot")
st.caption("Ask questions about your PostgreSQL data or request an ETL task.")

with st.sidebar:
    st.header("How to use")
    st.write("Ask a question in plain language. The agent will route it to SQL or ETL.")
    st.caption("Examples")
    st.write("- Which payment methods are used most?")
    st.write("- Extract an API endpoint and save it as CSV.")

    if st.button("Clear conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("route"):
            st.caption(f"Handled by the {message['route'].upper()} agent")

if question := st.chat_input("Ask DataOps Copilot..."):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Working on your request..."):
            result = data_agent.invoke(
                {
                    "messages": [HumanMessage(content=question)],
                    "route_response": "",
                }
            )

        answer = next(
            (
                message.content
                for message in reversed(result["messages"])
                if isinstance(message, AIMessage) and message.content
            ),
            None,
        )
        if answer is None:
            raise RuntimeError("The agent completed without returning a text response.")

        st.markdown(answer)
        route = result["route_response"]
        st.caption(f"Handled by the {route.upper()} agent")

    st.session_state.messages.append(
        {"role": "assistant", "content": answer, "route": route}
    )
