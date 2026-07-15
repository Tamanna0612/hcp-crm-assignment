import os
import json
from typing import TypedDict
from groq import Groq
from langgraph.graph import StateGraph, END
from app.models import SessionLocal, HCPInteraction

groq_client = Groq(api_key=os.getenv("GROQ_API_KEY", "mock-key"))

class AgentState(TypedDict):
    message: str
    current_state: dict
    reply: str
    updated_state: dict

def tool_log_interaction(state: dict) -> dict:
    db = SessionLocal()
    data = state.get("current_state", {})
    new_log = HCPInteraction(
        hcp_name=data.get("hcp_name", ""),
        interaction_type=data.get("interaction_type", "Meeting"),
        date=data.get("date", ""),
        time=data.get("time", ""),
        attendees=",".join(data.get("attendees", [])),
        topics_discussed=data.get("topics_discussed", ""),
        materials_shared=",".join(data.get("materials_shared", [])),
        samples_distributed=",".join(data.get("samples_distributed", [])),
        sentiment=data.get("sentiment", "Neutral"),
        outcomes=data.get("outcomes", ""),
        follow_up_actions=data.get("follow_up_actions", "")
    )
    db.add(new_log)
    db.commit()
    db.refresh(new_log)
    data["id"] = new_log.id
    db.close()
    return data

def tool_edit_interaction(state: dict) -> dict:
    data = state.get("current_state", {})
    if data.get("id"):
        db = SessionLocal()
        log = db.query(HCPInteraction).filter(HCPInteraction.id == data["id"]).first()
        if log:
            log.hcp_name = data.get("hcp_name", log.hcp_name)
            log.topics_discussed = data.get("topics_discussed", log.topics_discussed)
            log.sentiment = data.get("sentiment", log.sentiment)
            db.commit()
        db.close()
    return data

def tool_search_hcp_directory(query: str) -> list:
    directory = ["Dr. Smith", "Dr. Sharma", "Dr. Patel"]
    return [hcp for hcp in directory if query.lower() in hcp.lower()]

def tool_fetch_medical_materials(query: str) -> list:
    materials = ["OncoBoost Phase III PDF", "Cardio Guidelines"]
    return [m for m in materials if query.lower() in m.lower()]

def tool_generate_followup_tasks(summary: str) -> list:
    if "weeks" in summary.lower() or "schedule" in summary.lower():
        return ["Schedule follow-up meeting in 2 weeks"]
    return ["Send clinical trial compilation"]

def process_interaction_node(state: AgentState) -> dict:
    message = state["message"]
    current_state = state["current_state"]
    
    # FIX: Variable ko pehle hi define kar diya taaki crash na ho
    response_text = "No response generated (API failed before completion)" 
    
    system_prompt = (
        "You are an AI assistant in a Life Sciences CRM. Extract entities from the user's message "
        "and update the provided JSON state. Return ONLY valid, raw JSON. Do NOT wrap it in ```json blocks. Do NOT add any conversational text.\n"
        f"Current State: {json.dumps(current_state)}"
    )
    
    try:
        completion = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": message}],
            temperature=0.1
        )
        response_text = completion.choices[0].message.content
        
        cleaned_text = response_text.replace("```json", "").replace("```", "").strip()
        
        start_idx = cleaned_text.find('{')
        end_idx = cleaned_text.rfind('}') + 1
        
        if start_idx != -1 and end_idx != 0:
            json_data = cleaned_text[start_idx:end_idx]
        else:
            json_data = cleaned_text
            
        extracted = json.loads(json_data)
        updated = {**current_state, **extracted}
        
        if "log" in message.lower() or "save" in message.lower():
            updated = tool_log_interaction({"current_state": updated})
            reply = "Interaction successfully logged to the database."
        else:
            updated = tool_edit_interaction({"current_state": updated})
            reply = "I have updated the form fields based on your description."
            
        if updated.get("topics_discussed"):
            updated["ai_suggested_followups"] = tool_generate_followup_tasks(updated["topics_discussed"])

        return {"reply": reply, "updated_state": updated}
        
    except Exception as e:
        print(f"Actual Error details: {e}")
        print(f"Raw AI Response was: {response_text}")
        return {"reply": "An error occurred while processing. Please try again.", "updated_state": current_state}

workflow = StateGraph(AgentState)
workflow.add_node("process_interaction", process_interaction_node)
workflow.set_entry_point("process_interaction")
workflow.add_edge("process_interaction", END)
agent_app = workflow.compile()