from typing import Annotated, TypedDict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langchain_groq import ChatGroq
from langgraph.graph import END, StateGraph
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode

from groq import BadRequestError

from app.agent.tools import ALL_TOOLS
from app.config import settings

SYSTEM_PROMPT = """You are an AI-first CRM assistant for pharmaceutical field representatives.
You help manage Healthcare Professional (HCP) interactions in a life sciences context.

Your capabilities via tools:
1. log_interaction - Log new HCP meetings/calls/visits
2. edit_interaction - Update existing interaction records
3. get_hcp_profile - Retrieve HCP details and history
4. search_interactions - Find past interactions by product, type, or HCP
5. schedule_follow_up - Set follow-up reminders for interactions
6. summarize_interaction - AI-summarize raw notes with entity extraction

Guidelines:
- When a rep describes an interaction conversationally, use summarize_interaction first, then log_interaction
- Always confirm HCP identity before logging
- Be concise and professional
- For compliance, flag any off-label discussions
- Current HCP context will be provided when available"""


class AgentState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    hcp_id: int | None


def create_agent():
    llm = ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.groq_model,
        temperature=0.2,
    )
    llm_with_tools = llm.bind_tools(ALL_TOOLS)
    tool_node = ToolNode(ALL_TOOLS)

    def agent_node(state: AgentState):
        messages = state["messages"]
        hcp_id = state.get("hcp_id")
        if hcp_id and (not messages or not isinstance(messages[0], SystemMessage)):
            context = f"\n\nCurrent selected HCP ID: {hcp_id}. Use this when logging interactions unless told otherwise."
            system = SystemMessage(content=SYSTEM_PROMPT + context)
            full_messages = [system] + list(messages)
        elif not messages or not isinstance(messages[0], SystemMessage):
            full_messages = [SystemMessage(content=SYSTEM_PROMPT)] + list(messages)
        else:
            full_messages = list(messages)

        response = llm_with_tools.invoke(full_messages)
        return {"messages": [response]}

    def should_continue(state: AgentState):
        last_message = state["messages"][-1]
        if isinstance(last_message, AIMessage) and last_message.tool_calls:
            return "tools"
        return END

    graph = StateGraph(AgentState)
    graph.add_node("agent", agent_node)
    graph.add_node("tools", tool_node)
    graph.set_entry_point("agent")
    graph.add_conditional_edges("agent", should_continue, {"tools": "tools", END: END})
    graph.add_edge("tools", "agent")

    return graph.compile()


_agent = None


def get_agent():
    global _agent
    if _agent is None:
        _agent = create_agent()
    return _agent


def run_agent(message: str, hcp_id: int | None = None, history: list[dict] | None = None) -> dict:
    agent = get_agent()
    messages = []

    if history:
        for msg in history:
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "assistant":
                messages.append(AIMessage(content=msg["content"]))

    messages.append(HumanMessage(content=message))

    try:
        result = agent.invoke({"messages": messages, "hcp_id": hcp_id})
    except BadRequestError as exc:
        error_detail = str(exc)
        return {
            "response": f"The AI model could not process the request. Please check your Groq model configuration. Details: {error_detail}",
            "tools_called": [],
            "form_updates": {},
        }
    except Exception as exc:
        return {
            "response": f"The AI chat service is temporarily unavailable. Error: {exc}",
            "tools_called": [],
            "form_updates": {},
        }

    final_messages = result["messages"]
    tools_called = []
    form_updates = {}
    for msg in final_messages:
        if isinstance(msg, AIMessage) and msg.tool_calls:
            for tc in msg.tool_calls:
                tool_name = tc.get("name") if isinstance(tc, dict) else getattr(tc, "name", None)
                if tool_name:
                    tools_called.append(tool_name)
                tool_args = tc.get("args", {}) if isinstance(tc, dict) else getattr(tc, "args", {}) or {}
                if tool_name == "log_interaction":
                    for key in [
                        "interaction_type",
                        "interaction_date",
                        "products_discussed",
                        "key_topics",
                        "outcome",
                        "follow_up_date",
                        "follow_up_notes",
                        "raw_notes",
                    ]:
                        if key in tool_args and tool_args.get(key) not in (None, ""):
                            form_updates[key] = tool_args[key]
                elif tool_name == "edit_interaction":
                    for key in [
                        "interaction_type",
                        "products_discussed",
                        "key_topics",
                        "outcome",
                        "raw_notes",
                        "follow_up_date",
                        "follow_up_notes",
                    ]:
                        if key in tool_args and tool_args.get(key) not in (None, ""):
                            form_updates[key] = tool_args[key]

    last_ai = None
    for msg in reversed(final_messages):
        if isinstance(msg, AIMessage) and msg.content:
            last_ai = msg
            break

    response_text = last_ai.content if last_ai else "I processed your request."

    return {
        "response": response_text,
        "tools_called": tools_called,
        "form_updates": form_updates,
    }
