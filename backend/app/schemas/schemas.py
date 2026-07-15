from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class HCPBase(BaseModel):
    name: str
    specialty: str
    institution: str
    email: Optional[str] = None
    phone: Optional[str] = None
    territory: Optional[str] = None
    notes: Optional[str] = None


class HCPCreate(HCPBase):
    pass


class HCPResponse(HCPBase):
    id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class InteractionBase(BaseModel):
    hcp_id: int
    interaction_type: str = Field(..., description="e.g. In-Person, Virtual, Phone, Email")
    interaction_date: datetime
    products_discussed: Optional[str] = None
    key_topics: Optional[str] = None
    outcome: Optional[str] = None
    follow_up_date: Optional[datetime] = None
    follow_up_notes: Optional[str] = None
    raw_notes: Optional[str] = None
    logged_via: str = "form"


class InteractionCreate(InteractionBase):
    pass


class InteractionUpdate(BaseModel):
    interaction_type: Optional[str] = None
    interaction_date: Optional[datetime] = None
    products_discussed: Optional[str] = None
    key_topics: Optional[str] = None
    outcome: Optional[str] = None
    follow_up_date: Optional[datetime] = None
    follow_up_notes: Optional[str] = None
    raw_notes: Optional[str] = None


class InteractionResponse(InteractionBase):
    id: int
    ai_summary: Optional[str] = None
    sentiment: Optional[str] = None
    compliance_flags: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None
    hcp: Optional[HCPResponse] = None

    class Config:
        from_attributes = True


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    message: str
    hcp_id: Optional[int] = None
    conversation_history: list[ChatMessage] = []


class ChatResponse(BaseModel):
    reply: str
    tool_used: Optional[str] = None
    data: Optional[dict] = None


class AgentRequest(BaseModel):
    message: str
    hcp_id: Optional[int] = None


class AgentResponse(BaseModel):
    response: str
    tools_called: list[str] = []
