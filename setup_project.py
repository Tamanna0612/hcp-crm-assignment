import os

# Yeh dictionary aapke saare project files aur unka code hold karti hai
project_files = {
    # ---------------- BACKEND FILES ----------------
    "backend/requirements.txt": r"""fastapi==0.110.0
uvicorn==0.28.0
sqlalchemy==2.0.28
pydantic==2.6.4
langgraph==0.0.26
langchain-core==0.1.30
groq==0.4.2
python-dotenv==1.0.1""",

    "backend/app/__init__.py": r"""""",

    "backend/app/models.py": r"""from sqlalchemy import Column, Integer, String, Text, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()

class HCPInteraction(Base):
    __tablename__ = "hcp_interactions"
    id = Column(Integer, primary_key=True, index=True)
    hcp_name = Column(String(255), nullable=False)
    interaction_type = Column(String(50), default="Meeting")
    date = Column(String(50), nullable=False)
    time = Column(String(50), nullable=False)
    attendees = Column(Text, nullable=True) 
    topics_discussed = Column(Text, nullable=True)
    materials_shared = Column(Text, nullable=True)
    samples_distributed = Column(Text, nullable=True)
    sentiment = Column(String(50), default="Neutral")
    outcomes = Column(Text, nullable=True)
    follow_up_actions = Column(Text, nullable=True)
    ai_suggested_followups = Column(Text, nullable=True)

DATABASE_URL = "sqlite:///./crm_interactions.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)
""",

    "backend/app/schemas.py": r"""from pydantic import BaseModel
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
""",

    "backend/app/agent.py": r"""import os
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
    system_prompt = (
        "You are an AI assistant in a Life Sciences CRM. Extract entities from the user's message "
        "and update the provided JSON state. Return ONLY valid JSON wrapped in ```json ``` blocks.\n"
        f"Current State: {json.dumps(current_state)}"
    )
    try:
        completion = groq_client.chat.completions.create(
            model="gemma2-9b-it",
            messages=[{"role": "system", "content": system_prompt}, {"role": "user", "content": message}],
            temperature=0.1
        )
        response_text = completion.choices[0].message.content
        json_data = response_text.split("```json")[1].split("```")[0].strip()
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
    except Exception:
        return {"reply": "I couldn't perfectly parse that, but I'm ready to try again.", "updated_state": current_state}

workflow = StateGraph(AgentState)
workflow.add_node("process_interaction", process_interaction_node)
workflow.set_entry_point("process_interaction")
workflow.add_edge("process_interaction", END)
agent_app = workflow.compile()
""",

    "backend/app/main.py": r"""from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.schemas import ChatRequest, ChatResponse
from app.agent import agent_app
from app.models import init_db

app = FastAPI(title="AI-First HCP Module")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup_event():
    init_db()

@app.post("/api/chat", response_model=ChatResponse)
async def chat_endpoint(request: ChatRequest):
    result = agent_app.invoke({
        "message": request.message,
        "current_state": request.current_state.dict(),
        "reply": "",
        "updated_state": {}
    })
    return ChatResponse(reply=result["reply"], updated_state=result["updated_state"])
""",

    # ---------------- FRONTEND FILES ----------------
    "frontend/package.json": r"""{
  "name": "hcp-crm",
  "private": true,
  "version": "1.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build"
  },
  "dependencies": {
    "@reduxjs/toolkit": "^2.2.1",
    "lucide-react": "^0.344.0",
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "react-redux": "^9.1.0"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.2.1",
    "autoprefixer": "^10.4.18",
    "postcss": "^8.4.35",
    "tailwindcss": "^3.4.1",
    "vite": "^5.1.6"
  }
}""",

    "frontend/tailwind.config.js": r"""export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: { fontFamily: { sans: ['Inter', 'sans-serif'], }, },
  },
  plugins: [],
}""",

    "frontend/postcss.config.js": r"""export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}""",

    "frontend/index.html": r"""<!DOCTYPE html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <title>HCP CRM Module</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.jsx"></script>
  </body>
</html>""",

    "frontend/src/index.css": r"""@tailwind base;
@tailwind components;
@tailwind utilities;

body {
  font-family: 'Inter', sans-serif;
  background-color: #0f172a;
  color: #f8fafc;
  min-height: 100vh;
}
.glass-panel {
  background: rgba(30, 41, 59, 0.4);
  backdrop-filter: blur(20px);
  -webkit-backdrop-filter: blur(20px);
  border: 1px solid rgba(255, 255, 255, 0.05);
}
.input-field {
  @apply w-full bg-slate-900/50 border border-slate-700/50 rounded-xl px-4 py-3 text-slate-200 placeholder-slate-500 focus:outline-none focus:border-indigo-400 focus:ring-1 focus:ring-indigo-400 transition-all;
}""",

    "frontend/src/features/interactionSlice.js": r"""import { createSlice } from '@reduxjs/toolkit';
const initialState = {
  hcp_name: '', interaction_type: 'Meeting', date: new Date().toISOString().split('T')[0], time: '14:00',
  attendees: [], topics_discussed: '', materials_shared: [], samples_distributed: [], sentiment: 'Neutral',
  outcomes: '', follow_up_actions: '', ai_suggested_followups: ["Schedule follow-up meeting in 2 weeks", "Send OncoBoost Phase III PDF"],
  chatHistory: [{ sender: 'ai', text: 'Log interaction details here...' }], isLoading: false
};
const interactionSlice = createSlice({
  name: 'interaction', initialState,
  reducers: {
    updateField: (state, action) => { state[action.payload.field] = action.payload.value; },
    updateBulk: (state, action) => { return { ...state, ...action.payload, chatHistory: state.chatHistory }; },
    addChat: (state, action) => { state.chatHistory.push(action.payload); },
    setLoading: (state, action) => { state.isLoading = action.payload; }
  }
});
export const { updateField, updateBulk, addChat, setLoading } = interactionSlice.actions;
export default interactionSlice.reducer;""",

    "frontend/src/app/store.js": r"""import { configureStore } from '@reduxjs/toolkit';
import interactionReducer from '../features/interactionSlice';
export const store = configureStore({ reducer: { interaction: interactionReducer } });""",

    "frontend/src/components/LeftFormPanel.jsx": r"""import React from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { updateField } from '../features/interactionSlice';

export default function LeftFormPanel() {
  const data = useSelector((state) => state.interaction);
  const dispatch = useDispatch();
  const handleUpdate = (field, value) => dispatch(updateField({ field, value }));

  return (
    <div className="w-full lg:w-3/5 glass-panel rounded-3xl p-8 space-y-6 shadow-xl">
      <h2 className="text-lg font-medium text-slate-100 border-b border-slate-700/50 pb-4">Interaction Details</h2>
      <div className="grid grid-cols-2 gap-5">
        <div><label className="block text-xs text-slate-400 mb-2">HCP Name</label><input type="text" className="input-field" placeholder="Search..." value={data.hcp_name} onChange={e => handleUpdate('hcp_name', e.target.value)} /></div>
        <div><label className="block text-xs text-slate-400 mb-2">Type</label><select className="input-field" value={data.interaction_type} onChange={e => handleUpdate('interaction_type', e.target.value)}><option>Meeting</option><option>Call</option></select></div>
      </div>
      <div><label className="block text-xs text-slate-400 mb-2">Topics Discussed</label><textarea rows="3" className="input-field" value={data.topics_discussed} onChange={e => handleUpdate('topics_discussed', e.target.value)} /></div>
      <div>
        <label className="block text-xs text-slate-400 mb-3">Sentiment</label>
        <div className="flex gap-6">
          {['Positive', 'Neutral', 'Negative'].map(s => (
            <label key={s} className="flex gap-2 text-sm text-slate-300"><input type="radio" checked={data.sentiment === s} onChange={() => handleUpdate('sentiment', s)} className="accent-indigo-400" /> {s}</label>
          ))}
        </div>
      </div>
      <div>
        <label className="block text-xs text-slate-400 mb-2">Follow-up</label>
        <textarea rows="2" className="input-field" value={data.follow_up_actions} onChange={e => handleUpdate('follow_up_actions', e.target.value)} />
        <div className="mt-3 space-y-1.5">{data.ai_suggested_followups.map((f, i) => (<div key={i} onClick={() => handleUpdate('follow_up_actions', f)} className="text-sm text-cyan-400 cursor-pointer">+ {f}</div>))}</div>
      </div>
    </div>
  );
}""",

    "frontend/src/components/RightChatPanel.jsx": r"""import React, { useState } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { addChat, updateBulk, setLoading } from '../features/interactionSlice';

export default function RightChatPanel() {
  const data = useSelector((state) => state.interaction);
  const dispatch = useDispatch();
  const [msg, setMsg] = useState('');

  const sendChat = async () => {
    if (!msg.trim()) return;
    dispatch(addChat({ sender: 'user', text: msg }));
    setMsg('');
    dispatch(setLoading(true));
    try {
      const res = await fetch('http://localhost:8000/api/chat', {
        method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: msg, current_state: data })
      });
      const result = await res.json();
      dispatch(addChat({ sender: 'ai', text: result.reply }));
      if (result.updated_state) dispatch(updateBulk(result.updated_state));
    } catch (e) {
      dispatch(addChat({ sender: 'ai', text: 'Error connecting to LangGraph.' }));
    } finally { dispatch(setLoading(false)); }
  };

  return (
    <div className="w-full lg:w-2/5 glass-panel rounded-3xl p-6 flex flex-col h-[600px] shadow-xl">
      <h3 className="text-sm font-medium text-slate-100 border-b border-slate-700/50 pb-4 mb-4">AI Assistant</h3>
      <div className="flex-1 overflow-y-auto space-y-4 pr-2">
        {data.chatHistory.map((c, i) => (
          <div key={i} className={`flex ${c.sender === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div className={`max-w-[85%] p-3 rounded-2xl text-sm ${c.sender === 'user' ? 'bg-indigo-600 text-white rounded-br-none' : 'bg-slate-800 text-slate-300 rounded-bl-none'}`}>{c.text}</div>
          </div>
        ))}
      </div>
      <div className="mt-4 pt-4 border-t border-slate-700/50 flex gap-2">
        <input type="text" className="input-field !rounded-2xl" placeholder="Message AI..." value={msg} onChange={e => setMsg(e.target.value)} onKeyDown={e => e.key === 'Enter' && sendChat()} />
        <button onClick={sendChat} className="bg-indigo-500 hover:bg-indigo-400 text-white px-4 py-3 rounded-2xl">Send</button>
      </div>
    </div>
  );
}""",

    "frontend/src/App.jsx": r"""import React from 'react';
import LeftFormPanel from './components/LeftFormPanel';
import RightChatPanel from './components/RightChatPanel';
export default function App() {
  return (
    <div className="min-h-screen p-6 flex justify-center">
      <div className="w-full max-w-[1200px]">
        <h1 className="text-2xl font-semibold text-white mb-6">Log HCP Interaction</h1>
        <main className="flex flex-col lg:flex-row gap-6"><LeftFormPanel /><RightChatPanel /></main>
      </div>
    </div>
  );
}""",

    "frontend/src/main.jsx": r"""import React from 'react'
import ReactDOM from 'react-dom/client'
import { Provider } from 'react-redux'
import { store } from './app/store'
import App from './App'
import './index.css'
ReactDOM.createRoot(document.getElementById('root')).render(
  <React.StrictMode><Provider store={store}><App /></Provider></React.StrictMode>
)"""
}

# --- File Generation Logic ---
print("🚀 AI-First CRM Setup Script Started...")
for file_path, content in project_files.items():
    # Folder create karna
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    # File write karna
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content.strip())
    print(f"✅ Created: {file_path}")

print("\n🎉 BINGO! Aapka poora project structure aur code ready hai.")
print("\n--- NEXT STEPS ---")
print("1. Backend terminal me: cd backend && pip install -r requirements.txt && export GROQ_API_KEY='apki-key' && uvicorn app.main:app --reload")
print("2. Frontend terminal me: cd frontend && npm install && npm run dev")