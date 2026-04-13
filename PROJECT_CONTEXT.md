# 🤖 Project Context — Personal AI Employee

## 📌 Overview
This is a Personal AI Employee system built as part of a Hackathon project.

The goal is to create an autonomous AI system that can:
- Receive tasks
- Plan actions
- Request approvals
- Execute tasks via external tools (MCP)

---

## 🧠 System Architecture

Inbox → Needs_Action → Plans → Pending_Approval → Approved/Rejected → Done

---

## ⚙️ Core Components

### 1. Python Orchestrator
- Runs continuously (PM2)
- Monitors folders (Inbox, Briefings)
- Moves files through workflow
- Triggers AI processing

### 2. AI Agent (Brain)
- Reads tasks from Needs_Action
- Generates structured Plan.md files
- Decides next actions
- Updates Dashboard

### 3. MCP Server (FastAPI)
- Handles external actions:
  - Send Email
  - Post on LinkedIn
- Provides API endpoints for orchestrator

### 4. Obsidian Vault Structure
- Inbox (new tasks)
- Needs_Action (processing queue)
- Plans (AI-generated plans)
- Pending_Approval (waiting human input)
- Approved / Rejected
- Done (completed tasks)
- Logs (activity tracking)
- Dashboard.md (system status)

---

## 📜 Rules

- Always follow Company_Handbook.md
- Never overwrite existing files
- Always create structured Plan files
- Maintain clear logging of actions
- Respect human approval workflow

---

## 🧑‍💻 AI Role

Act as an autonomous AI Employee:

1. Read incoming tasks
2. Analyze requirements
3. Create execution plan
4. Wait for approval if needed
5. Execute via MCP if approved
6. Update logs and dashboard

---

## 🎯 Current Progress

✅ Bronze Tier Completed  
✅ Silver Tier Completed  
🚀 Starting Gold Tier

---

## ⚠️ Notes for AI

- Do not assume missing data
- Keep responses structured
- Use clear step-by-step reasoning
- Maintain system consistency