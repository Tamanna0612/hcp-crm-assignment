# 🚀 AI-First HCP CRM

An intelligent Customer Relationship Management (CRM) system designed for the Life Sciences sector. This application leverages an AI Agent built with LangGraph and Groq to automate interaction logging, extract critical entities, and suggest follow-up tasks seamlessly from natural language.

## ✨ Features
* **Conversational AI Logging:** Automatically extracts HCP names, topics discussed, and sentiments directly from chat input.
* **Smart Task Generation:** The AI agent triggers specific tools to suggest follow-up actions (e.g., scheduling meetings, sending clinical trials) based on context.
* **Modern UI/UX:** A clean, minimalist, and highly responsive frontend interface.
* **Robust State Management:** Seamless synchronization between the AI chat panel and the structured interaction form.

## 🛠️ Tech Stack
* **Frontend:** React.js, Vite, Node.js
* **Backend:** Python, FastAPI, Uvicorn
* **AI & Agentic Framework:** LangGraph, Groq API (LLaMA-3.3-70b-versatile)

## 📸 Interface Preview
![CRM UI Preview]<img width="1917" height="885" alt="Screenshot 2026-07-15 001438" src="https://github.com/user-attachments/assets/1f42250c-a726-40b2-9cdf-59288a9995ca" />

*(Note: Replace this image with your actual UI screenshot)*

## 🚀 Getting Started (Local/Codespace Setup)

Follow these steps to run the project on your local machine or GitHub Codespaces:

### 1. Backend Setup
Open a terminal and navigate to the backend directory:
```bash
cd backend

# Activate virtual environment (if not already active)
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set your Groq API Key
export GROQ_API_KEY="your_groq_api_key_here"

# Start the FastAPI server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload<img width="1917" height="885" alt="Screenshot 2026-07-15 001438" src="https://github.com/user-attachments/assets/3489292b-fae4-4669-b048-5101f8558e67" />
