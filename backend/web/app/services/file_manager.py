import os
import shutil
import logging
import asyncio
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

UPLOAD_DIR = Path(__file__).parent.parent.parent / "uploads"
ARCHIVE_DIR = UPLOAD_DIR / "archive"
ARCHIVE_RETENTION_HOURS = 24

MEMORY_THRESHOLD_MB = 100
ALERT_THRESHOLD_MB = 150


class FileOperationResult(Enum):
    SUCCESS = "success"
    NOT_FOUND = "not_found"
    ARCHIVED = "archived"
    ERROR = "error"


@dataclass
class FileOperation:
    operation: str
    filename: str
    result: FileOperationResult
    timestamp: datetime
    error_message: Optional[str] = None
    archive_path: Optional[str] = None


class FileManager:
    def __init__(self):
        self.upload_dir = UPLOAD_DIR
        self.archive_dir = ARCHIVE_DIR
        self._ensure_directories()
        self._operation_log: list[FileOperation] = []
    
    def _ensure_directories(self):
        self.upload_dir.mkdir(exist_ok=True)
        self.archive_dir.mkdir(exist_ok=True)
        logger.info(f"FileManager initialized: upload_dir={self.upload_dir}, archive_dir={self.archive_dir}")
    
    def _log_operation(self, operation: FileOperation):
        self._operation_log.append(operation)
        if operation.result == FileOperation.ERROR:
            logger.error(f"File operation failed: {operation.operation} - {operation.filename} - {operation.error_message}")
        else:
            logger.info(f"File operation: {operation.operation} - {operation.filename} - {operation.result.value}")
    
    def archive_file(self, filename: str) -> FileOperation:
        if not filename:
            return FileOperation(
                operation="archive",
                filename="",
                result=FileOperation.NOT_FOUND,
                timestamp=datetime.now(),
                error_message="Empty filename provided"
            )
        
        if filename.startswith("/uploads/"):
            filename = filename[9:]
        
        source_path = self.upload_dir / filename
        
        if not source_path.exists():
            logger.warning(f"File not found for archiving: {source_path}")
            return FileOperation(
                operation="archive",
                filename=filename,
                result=FileOperation.NOT_FOUND,
                timestamp=datetime.now(),
                error_message="File does not exist"
            )
        
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            archived_name = f"{timestamp}_{filename}"
            archive_path = self.archive_dir / archived_name
            
            shutil.copy2(source_path, archive_path)
            
            metadata_path = archive_path.with_suffix(".meta")
            metadata_content = f"""original_filename={filename}
archived_at={datetime.now().isoformat()}
expires_at={(datetime.now() + timedelta(hours=ARCHIVE_RETENTION_HOURS)).isoformat()}
source_operation=cover_image_update
"""
            metadata_path.write_text(metadata_content, encoding='utf-8')
            
            logger.info(f"File archived: {filename} -> {archive_path}")
            return FileOperation(
                operation="archive",
                filename=filename,
                result=FileOperation.ARCHIVED,
                timestamp=datetime.now(),
                archive_path=str(archive_path)
            )
        except Exception as e:
            logger.error(f"Failed to archive file {filename}: {e}")
            return FileOperation(
                operation="archive",
                filename=filename,
                result=FileOperation.ERROR,
                timestamp=datetime.now(),
                error_message=str(e)
            )
    
    def delete_file(self, filename: str, skip_archive: bool = False) -> FileOperation:
        if not filename:
            return FileOperation(
                operation="delete",
                filename="",
                result=FileOperation.NOT_FOUND,
                timestamp=datetime.now(),
                error_message="Empty filename provided"
            )
        
        if filename.startswith("/uploads/"):
            filename = filename[9:]
        
        file_path = self.upload_dir / filename
        
        if not file_path.exists():
            logger.warning(f"File not found for deletion: {file_path}")
            return FileOperation(
                operation="delete",
                filename=filename,
                result=FileOperation.NOT_FOUND,
                timestamp=datetime.now()
            )
        
        try:
            if not skip_archive:
                archive_result = self.archive_file(filename)
                if archive_result.result == FileOperation.ERROR:
                    logger.warning(f"Archive failed, proceeding with deletion anyway: {filename}")
            
            file_path.unlink()
            logger.info(f"File deleted: {filename}")
            
            operation = FileOperation(
                operation="delete",
                filename=filename,
                result=FileOperation.SUCCESS,
                timestamp=datetime.now()
            )
            self._log_operation(operation)
            return operation
        except Exception as e:
            logger.error(f"Failed to delete file {filename}: {e}")
            operation = FileOperation(
                operation="delete",
                filename=filename,
                result=FileOperation.ERROR,
                timestamp=datetime.now(),
                error_message=str(e)
            )
            self._log_operation(operation)
            return operation
    
    def update_cover_image(self, old_cover: Optional[str], new_cover: Optional[str]) -> dict:
        results = {
            "old_cover_deleted": False,
            "old_cover_archived": False,
            "errors": []
        }
        
        if old_cover and old_cover != new_cover:
            delete_result = self.delete_file(old_cover)
            results["old_cover_deleted"] = delete_result.result == FileOperation.SUCCESS
            results["old_cover_archived"] = delete_result.result in [FileOperation.SUCCESS, FileOperation.ARCHIVED]
            if delete_result.result == FileOperation.ERROR:
                results["errors"].append(f"Failed to delete old cover: {delete_result.error_message}")
        
        return results
    
    def cleanup_expired_archives(self) -> dict:
        results = {
            "total_checked": 0,
            "deleted": 0,
            "errors": []
        }
        
        if not self.archive_dir.exists():
            return results
        
        cutoff_time = datetime.now() - timedelta(hours=ARCHIVE_RETENTION_HOURS)
        
        for meta_file in self.archive_dir.glob("*.meta"):
            results["total_checked"] += 1
            
            try:
                content = meta_file.read_text(encoding='utf-8')
                expires_at = None
                
                for line in content.split('\n'):
                    if line.startswith('expires_at='):
                        expires_at_str = line.split('=', 1)[1]
                        expires_at = datetime.fromisoformat(expires_at_str)
                        break
                
                if expires_at and datetime.now() > expires_at:
                    archive_file = meta_file.with_suffix("")
                    if archive_file.exists():
                        archive_file.unlink()
                        results["deleted"] += 1
                        logger.info(f"Deleted expired archive: {archive_file.name}")
                    
                    meta_file.unlink()
                    
            except Exception as e:
                error_msg = f"Error processing {meta_file.name}: {e}"
                results["errors"].append(error_msg)
                logger.error(error_msg)
        
        return results
    
    def get_orphaned_files(self, referenced_files: set[str]) -> list[str]:
        orphaned = []
        
        for file_path in self.upload_dir.iterdir():
            if file_path.is_file():
                filename = file_path.name
                relative_path = f"/uploads/{filename}"
                
                if filename not in referenced_files and relative_path not in referenced_files:
                    orphaned.append(filename)
        
        return orphaned
    
    def get_operation_log(self, limit: int = 100) -> list[dict]:
        return [
            {
                "operation": op.operation,
                "filename": op.filename,
                "result": op.result.value,
                "timestamp": op.timestamp.isoformat(),
                "error_message": op.error_message,
                "archive_path": op.archive_path
            }
            for op in self._operation_log[-limit:]
        ]


file_manager = FileManager()
