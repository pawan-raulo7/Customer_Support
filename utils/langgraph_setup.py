from typing import TypedDict, Optional, List, Annotated, Dict, Any
from langgraph.graph import StateGraph, END
from agents.customer_agent import CustomerSupportAgent
from agents.governance_agent import GovernanceAgent
from agents.technical_validation_agent import TechnicalValidationAgent
from agents.approval_agent import ApprovalAgent


class AgentState(TypedDict):
    chat_id: str
    user_message: str
    user_profile: dict
    order_data: dict
    product_data: dict
    governance_result: Optional[dict]
    technical_result: Optional[dict]
    approval_result: Optional[dict]
    agent_reply: Optional[Any]
    stream_output: Optional[bool]


def governance_node(state: AgentState):
    agent = GovernanceAgent()
    result = agent.analyze(state["user_message"])
    return {"governance_result": result}

def technical_validation_node(state: AgentState):
    agent = TechnicalValidationAgent()
    result = agent.validate(
        user_message=state["user_message"],
        product_data=state["product_data"]
    )
    return {"technical_result": result}

from tools.refund_tool import RefundTool

def approval_node(state: AgentState):
    agent = ApprovalAgent()
    result = agent.approve_refund(
        technical_result=state.get("technical_result"),
        product_data=state["product_data"],
        user_profile=state["user_profile"]
    )
    if result.get("approved"):
        tool = RefundTool()
        order_id = state.get("order_data", {}).get("order_id", "ORD-UNKNOWN")
        price = float(state.get("product_data", {}).get("price", 0) or 0)
        reason = result.get("reason", "Approved refund")
        tx = tool.issue_refund(order_id=order_id, amount=price, reason=reason)
        result["transaction"] = tx
    return {"approval_result": result}

def support_agent_node(state: AgentState):
    agent = CustomerSupportAgent()
    # If the user wants a streaming response in the terminal, 
    # the respond method will return a generator.
    # We pass this generator up so the UI can iterate over it.
    reply = agent.respond(
        chat_id=state["chat_id"],
        user_message=state["user_message"],
        user_profile=state["user_profile"],
        order_data=state["order_data"],
        product_data=state["product_data"],
        governance_result=state.get("governance_result"),
        approval_result=state.get("approval_result"),
        stream=bool(state.get("stream_output", False))
    )
    return {"agent_reply": reply}

# Routing logic
def should_validate_refund(state: AgentState):
    # Determine if we should trigger the refund validation flow
    msg = state["user_message"].lower()
    gov_result = state.get("governance_result") or {}
    gov_action = gov_result.get("action")
    
    # If governance terminated or restricted, go straight to support (which handles closure)
    if gov_action in ["terminate", "restrict"]:
        return "support"
    
    if "refund" in msg:
        return "validate_refund"
    
    return "support"

def create_support_graph():
    
    workflow = StateGraph(AgentState)

    
    workflow.add_node("governance", governance_node)
    workflow.add_node("validation", technical_validation_node)
    workflow.add_node("approval", approval_node)
    workflow.add_node("support", support_agent_node)

    
    workflow.set_entry_point("governance")

    
    workflow.add_conditional_edges(
        "governance",
        should_validate_refund,
        {
            "validate_refund": "validation",
            "support": "support"
        }
    )

    workflow.add_edge("validation", "approval")
    workflow.add_edge("approval", "support")
    workflow.add_edge("support", END)

    
    return workflow.compile()
