#!/usr/bin/env python3
"""
AI Employee Main Controller - Bronze Tier
Orchestrates the entire workflow: monitoring, processing, and reporting
"""

import subprocess
import sys
from pathlib import Path


def run_task_processor():
    """Run the task processor to handle any files in Needs_Action"""
    print("AI Employee - Running Task Processor...")

    try:
        # Run the task processor
        result = subprocess.run(
            [sys.executable, "AI_Employee_Vault/task_processor.py"],
            capture_output=True,
            text=True,
            cwd=Path.cwd()
        )

        if result.returncode == 0:
            print("[OK] Task processor completed successfully")
            print(result.stdout)
        else:
            print("[ERROR] Task processor failed:")
            print(result.stderr)

    except Exception as e:
        print(f"[ERROR] Error running task processor: {e}")


def main():
    print("AI Employee - Bronze Tier Active")
    print("=" * 40)

    # Process any pending tasks
    run_task_processor()

    print("\nAI Employee operations completed")


if __name__ == "__main__":
    main()