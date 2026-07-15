from fastapi import FastAPI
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