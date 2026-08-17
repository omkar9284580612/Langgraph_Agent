import streamlit as st
from custom_tools import get_reorder_data
from agent import graph_agent, print_state_logs


# ==========================================
# PAGE CONFIG
# ==========================================
st.set_page_config(page_title="AI Grocery Agent", page_icon="🛒", layout="centered")

st.markdown("""
<style>
    .stApp {
        background-color: #ffffff;
    }
    .section-card {
        background-color: #f8f9fa;
        border: 1px solid #e9ecef;
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
    }
    .section-number {
        background-color: #4361ee;
        color: white;
        border-radius: 50%;
        width: 32px;
        height: 32px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        font-weight: 700;
        font-size: 0.9rem;
        margin-right: 0.5rem;
    }
    .section-label {
        font-size: 1.1rem;
        font-weight: 600;
        color: #2c3e50;
    }
    .app-header {
        text-align: center;
        padding: 1rem 0 0.5rem 0;
    }
    .app-header h1 {
        color: #2c3e50;
        font-size: 2rem;
        margin-bottom: 0.3rem;
    }
    .app-header p {
        color: #6c757d;
        font-size: 1rem;
    }
</style>
""", unsafe_allow_html=True)


# ==========================================
# HEADER
# ==========================================
st.markdown("""
<div class="app-header">
    <h1>🛒 LangGraph AI Grocery Agent</h1>
    <p> LLM + Langchain/ Langgraph + StateGraph in action</p>
</div>
""", unsafe_allow_html=True)

st.divider()


# ==========================================
# PART 1: ASK THE AGENT
# ==========================================
st.markdown("""
<div style="margin-bottom: 0.8rem;">
    <span class="section-number">1</span>
    <span class="section-label">Ask the AI Agent</span>
</div>
""", unsafe_allow_html=True)

st.caption("The agent uses LangGraph's StateGraph to route between the LLM and tools (SQL query, revenue calculator) until it finds the answer.")

user_input = st.text_input("Your question", placeholder="e.g. What is the revenue for SKU-6?", label_visibility="collapsed")

if st.button("Submit", use_container_width=True, type="primary"):
    if user_input:
        try:
            with st.spinner("Agent is reasoning through tools..."):
                result = graph_agent.invoke({"messages": [("user", user_input)]})

            # Display final answer
            answer = result["messages"][-1].content
            st.success(f"**Answer:** {answer}")

            # Display state logs
            with st.expander("View Agent State Logs (full message history)", expanded=False):
                for i, msg in enumerate(result["messages"]):
                    role = msg.__class__.__name__
                    st.write(f"**[{i}] {role}:** {msg.content}")
                    if hasattr(msg, "tool_calls") and msg.tool_calls:
                        st.code(f"Tool Calls: {msg.tool_calls}", language="python")

        except Exception as e:
            st.error(f"Error: {e}")
    else:
        st.warning("Please type a question first.")


st.divider()


# ==========================================
# PART 2: RE-ORDER DASHBOARD
# ==========================================
st.markdown("""
<div style="margin-bottom: 0.8rem;">
    <span class="section-number">2</span>
    <span class="section-label">Re-Order Dashboard</span>
</div>
""", unsafe_allow_html=True)

st.caption("SKUs where (Inventory ÷ Daily Order Qty) < 10 days are flagged for re-order. This section reads directly from the database.")

# Get data from custom_tools (no direct DB connection here)
reorder_data = get_reorder_data()

if not reorder_data:
    st.info("No SKUs are currently eligible for re-order.")
else:
    # Table header
    cols = st.columns([1, 1, 1.5, 1.5, 1])
    cols[0].markdown("**SKU**")
    cols[1].markdown("**Inventory**")
    cols[2].markdown("**Daily Orders**")
    cols[3].markdown("**Days of Stock**")
    cols[4].markdown("**Action**")

    st.markdown("---")

    # Table rows with re-order button per SKU
    for row in reorder_data:
        cols = st.columns([1, 1, 1.5, 1.5, 1])
        cols[0].write(row["SKU"])
        cols[1].write(row["Inventory"])
        cols[2].write(row["Daily Orders"])
        cols[3].write(row["Days of Stock"])
        if cols[4].button("Re-Order", key=f"reorder_{row['SKU']}"):
            st.success(f"Re-order placed for {row['SKU']}!")