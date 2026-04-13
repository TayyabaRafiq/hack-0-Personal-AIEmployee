# MCP Server for Personal AI Employee (Silver Tier)
# Run with: uvicorn mcp_server:app --host 127.0.0.1 --port 8000 --reload
"""
Simple MCP-style API server for external actions:
- POST /send-email    : Simulate sending email
- POST /post-linkedin : Simulate LinkedIn posting
- GET  /health        : Health check
"""

from fastapi import FastAPI
from pydantic import BaseModel
from datetime import datetime
import logging
from pathlib import Path

app = FastAPI(title="AI Employee MCP Server", version="1.0")

LOG_FILE = Path(r"D:\hack-0-Personal-AIEmployee\AI_Employee_Vault\Logs\mcp_actions.log")

logging.basicConfig(level=logging.INFO, format="[%(asctime)s] %(message)s", datefmt="%Y-%m-%d %H:%M:%S")
logger = logging.getLogger("MCPServer")


class EmailRequest(BaseModel):
    to: str
    subject: str
    body: str = ""


class LinkedInRequest(BaseModel):
    content: str


def log_mcp_action(action: str, details: str):
    """Log MCP action to file."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    entry = f"[{timestamp}] {action}: {details}\n"
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(entry)
    logger.info(f"{action}: {details}")


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "online", "service": "AI Employee MCP Server"}


@app.post("/send-email")
def send_email(req: EmailRequest):
    """Simulate sending an email (logs output)."""
    log_mcp_action("EMAIL_SENT", f"To: {req.to} | Subject: {req.subject}")
    return {
        "status": "success",
        "action": "email_sent",
        "to": req.to,
        "subject": req.subject,
        "timestamp": datetime.now().isoformat()
    }


@app.post("/post-linkedin")
def post_linkedin(req: LinkedInRequest):
    """Simulate posting on LinkedIn (logs output)."""
    preview = req.content[:100] + "..." if len(req.content) > 100 else req.content
    log_mcp_action("LINKEDIN_POSTED", preview)
    return {
        "status": "success",
        "action": "linkedin_posted",
        "preview": preview,
        "timestamp": datetime.now().isoformat()
    }


@app.get("/logs")
def get_recent_logs():
    """Return recent MCP action logs."""
    if not LOG_FILE.exists():
        return {"logs": []}
    lines = LOG_FILE.read_text(encoding="utf-8").splitlines()
    return {"logs": lines[-20:]}
