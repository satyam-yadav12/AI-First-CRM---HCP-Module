import json
from datetime import datetime
from typing import Optional

from langchain_core.tools import tool
from sqlalchemy.orm import Session

from app.database import SessionLocal
from app.models.hcp import HCP
from app.models.interaction import Interaction


def _get_db() -> Session:
    return SessionLocal()


@tool
def log_interaction(
    hcp_id: int,
    interaction_type: str,
    interaction_date: str,
    raw_notes: str,
    products_discussed: str = "",
    key_topics: str = "",
    outcome: str = "",
    follow_up_date: str = "",
    logged_via: str = "chat",
) -> str:
    """Log a new HCP interaction. Captures interaction data and stores it in the CRM.
    Use this when a field rep wants to record a meeting, call, or visit with an HCP.
    The LLM can summarize raw_notes before storage."""
    db = _get_db()
    try:
        hcp = db.query(HCP).filter(HCP.id == hcp_id).first()
        if not hcp:
            return json.dumps({"error": f"HCP with id {hcp_id} not found"})

        parsed_date = datetime.fromisoformat(interaction_date.replace("Z", "+00:00"))
        parsed_follow_up = None
        if follow_up_date:
            parsed_follow_up = datetime.fromisoformat(follow_up_date.replace("Z", "+00:00"))

        interaction = Interaction(
            hcp_id=hcp_id,
            interaction_type=interaction_type,
            interaction_date=parsed_date,
            products_discussed=products_discussed,
            key_topics=key_topics,
            outcome=outcome,
            follow_up_date=parsed_follow_up,
            raw_notes=raw_notes,
            logged_via=logged_via,
        )
        db.add(interaction)
        db.commit()
        db.refresh(interaction)

        return json.dumps({
            "success": True,
            "interaction_id": interaction.id,
            "hcp_name": hcp.name,
            "message": f"Interaction logged successfully for Dr. {hcp.name}",
        })
    finally:
        db.close()


@tool
def edit_interaction(
    interaction_id: int,
    interaction_type: Optional[str] = None,
    products_discussed: Optional[str] = None,
    key_topics: Optional[str] = None,
    outcome: Optional[str] = None,
    raw_notes: Optional[str] = None,
    follow_up_date: Optional[str] = None,
    follow_up_notes: Optional[str] = None,
) -> str:
    """Edit an existing logged HCP interaction. Allows field reps to update
    interaction details such as products discussed, outcomes, or follow-up plans."""
    db = _get_db()
    try:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if not interaction:
            return json.dumps({"error": f"Interaction with id {interaction_id} not found"})

        updates = {}
        if interaction_type:
            interaction.interaction_type = interaction_type
            updates["interaction_type"] = interaction_type
        if products_discussed is not None:
            interaction.products_discussed = products_discussed
            updates["products_discussed"] = products_discussed
        if key_topics is not None:
            interaction.key_topics = key_topics
            updates["key_topics"] = key_topics
        if outcome is not None:
            interaction.outcome = outcome
            updates["outcome"] = outcome
        if raw_notes is not None:
            interaction.raw_notes = raw_notes
            updates["raw_notes"] = raw_notes
        if follow_up_date:
            interaction.follow_up_date = datetime.fromisoformat(follow_up_date.replace("Z", "+00:00"))
            updates["follow_up_date"] = follow_up_date
        if follow_up_notes is not None:
            interaction.follow_up_notes = follow_up_notes
            updates["follow_up_notes"] = follow_up_notes

        db.commit()
        return json.dumps({
            "success": True,
            "interaction_id": interaction_id,
            "updated_fields": updates,
            "message": f"Interaction #{interaction_id} updated successfully",
        })
    finally:
        db.close()


@tool
def get_hcp_profile(hcp_id: int) -> str:
    """Retrieve detailed profile of a Healthcare Professional including specialty,
    institution, contact info, and interaction history summary."""
    db = _get_db()
    try:
        hcp = db.query(HCP).filter(HCP.id == hcp_id).first()
        if not hcp:
            return json.dumps({"error": f"HCP with id {hcp_id} not found"})

        interactions = (
            db.query(Interaction)
            .filter(Interaction.hcp_id == hcp_id)
            .order_by(Interaction.interaction_date.desc())
            .limit(5)
            .all()
        )

        return json.dumps({
            "id": hcp.id,
            "name": hcp.name,
            "specialty": hcp.specialty,
            "institution": hcp.institution,
            "email": hcp.email,
            "phone": hcp.phone,
            "territory": hcp.territory,
            "notes": hcp.notes,
            "recent_interactions": [
                {
                    "id": i.id,
                    "type": i.interaction_type,
                    "date": i.interaction_date.isoformat() if i.interaction_date else None,
                    "summary": i.ai_summary or i.outcome,
                }
                for i in interactions
            ],
            "total_interactions": db.query(Interaction).filter(Interaction.hcp_id == hcp_id).count(),
        })
    finally:
        db.close()


@tool
def search_interactions(
    hcp_id: Optional[int] = None,
    product: Optional[str] = None,
    interaction_type: Optional[str] = None,
    limit: int = 10,
) -> str:
    """Search past HCP interactions by HCP, product discussed, or interaction type.
    Helps field reps find relevant historical context before visits."""
    db = _get_db()
    try:
        query = db.query(Interaction).join(HCP)

        if hcp_id:
            query = query.filter(Interaction.hcp_id == hcp_id)
        if product:
            query = query.filter(Interaction.products_discussed.ilike(f"%{product}%"))
        if interaction_type:
            query = query.filter(Interaction.interaction_type.ilike(f"%{interaction_type}%"))

        results = query.order_by(Interaction.interaction_date.desc()).limit(limit).all()

        return json.dumps({
            "count": len(results),
            "interactions": [
                {
                    "id": i.id,
                    "hcp_name": i.hcp.name,
                    "hcp_id": i.hcp_id,
                    "type": i.interaction_type,
                    "date": i.interaction_date.isoformat() if i.interaction_date else None,
                    "products": i.products_discussed,
                    "outcome": i.outcome,
                    "summary": i.ai_summary,
                }
                for i in results
            ],
        })
    finally:
        db.close()


@tool
def schedule_follow_up(
    interaction_id: int,
    follow_up_date: str,
    follow_up_notes: str,
) -> str:
    """Schedule a follow-up action for an HCP interaction. Sets reminder date
    and notes for the field rep's next touchpoint."""
    db = _get_db()
    try:
        interaction = db.query(Interaction).filter(Interaction.id == interaction_id).first()
        if not interaction:
            return json.dumps({"error": f"Interaction with id {interaction_id} not found"})

        parsed_date = datetime.fromisoformat(follow_up_date.replace("Z", "+00:00"))
        interaction.follow_up_date = parsed_date
        interaction.follow_up_notes = follow_up_notes
        db.commit()

        hcp = db.query(HCP).filter(HCP.id == interaction.hcp_id).first()
        return json.dumps({
            "success": True,
            "interaction_id": interaction_id,
            "hcp_name": hcp.name if hcp else "Unknown",
            "follow_up_date": follow_up_date,
            "follow_up_notes": follow_up_notes,
            "message": f"Follow-up scheduled for {follow_up_date}",
        })
    finally:
        db.close()


@tool
def summarize_interaction(raw_notes: str, hcp_name: str = "") -> str:
    """Use AI to summarize raw interaction notes, extract entities (products, topics),
    detect sentiment, and flag compliance concerns. Call this before logging."""
    from langchain_groq import ChatGroq
    from langchain_core.messages import HumanMessage, SystemMessage

    from app.config import settings

    llm = ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.groq_model,
        temperature=0.3,
    )

    system_prompt = """You are a life sciences CRM assistant. Analyze field rep interaction notes.
Return a JSON object with these fields:
- summary: concise 2-3 sentence summary
- products_discussed: comma-separated product names mentioned
- key_topics: comma-separated key discussion topics
- outcome: interaction outcome/result
- sentiment: positive, neutral, or negative
- compliance_flags: any off-label promotion or compliance concerns (empty string if none)"""

    user_prompt = f"HCP: {hcp_name}\n\nRaw notes:\n{raw_notes}"

    response = llm.invoke([
        SystemMessage(content=system_prompt),
        HumanMessage(content=user_prompt),
    ])

    return response.content


ALL_TOOLS = [
    log_interaction,
    edit_interaction,
    get_hcp_profile,
    search_interactions,
    schedule_follow_up,
    summarize_interaction,
]
