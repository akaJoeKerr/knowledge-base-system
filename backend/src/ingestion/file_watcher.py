"""File Watcher - Monitors source directory for changes and triggers updates"""
import asyncio
import aiofiles
from pathlib import Path
from typing import Optional, Callable
from datetime import datetime
import logging

from ..config import settings
from .service import IngestionService


logger = logging.getLogger(__name__)


class FileWatcher:
    """Monitors a directory for file changes and processes them"""

    def __init__(self, watch_dir: str = None, service: IngestionService = None):
        self.watch_dir = Path(watch_dir or settings.source_dir)
        self.service = service or IngestionService()
        self._running = False
        self._task: Optional[asyncio.Task] = None
        self._file_hashes = {}
        self._callbacks = []

    async def start(self, check_interval: int = 5):
        """Start watching the directory for changes

        Args:
            check_interval: Time in seconds between directory scans
        """
        if self._running:
            logger.warning("File watcher is already running")
            return

        # Create directory if it doesn't exist
        self.watch_dir.mkdir(parents=True, exist_ok=True)

        self._running = True
        self._task = asyncio.create_task(self._watch_loop(check_interval))
        logger.info(f"File watcher started on {self.watch_dir}")

    async def stop(self):
        """Stop the file watcher"""
        if not self._running:
            return

        self._running = False

        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass

        logger.info("File watcher stopped")

    async def _watch_loop(self, check_interval: int):
        """Main watch loop that checks for changes"""

        logger.info("Starting file watch loop with %d second interval", check_interval)

        while self._running:
            try:
                await self._scan_and_process()
                await asyncio.sleep(check_interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in watch loop: {e}")
                await asyncio.sleep(check_interval)

    async def scan_once(self):
        """Perform a one-time scan of the directory"""
        if not self.watch_dir.exists():
            logger.warning(f"Watch directory does not exist: {self.watch_dir}")
            return

        return await self._scan_and_process()

    async def _scan_and_process(self):
        """Scan directory for changes and process new/modified files"""

        if not self.watch_dir.exists():
            return

        changes = []

        # Get all supported files
        for file_path in self.watch_dir.rglob("*"):
            if file_path.is_file():
                # Check if file is supported
                if file_path.suffix.lower() not in settings.supported_extensions_list:
                    continue

                # Calculate file hash
                try:
                    current_hash = await self._calculate_hash(file_path)

                    # Check if file is new or modified
                    if file_path not in self._file_hashes:
                        # New file
                        changes.append({
                            "type": "created",
                            "path": str(file_path),
                            "previous_hash": None,
                            "current_hash": current_hash
                        })
                        self._file_hashes[file_path] = current_hash

                    elif self._file_hashes[file_path] != current_hash:
                        # Modified file
                        changes.append({
                            "type": "modified",
                            "path": str(file_path),
                            "previous_hash": self._file_hashes[file_path],
                            "current_hash": current_hash
                        })
                        self._file_hashes[file_path] = current_hash

                except Exception as e:
                    logger.error(f"Error processing file {file_path}: {e}")

        # Check for deleted files
        existing_files = {p for p in self.watch_dir.rglob("*") if p.is_file()
                         and p.suffix.lower() in settings.supported_extensions_list}

        deleted_files = set(self._file_hashes.keys()) - existing_files
        for deleted_path in deleted_files:
            changes.append({
                "type": "deleted",
                "path": str(deleted_path),
                "previous_hash": self._file_hashes[deleted_path],
                "current_hash": None
            })
            del self._file_hashes[deleted_path]

        # Process changes
        for change in changes:
            await self._process_change(change)

        # Notify callbacks
        for callback in self._callbacks:
            if asyncio.iscoroutinefunction(callback):
                await callback(changes)
            else:
                callback(changes)

    async def _calculate_hash(self, file_path: Path) -> str:
        """Simple hash based on file size and modification time"""

        stat = file_path.stat()
        return f"{stat.st_size}:{stat.st_mtime}"

    async def _process_change(self, change: dict):
        """Process a single file change"""

        change_type = change["type"]
        file_path = change["path"]

        try:
            if change_type == "created":
                logger.info(f"File created: {file_path}")
                await self._process_file(file_path)

            elif change_type == "modified":
                logger.info(f"File modified: {file_path}")
                await self._process_file(file_path)

            elif change_type == "deleted":
                logger.info(f"File deleted: {file_path}")
                await self._handle_deletion(file_path)

        except Exception as e:
            logger.error(f"Error processing change {change_type} for {file_path}: {e}")

    async def _process_file(self, file_path: str):
        """Process a file with the ingestion service"""

        result = await self.service.process_file(file_path)

        if result["status"] == "success":
            logger.info(f"Successfully processed file: {file_path}")
        elif result["status"] == "exists":
            logger.info(f"File already exists in database: {file_path}")
        else:
            logger.error(f"Failed to process file {file_path}: {result.get('message')}")

    async def _handle_deletion(self, file_path: str):
        """Handle file deletion (optional: remove from database)"""

        # Optionally, you could implement deletion from the database here
        logger.info(f"File deletion detected: {file_path}")

    def add_callback(self, callback: Callable):
        """Add a callback function to be called when changes are detected

        Args:
            callback: Function that receives list of changes as argument
        """
        self._callbacks.append(callback)

    def remove_callback(self, callback: Callable):
        """Remove a callback function"""
        if callback in self._callbacks:
            self._callbacks.remove(callback)


# Global file watcher instance
file_watcher = FileWatcher()
