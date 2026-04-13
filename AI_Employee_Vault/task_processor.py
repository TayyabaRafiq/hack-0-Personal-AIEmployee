#!/usr/bin/env python3
"""
Task Processor for AI Employee - Bronze Tier
Processes files in Needs_Action folder and creates Plan files in Plans folder
"""

import os
import json
from pathlib import Path
from datetime import datetime
import re
import sys


def process_needs_action_folder():
    """Process all files in the Needs_Action folder"""
    vault_root = Path(__file__).parent  # AI_Employee_Vault is already the parent
    needs_action_dir = vault_root / "Needs_Action"
    plans_dir = vault_root / "Plans"

    # Create Plans directory if it doesn't exist
    plans_dir.mkdir(exist_ok=True)

    # Find all task files (excluding metadata files)
    task_files = []
    for file_path in needs_action_dir.iterdir():
        if file_path.is_file() and not file_path.name.endswith('_meta.md'):
            task_files.append(file_path)

    if not task_files:
        print("No task files found in Needs_Action folder.")
        return

    print(f"Found {len(task_files)} task file(s) to process...")

    for task_file in task_files:
        process_task_file(task_file)


def process_task_file(task_file_path):
    """Process a single task file and create a corresponding Plan"""
    vault_root = Path(__file__).parent  # AI_Employee_Vault is already the parent
    needs_action_dir = vault_root / "Needs_Action"
    plans_dir = vault_root / "Plans"

    # Read the task file content
    try:
        with open(task_file_path, 'r', encoding='utf-8') as f:
            task_content = f.read().strip()
    except Exception as e:
        print(f"Error reading {task_file_path}: {e}")
        return

    # Look for corresponding metadata file
    meta_file_path = needs_action_dir / f"{task_file_path.stem}_meta.md"
    metadata = {}
    if meta_file_path.exists():
        try:
            with open(meta_file_path, 'r', encoding='utf-8') as f:
                meta_content = f.read()
                # Extract metadata from YAML frontmatter
                metadata = extract_yaml_frontmatter(meta_content)
        except Exception as e:
            print(f"Error reading metadata {meta_file_path}: {e}")

    # Generate plan based on task content and metadata
    plan_content = generate_plan(task_file_path.name, task_content, metadata)

    # Create plan file in Plans folder
    plan_filename = f"{task_file_path.stem}_plan.md"
    plan_file_path = plans_dir / plan_filename

    try:
        with open(plan_file_path, 'w', encoding='utf-8') as f:
            f.write(plan_content)
        print(f"Created plan: {plan_file_path}")

        # Update dashboard
        update_dashboard()

    except Exception as e:
        print(f"Error writing plan {plan_file_path}: {e}")


def extract_yaml_frontmatter(content):
    """Extract YAML frontmatter from content"""
    import yaml

    # Look for YAML frontmatter between --- markers
    if content.startswith('---'):
        try:
            end_pos = content.find('---', 3)
            if end_pos != -1:
                yaml_str = content[3:end_pos].strip()
                return yaml.safe_load(yaml_str) or {}
        except:
            pass

    return {}


def generate_plan(task_filename, task_content, metadata):
    """Generate a plan based on the task content and metadata"""
    current_timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Determine objective based on task content
    if not task_content or task_content.isspace():
        objective = f"Process undefined task from {task_filename}"
    else:
        # Take first 100 characters or first sentence as objective
        if '.' in task_content[:100]:
            objective = task_content[:task_content.find('.', 100) + 1].strip()
        else:
            objective = task_content[:100].strip()
            if len(task_content) > 100:
                objective += "..."

    # Generate steps based on content
    steps = generate_steps_from_content(task_content, metadata)

    # Generate expected outcome
    if not task_content or task_content.isspace():
        expected_outcome = f"Complete undefined task from {task_filename} according to Company Handbook guidelines."
    else:
        expected_outcome = f"Complete the task described in {task_filename} according to Company Handbook guidelines."

    # Generate notes
    notes = f"Original task file: {task_filename}\n"
    if metadata:
        # Convert datetime objects to strings for JSON serialization
        safe_metadata = {}
        for k, v in metadata.items():
            if isinstance(v, datetime):
                safe_metadata[k] = v.isoformat()
            else:
                safe_metadata[k] = v
        notes += f"Metadata: {json.dumps(safe_metadata, indent=2)}\n"
    notes += "Following rules defined in Company_Handbook.md\n"

    # Format the plan
    plan = f"""---
status: pending
created: {current_timestamp}
source_task: {task_filename}
---

## Objective
{objective}

## Steps
{steps}

## Expected Outcome
{expected_outcome}

## Notes
{notes}"""

    return plan


def generate_steps_from_content(content, metadata):
    """Generate steps based on content and metadata"""
    steps = []

    if not content or content.isspace():
        # If content is empty, create a generic step
        steps.append("- [ ] Analyze task requirements and determine appropriate action")
        steps.append("- [ ] Follow Company Handbook approval rules if needed")
        steps.append("- [ ] Execute task and document results")
    else:
        # Try to extract potential steps from the content
        content_lower = content.lower()

        # Check for common action indicators
        if 'email' in content_lower:
            steps.append("- [ ] Draft email according to requirements")
        if 'payment' in content_lower or 'pay' in content_lower:
            steps.append("- [ ] Create Pending_Approval file for payment > $50 if applicable")
        if 'social' in content_lower or 'post' in content_lower:
            steps.append("- [ ] Prepare social media post for human approval")
        if 'urgent' in content_lower:
            steps.append("- [ ] Flag as URGENT per Company Handbook")

        # If no specific steps were identified, add generic ones
        if not steps:
            steps.append("- [ ] Analyze the task requirements")
            steps.append("- [ ] Follow Company Handbook approval rules if needed")
            steps.append("- [ ] Execute the task appropriately")

    # Join steps with newline
    return '\n'.join(steps)


def update_dashboard():
    """Update the dashboard with current stats"""
    vault_root = Path(__file__).parent  # AI_Employee_Vault is already the parent
    dashboard_path = vault_root / "Dashboard.md"

    # Count items in various folders
    needs_action_count = count_files_excluding_meta(vault_root / "Needs_Action")
    pending_approval_count = count_files_excluding_meta(vault_root / "Pending_Approval")

    # Read current dashboard
    if dashboard_path.exists():
        with open(dashboard_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Update stats
        content = re.sub(r'- Needs Action: \d+ items', f'- Needs Action: {needs_action_count} items', content)
        content = re.sub(r'- Pending Approvals: \d+', f'- Pending Approvals: {pending_approval_count}', content)

        # Update last updated
        current_time = datetime.now().strftime("%Y-%m-%d")
        content = re.sub(r'last_updated: \d{4}-\d{2}-\d{2}', f'last_updated: {current_time}', content)

        # Add recent activity if there's a placeholder
        if '- [ ] No activity yet' in content:
            content = content.replace('- [ ] No activity yet', f'- [ ] New plan created at {datetime.now().strftime("%H:%M")}')

        with open(dashboard_path, 'w', encoding='utf-8') as f:
            f.write(content)
    else:
        # Create a basic dashboard if it doesn't exist
        dashboard_content = f"""---
title: AI Employee Dashboard
last_updated: {datetime.now().strftime("%Y-%m-%d")}
status: active
---

# 🚀 AI Employee Dashboard (Bronze Tier)

## Quick Stats
- Bank Balance: $0 (update manually)
- Needs Action: {needs_action_count} items
- Pending Approvals: {pending_approval_count}

## Recent Activity
- [ ] New plan created at {datetime.now().strftime("%H:%M")}

## Next Monday Briefing
Will be generated automatically after Silver/Gold.
"""
        with open(dashboard_path, 'w', encoding='utf-8') as f:
            f.write(dashboard_content)


def count_files_excluding_meta(directory):
    """Count files in directory excluding metadata files"""
    if not directory.exists():
        return 0

    count = 0
    for item in directory.iterdir():
        if item.is_file() and not item.name.endswith('_meta.md'):
            count += 1
    return count


if __name__ == "__main__":
    print("AI Employee Task Processor - Bronze Tier")
    print("=" * 50)
    process_needs_action_folder()
    print("Processing complete.")