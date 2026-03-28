---
type: logging_guideline
version: 1.0
created: 2026-03-28
---

# Logging System Guidelines

## Lifecycle Stages

Every task must be tracked through these stages:

| Stage | Trigger | Log Entry |
|-------|---------|-----------|
| **Created** | Task arrives in Inbox | Record source file, timestamp |
| **Pending** | Moved to Needs_Action | Awaiting processing |
| **Processing** | Plan created | Link to plan file |
| **Draft Created** | Output generated | Link to output file |
| **Approved** | Human approval received | Record approval |
| **Completed** | Moved to Done | Final status |

## Log File Format

```markdown
### [task_name]

| Stage | Timestamp | Status | Notes |
|-------|-----------|--------|-------|
| **Created** | YYYY-MM-DD HH:MM:SS | Description | Notes |
| **Pending** | YYYY-MM-DD | Description | Notes |
| **Processing** | YYYY-MM-DD | Description | Notes |
| **Approved** | YYYY-MM-DD | Description | Notes |
| **Completed** | YYYY-MM-DD | Description | Notes |
```

## Rules

1. **Always update logs** after each stage change
2. **Final log update** required when task moves to Done
3. **Include timestamps** for all stage transitions
4. **Link all related files** (plans, drafts, outputs)
5. **Mark blocked tasks** with reason and status

## File Naming

- Daily logs: `YYYY-MM-DD_actions.log`
- Location: `AI_Employee_Vault/Logs/`

---
*Per Company Handbook v2026-Bronze*
