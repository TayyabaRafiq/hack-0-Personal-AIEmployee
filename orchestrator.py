# Silver Tier Orchestrator
# Run with: pm2 start orchestrator.py --interpreter python --name silver-orchestrator
"""
Silver Tier Orchestrator - Fully autonomous AI Employee with:
- Dual folder monitoring (Inbox + Briefings)
- MCP Server integration for external actions
- LinkedIn auto-posting after approval
- Auto-planning, approval workflow, dashboard updates
"""

import os
import sys
import time
import shutil
import logging
import requests
from logging.handlers import RotatingFileHandler
from datetime import datetime
from pathlib import Path

# ============================================================
# Configuration (Absolute Paths)
# ============================================================
PROJECT_ROOT = r"D:\hack-0-Personal-AIEmployee"
VAULT_ROOT = r"D:\hack-0-Personal-AIEmployee\AI_Employee_Vault"

INBOX_DIR = Path(r"D:\hack-0-Personal-AIEmployee\AI_Employee_Vault\Inbox")
BRIEFINGS_DIR = Path(r"D:\hack-0-Personal-AIEmployee\AI_Employee_Vault\Briefings")
NEEDS_ACTION_DIR = Path(r"D:\hack-0-Personal-AIEmployee\AI_Employee_Vault\Needs_Action")
PLANS_DIR = Path(r"D:\hack-0-Personal-AIEmployee\AI_Employee_Vault\Plans")
PENDING_APPROVAL_DIR = Path(r"D:\hack-0-Personal-AIEmployee\AI_Employee_Vault\Pending_Approval")
APPROVED_DIR = Path(r"D:\hack-0-Personal-AIEmployee\AI_Employee_Vault\Approved")
DONE_DIR = Path(r"D:\hack-0-Personal-AIEmployee\AI_Employee_Vault\Done")
LOGS_DIR = Path(r"D:\hack-0-Personal-AIEmployee\AI_Employee_Vault\Logs")
DASHBOARD_FILE = Path(r"D:\hack-0-Personal-AIEmployee\AI_Employee_Vault\Dashboard.md")
ORCHESTRATOR_LOG = Path(r"D:\hack-0-Personal-AIEmployee\orchestrator.log")
CHECK_INTERVAL = 60  # 60 seconds

MCP_SERVER_URL = "http://127.0.0.1:8000"

# Ensure all directories exist
for d in [INBOX_DIR, BRIEFINGS_DIR, NEEDS_ACTION_DIR, PLANS_DIR, PENDING_APPROVAL_DIR, APPROVED_DIR, DONE_DIR, LOGS_DIR]:
    d.mkdir(parents=True, exist_ok=True)


# ============================================================
# Logging Setup (Dual: File + Console, with Rotation + Flush)
# ============================================================
class FlushRotatingFileHandler(RotatingFileHandler):
    """Rotating file handler that flushes after every write for instant visibility."""

    def emit(self, record):
        super().emit(record)
        self.flush()


log_format = logging.Formatter(
    fmt="[%(asctime)s] %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

logger = logging.getLogger("SilverOrchestrator")
logger.setLevel(logging.INFO)

# Handler 1: RotatingFileHandler (writes to orchestrator.log)
file_handler = FlushRotatingFileHandler(
    ORCHESTRATOR_LOG,
    maxBytes=1 * 1024 * 1024,  # 1MB
    backupCount=3,
    encoding="utf-8"
)
file_handler.setFormatter(log_format)
logger.addHandler(file_handler)

# Handler 2: StreamHandler (console output for PM2)
console_handler = logging.StreamHandler(sys.stdout)
console_handler.setFormatter(log_format)
logger.addHandler(console_handler)

# Track processed files to avoid duplicate work
PROCESSED_FILES = set()


# ============================================================
# MCP Server Integration
# ============================================================
def mcp_send_email(to, subject, body):
    """Call MCP server to send an email."""
    try:
        response = requests.post(
            f"{MCP_SERVER_URL}/send-email",
            json={"to": to, "subject": subject, "body": body},
            timeout=10
        )
        if response.status_code == 200:
            logger.info(f"EMAIL SENT via MCP: {subject} -> {to}")
            log_action("EMAIL_SENT", f"{subject} -> {to}")
            return True
        else:
            logger.error(f"MCP email failed: {response.status_code} - {response.text}")
            return False
    except requests.exceptions.ConnectionError:
        logger.warning("MCP server not running - simulating email send")
        log_action("EMAIL_SIMULATED", f"{subject} -> {to} (MCP offline)")
        return True
    except Exception as e:
        logger.error(f"MCP email error: {e}")
        return False


def mcp_post_linkedin(content):
    """Call MCP server to post on LinkedIn."""
    try:
        response = requests.post(
            f"{MCP_SERVER_URL}/post-linkedin",
            json={"content": content},
            timeout=10
        )
        if response.status_code == 200:
            logger.info(f"POSTED TO LINKEDIN via MCP")
            log_action("LINKEDIN_POSTED", content[:100])
            return True
        else:
            logger.error(f"MCP LinkedIn post failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        logger.warning("MCP server not running - simulating LinkedIn post")
        log_action("LINKEDIN_SIMULATED", content[:100])
        return True
    except Exception as e:
        logger.error(f"MCP LinkedIn error: {e}")
        return False


# ============================================================
# Folder Monitoring
# ============================================================
def load_processed_files():
    """Load already-processed files from Done/, Approved/, Plans/, Inbox/, and Briefings/."""
    processed = set()
    for directory in [DONE_DIR, APPROVED_DIR, PLANS_DIR, INBOX_DIR, BRIEFINGS_DIR]:
        if directory.exists():
            for f in directory.iterdir():
                if f.is_file():
                    processed.add(f.name)
    return processed


def scan_inbox():
    """Return list of .md files in Inbox/ that haven't been processed."""
    if not INBOX_DIR.exists():
        return []
    return [
        f for f in sorted(INBOX_DIR.iterdir())
        if f.is_file() and f.suffix in (".md", ".markdown", ".txt") and f.name not in PROCESSED_FILES
    ]


def scan_briefings():
    """Return list of .md files in Briefings/ that haven't been processed."""
    if not BRIEFINGS_DIR.exists():
        return []
    return [
        f for f in sorted(BRIEFINGS_DIR.iterdir())
        if f.is_file() and f.suffix in (".md", ".markdown", ".txt") and f.name not in PROCESSED_FILES
    ]


def get_new_files_in_needs_action():
    """Return list of new .md files in Needs_Action/ that haven't been processed."""
    if not NEEDS_ACTION_DIR.exists():
        return []
    return [
        f for f in sorted(NEEDS_ACTION_DIR.iterdir())
        if f.is_file() and f.suffix == ".md" and f.name not in PROCESSED_FILES
    ]


def move_to_needs_action(filepath, source_dir):
    """Move a file from source directory to Needs_Action/."""
    try:
        source = source_dir / filepath.name
        if not source.exists():
            logger.warning(f"Source file not found: {source}")
            return None

        dest = NEEDS_ACTION_DIR / filepath.name
        counter = 1
        while dest.exists():
            dest = NEEDS_ACTION_DIR / f"{filepath.stem}_{counter}{filepath.suffix}"
            counter += 1

        shutil.move(str(source), str(dest))
        logger.info(f"MOVED from {source_dir.name} to Needs_Action: {filepath.name}")
        log_action(f"MOVED_FROM_{source_dir.name.upper()}", filepath.name)
        return dest
    except Exception as e:
        logger.error(f"Failed to move {filepath.name}: {e}")
        return None


# ============================================================
# Task Processing Pipeline
# ============================================================
def parse_frontmatter(filepath):
    """Parse YAML-like frontmatter from a markdown file."""
    metadata = {}
    try:
        content = filepath.read_text(encoding="utf-8")
        if content.startswith("---"):
            parts = content.split("---", 2)
            if len(parts) >= 3:
                for line in parts[1].strip().splitlines():
                    if ":" in line:
                        key, value = line.split(":", 1)
                        metadata[key.strip()] = value.strip()
    except Exception as e:
        logger.error(f"Failed to parse frontmatter for {filepath.name}: {e}")
    return metadata


def generate_plan(filepath, metadata):
    """Create a Plan.md file in Plans/ folder for the given task."""
    try:
        plan_filename = f"Plan_{filepath.stem}.md"
        plan_path = PLANS_DIR / plan_filename
        counter = 1
        while plan_path.exists():
            plan_filename = f"Plan_{filepath.stem}_{counter}.md"
            plan_path = PLANS_DIR / plan_filename
            counter += 1

        task_type = metadata.get("type", "unknown")
        priority = metadata.get("priority", "medium")
        subject = metadata.get("subject", filepath.stem)

        plan_content = f"""---
plan_for: {filepath.name}
type: {task_type}
priority: {priority}
status: drafted
created: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
---

# Plan: {subject}

## Objective
Process and complete the task: {subject}

## Steps

- [ ] Step 1: Review task details
- [ ] Step 2: Execute primary action
- [ ] Step 3: Verify completion
- [ ] Step 4: Mark as done

## Required Tools
- Specify tools/resources needed

## Approval Needs
- [ ] Requires approval? No

## Notes
<!-- Auto-generated plan -->
"""
        plan_path.write_text(plan_content, encoding="utf-8")
        logger.info(f"Plan created: {plan_filename}")
        log_action("PLAN_CREATED", plan_filename)
        return plan_path
    except Exception as e:
        logger.error(f"Failed to create plan for {filepath.name}: {e}")
        return None


def needs_approval(metadata, plan_path):
    """Determine if task requires approval before execution."""
    if plan_path and plan_path.exists():
        try:
            content = plan_path.read_text(encoding="utf-8")
            if "Requires approval? Yes" in content:
                return True
        except Exception:
            pass
    if metadata.get("priority", "").lower() == "high":
        return True
    return False


def move_file(filepath, source_dir, dest_dir):
    """Safely move a file from source to destination directory."""
    try:
        source = source_dir / filepath.name
        if not source.exists():
            logger.warning(f"Source file not found: {source}")
            return False
        dest = dest_dir / filepath.name
        counter = 1
        while dest.exists():
            dest = dest_dir / f"{filepath.stem}_{counter}{filepath.suffix}"
            counter += 1

        shutil.move(str(source), str(dest))
        logger.info(f"Moved {filepath.name} to {dest_dir.name}/")
        log_action(f"MOVED_TO_{dest_dir.name.upper()}", filepath.name)
        return dest
    except Exception as e:
        logger.error(f"Failed to move {filepath.name}: {e}")
        return False


def check_if_approved(filepath):
    """Check if the file has been approved (exists in Approved/)."""
    return (APPROVED_DIR / filepath.name).exists()


def execute_action(filepath, metadata):
    """Execute the task based on its type, using MCP for external actions."""
    task_type = metadata.get("type", "unknown").lower()
    subject = metadata.get("subject", filepath.stem)

    try:
        if task_type == "email":
            logger.info(f"Processing email task: {subject}")
            # Use MCP to send email
            to_addr = metadata.get("to", "user@example.com")
            body = metadata.get("body", f"Automated response for: {subject}")
            mcp_send_email(to_addr, subject, body)

        elif task_type == "linkedin":
            logger.info(f"Posting to LinkedIn: {subject}")
            content = metadata.get("content", f"Update: {subject}")
            mcp_post_linkedin(content)

        elif task_type == "briefing":
            logger.info(f"Processing briefing: {subject}")
            log_action("BRIEFING_PROCESSED", subject)

        else:
            logger.info(f"Executing action: {subject}")
            log_action("ACTION_EXECUTED", subject)

        return True
    except Exception as e:
        logger.error(f"Action failed for {filepath.name}: {e}")
        log_action("ACTION_FAILED", f"{filepath.name}: {e}")
        return False


def auto_post_linkedin_after_approval(filepath, metadata):
    """Trigger LinkedIn auto-post after a task is approved."""
    logger.info(f"Triggering LinkedIn auto-post for: {filepath.name}")
    content = metadata.get("content", f"Task completed: {metadata.get('subject', filepath.stem)}")
    success = mcp_post_linkedin(content)
    if success:
        log_action("LINKEDIN_AUTO_POSTED", filepath.name)
    return success


def process_file(filepath):
    """Full processing pipeline for a single file."""
    logger.info(f"Processing: {filepath.name}")

    # 1. Parse metadata
    metadata = parse_frontmatter(filepath)

    # 2. Generate plan
    plan_path = generate_plan(filepath, metadata)

    # 3. Check if approval needed
    if needs_approval(metadata, plan_path):
        logger.info(f"Approval required for: {filepath.name}")
        moved = move_file(filepath, NEEDS_ACTION_DIR, PENDING_APPROVAL_DIR)
        if not moved:
            return

        PROCESSED_FILES.add(filepath.name)

        # Poll for approval (max 1 hour)
        max_wait = 3600
        waited = 0
        while waited < max_wait:
            time.sleep(CHECK_INTERVAL)
            waited += CHECK_INTERVAL
            if check_if_approved(filepath):
                logger.info(f"Approved: {filepath.name}")
                log_action("APPROVED", filepath.name)

                approved_path = APPROVED_DIR / filepath.name
                if approved_path.exists():
                    # Check for LinkedIn auto-post
                    if metadata.get("type", "").lower() == "linkedin":
                        auto_post_linkedin_after_approval(approved_path, metadata)

                    success = execute_action(approved_path, metadata)
                    if success:
                        move_file(approved_path, APPROVED_DIR, DONE_DIR)
                break
        else:
            logger.warning(f"Approval timeout: {filepath.name}")
            log_action("APPROVAL_TIMEOUT", filepath.name)
    else:
        # No approval needed
        logger.info(f"No approval needed: {filepath.name}")
        success = execute_action(filepath, metadata)
        if success:
            move_file(filepath, NEEDS_ACTION_DIR, DONE_DIR)
            PROCESSED_FILES.add(filepath.name)

    # 4. Update dashboard
    update_dashboard()


# ============================================================
# Dashboard
# ============================================================
def update_dashboard():
    """Update Dashboard.md with current stats and recent activity."""
    try:
        inbox_count = len(list(INBOX_DIR.iterdir())) if INBOX_DIR.exists() else 0
        briefings_count = len(list(BRIEFINGS_DIR.iterdir())) if BRIEFINGS_DIR.exists() else 0
        needs_action_count = len(list(NEEDS_ACTION_DIR.iterdir())) if NEEDS_ACTION_DIR.exists() else 0
        pending_count = len(list(PENDING_APPROVAL_DIR.iterdir())) if PENDING_APPROVAL_DIR.exists() else 0
        approved_count = len(list(APPROVED_DIR.iterdir())) if APPROVED_DIR.exists() else 0
        done_count = len(list(DONE_DIR.iterdir())) if DONE_DIR.exists() else 0
        plans_count = len(list(PLANS_DIR.iterdir())) if PLANS_DIR.exists() else 0

        recent_logs = get_recent_logs(5)
        activity_text = "\n".join(recent_logs) if recent_logs else "No recent activity."

        dashboard_content = f"""# AI Employee Dashboard - Silver Tier

## System Status

| Component              | Status                     |
|------------------------|----------------------------|
| Tier                   | Silver Completed           |
| Watchers               | 2 (Inbox + Briefings)      |
| MCP Server             | {check_mcp_status()}              |
| LinkedIn Auto-Post     | Ready                      |
| Orchestrator           | Running (PM2)              |

## Quick Stats

| Metric                | Count |
|-----------------------|-------|
| Inbox                 | {inbox_count}     |
| Briefings             | {briefings_count}     |
| Needs Action          | {needs_action_count}     |
| Pending Approvals     | {pending_count}     |
| Approved              | {approved_count}     |
| Completed (Done)      | {done_count}     |
| Active Plans          | {plans_count}     |

## Recent Activity (Last 5)

{activity_text}

---
Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        DASHBOARD_FILE.write_text(dashboard_content, encoding="utf-8")
        logger.info("Dashboard updated")
        log_action("DASHBOARD_UPDATED", "Dashboard refreshed")
    except Exception as e:
        logger.error(f"Failed to update dashboard: {e}")


def check_mcp_status():
    """Check if MCP server is running."""
    try:
        response = requests.get(f"{MCP_SERVER_URL}/health", timeout=3)
        return "Online" if response.status_code == 200 else "Offline"
    except Exception:
        return "Offline (simulated mode)"


# ============================================================
# Log Helpers
# ============================================================
def get_recent_logs(count=5):
    """Get the last N entries from orchestrator.log."""
    try:
        if not ORCHESTRATOR_LOG.exists():
            return []
        lines = ORCHESTRATOR_LOG.read_text(encoding="utf-8").splitlines()
        return lines[-count:] if len(lines) >= count else lines
    except Exception:
        return []


def log_action(action_type, message):
    """Log an action with timestamp to orchestrator.log and action_log.md."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    logger.info(f"{action_type}: {message}")

    action_log = LOGS_DIR / "action_log.md"
    entry = f"- [{timestamp}] **{action_type}**: {message}\n"

    if not action_log.exists():
        action_log.write_text("# Action Log\n\n", encoding="utf-8")

    with open(action_log, "a", encoding="utf-8") as f:
        f.write(entry)


# ============================================================
# Main Loop
# ============================================================
def main():
    """Main orchestrator loop."""
    logger.info("=" * 60)
    logger.info("Silver Tier Orchestrator starting...")
    logger.info(f"Vault Root: {VAULT_ROOT}")
    logger.info(f"Watchers: Inbox + Briefings")
    logger.info(f"MCP Server: {MCP_SERVER_URL}")
    logger.info(f"Check Interval: {CHECK_INTERVAL}s")
    logger.info("=" * 60)

    global PROCESSED_FILES
    PROCESSED_FILES = load_processed_files()
    logger.info(f"Loaded {len(PROCESSED_FILES)} processed files")

    # Scan folders on startup for any missed files
    for folder, folder_name in [(INBOX_DIR, "Inbox"), (BRIEFINGS_DIR, "Briefings")]:
        files = [f for f in folder.iterdir() if f.is_file() and f.name not in PROCESSED_FILES] if folder.exists() else []
        if files:
            logger.info(f"Found {len(files)} unprocessed file(s) in {folder_name} on startup")
            for f in files:
                dest = move_to_needs_action(f, folder)
                if dest:
                    PROCESSED_FILES.add(f.name)

    # Initial dashboard update
    update_dashboard()

    while True:
        try:
            # STEP 1: Scan Inbox
            inbox_files = scan_inbox()
            if inbox_files:
                logger.info(f"Inbox scan: {len(inbox_files)} new file(s) detected")
                for f in inbox_files:
                    dest = move_to_needs_action(f, INBOX_DIR)
                    if dest:
                        PROCESSED_FILES.add(f.name)

            # STEP 2: Scan Briefings
            briefings_files = scan_briefings()
            if briefings_files:
                logger.info(f"Briefings scan: {len(briefings_files)} new file(s) detected")
                for f in briefings_files:
                    dest = move_to_needs_action(f, BRIEFINGS_DIR)
                    if dest:
                        PROCESSED_FILES.add(f.name)

            # STEP 3: Process Needs_Action
            needs_action_files = get_new_files_in_needs_action()
            if needs_action_files:
                logger.info(f"Needs_Action: {len(needs_action_files)} file(s) to process")
                for filepath in needs_action_files:
                    try:
                        process_file(filepath)
                    except Exception as e:
                        logger.error(f"Error processing {filepath.name}: {e}")
                        log_action("PROCESSING_ERROR", f"{filepath.name}: {e}")

            if not inbox_files and not briefings_files and not needs_action_files:
                logger.info(f"[{datetime.now().strftime('%H:%M:%S')}] No new files")

            # STEP 4: Always update dashboard every cycle
            update_dashboard()

            logger.info(f"Next check in {CHECK_INTERVAL}s...\n")
            time.sleep(CHECK_INTERVAL)

        except KeyboardInterrupt:
            logger.info("Stopped by user")
            sys.exit(0)
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
            time.sleep(CHECK_INTERVAL)


if __name__ == "__main__":
    main()
