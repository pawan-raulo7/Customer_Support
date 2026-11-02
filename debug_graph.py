from utils.langgraph_setup import create_support_graph, AgentState

graph = create_support_graph()
initial_state: AgentState = {
    "chat_id": "test",
    "user_message": "hi",
    "user_profile": {"name": "test"},
    "order_data": {},
    "product_data": {},
    "governance_result": None,
    "technical_result": None,
    "approval_result": None,
    "agent_reply": None,
    "stream_output": True
}
print("Invoking graph...")
res = graph.invoke(initial_state)
print("Graph done. Reply:", res.get("agent_reply"))
