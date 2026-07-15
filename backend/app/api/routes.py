import json
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.agent.graph import run_agent
from app.agent.tools import summarize_interaction
from app.database import get_db
from app.models.hcp import HCP
from app.models.interaction import Interaction
from app.schemas.schemas import (
    AgentRequest,
    AgentResponse,
    ChatRequest,
    ChatResponse,
    HCPCreate,
    HCPResponse,
    InteractionCreate,
    InteractionResponse,
    InteractionUpdate,
)

router = APIRouter()


@router.get("/hcps", response_model=list[HCPResponse])
def list_hcps(db: Session = Depends(get_db)):
    return db.query(HCP).order_by(HCP.name).all()


@router.get("/hcps/{hcp_id}", response_model=HCPResponse)
def get_hcp(hcp_id: int, db: Session = Depends(get_db)):
    hcp = db.query(HCP).filter(HCP.id == hcp_id).first()
    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")
    return hcp


@router.post("/hcps", response_model=HCPResponse)
def create_hcp(hcp: HCPCreate, db: Session = Depends(get_db)):
    db_hcp = HCP(**hcp.model_dump())
    db.add(db_hcp)
    db.commit()
    db.refresh(db_hcp)
    return db_hcp


@router.get("/interactions", response_model=list[InteractionResponse])
def list_interactions(hcp_id: int | None = None, db: Session = Depends(get_db)):
    query = db.query(Interaction)
    if hcp_id:
        query = query.filter(Interaction.hcp_id == hcp_id)
    return query.order_by(Interaction.interaction_date.desc()).all()


@router.get("/interactions/{interaction_id}", response_model=InteractionResponse)
def get_interaction(interaction_id: int, db: Session = Depends(get_db)):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")
    return interaction


@router.post("/interactions", response_model=InteractionResponse)
def create_interaction(interaction: InteractionCreate, db: Session = Depends(get_db)):
    hcp = db.query(HCP).filter(HCP.id == interaction.hcp_id).first()
    if not hcp:
        raise HTTPException(status_code=404, detail="HCP not found")

    data = interaction.model_dump()

    if interaction.raw_notes:
        try:
            summary_result = summarize_interaction.invoke({
                "raw_notes": interaction.raw_notes,
                "hcp_name": hcp.name,
            })
            parsed = _parse_summary(summary_result)
            data["ai_summary"] = parsed.get("summary", "")
            data["sentiment"] = parsed.get("sentiment", "")
            data["compliance_flags"] = parsed.get("compliance_flags", "")
            if not data.get("products_discussed"):
                data["products_discussed"] = parsed.get("products_discussed", "")
            if not data.get("key_topics"):
                data["key_topics"] = parsed.get("key_topics", "")
            if not data.get("outcome"):
                data["outcome"] = parsed.get("outcome", "")
        except Exception:
            pass

    db_interaction = Interaction(**data)
    db.add(db_interaction)
    db.commit()
    db.refresh(db_interaction)
    return db_interaction


@router.put("/interactions/{interaction_id}", response_model=InteractionResponse)
def update_interaction(
    interaction_id: int,
    updates: InteractionUpdate,
    db: Session = Depends(get_db),
):
    interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
    if not interaction:
        raise HTTPException(status_code=404, detail="Interaction not found")

    for field, value in updates.model_dump(exclude_unset=True).items():
        setattr(interaction, field, value)

    db.commit()
    db.refresh(interaction)
    return interaction


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    history = [{"role": m.role, "content": m.content} for m in request.conversation_history]
    result = run_agent(request.message, hcp_id=request.hcp_id, history=history)
    tool_used = result["tools_called"][-1] if result["tools_called"] else None
    return ChatResponse(
        reply=result["response"],
        tool_used=tool_used,
        data={
            "tools_called": result["tools_called"],
            "form_updates": result.get("form_updates", {}),
        },
    )


@router.post("/agent", response_model=AgentResponse)
def agent_endpoint(request: AgentRequest):
    result = run_agent(request.message, hcp_id=request.hcp_id)
    return AgentResponse(
        response=result["response"],
        tools_called=result["tools_called"],
    )


def _parse_summary(text: str) -> dict:
    try:
        start = text.find("{")
        end = text.rfind("}") + 1
        if start >= 0 and end > start:
            return json.loads(text[start:end])
    except json.JSONDecodeError:
        pass
    return {"summary": text}
