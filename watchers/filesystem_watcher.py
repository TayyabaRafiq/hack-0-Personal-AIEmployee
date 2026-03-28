import os
import shutil
import time
from datetime import datetime
from pathlib import Path

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

VAULT_ROOT = Path(__file__).parent.parent / "AI_Employee_Vault"
INBOX = VAULT_ROOT / "Inbox"
NEEDS_ACTION = VAULT_ROOT / "Needs_Action"


class InboxHandler(FileSystemEventHandler):
    def on_created(self, event):
        if event.is_directory:
            return

        src_path = Path(event.src_path)

        # Ignore hidden/temp files
        if src_path.name.startswith(".") or src_path.suffix == ".tmp":
            return

        print(f"[{_now()}] DETECTED: {src_path.name}")
        time.sleep(0.5)  # Brief wait to ensure file is fully written

        dest_path = NEEDS_ACTION / src_path.name
        shutil.move(str(src_path), str(dest_path))
        print(f"[{_now()}] MOVED:    {src_path.name} → Needs_Action/")

        _write_metadata(src_path.name)
        print(f"[{_now()}] METADATA: {src_path.stem}_meta.md created in Needs_Action/")


def _write_metadata(filename: str):
    meta_path = NEEDS_ACTION / f"{Path(filename).stem}_meta.md"
    content = f"""---
type: inbox_file
source: Inbox
original_filename: {filename}
status: pending
created: {_now()}
---
"""
    meta_path.write_text(content, encoding="utf-8")


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def main():
    INBOX.mkdir(parents=True, exist_ok=True)
    NEEDS_ACTION.mkdir(parents=True, exist_ok=True)

    print(f"[{_now()}] AI Employee Watcher started.")
    print(f"[{_now()}] Monitoring: {INBOX}")
    print(f"[{_now()}] Output:     {NEEDS_ACTION}")
    print(f"[{_now()}] Waiting for files... (Ctrl+C to stop)\n")

    observer = Observer()
    observer.schedule(InboxHandler(), str(INBOX), recursive=False)
    observer.start()

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        observer.stop()
        print(f"\n[{_now()}] Watcher stopped.")

    observer.join()


if __name__ == "__main__":
    main()
