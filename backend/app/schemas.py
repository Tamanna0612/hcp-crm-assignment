from pydantic import BaseModel
from typing import Optional, List

class InteractionStateSchema(BaseModel):
    id: Optional[int] = None
    hcp_name: Optional[str] = ""
    interaction_type: Optional[str] = "Meeting"
    date: Optional[str] = ""
    time: Optional[str] = ""
    attendees: Optional[List[str]] = []
    topics_discussed: Optional[str] = ""
    materials_shared: Optional[List[str]] = []
    samples_distributed: Optional[List[str]] = []
    sentiment: Optional[str] = "Neutral"
    outcomes: Optional[str] = ""
    follow_up_actions: Optional[str] = ""
    ai_suggested_followups: Optional[List[str]] = []

class ChatRequest(BaseModel):
    message: str
    current_state: InteractionStateSchema

class ChatResponse(BaseModel):
    reply: str
    updated_state: InteractionStateSchema