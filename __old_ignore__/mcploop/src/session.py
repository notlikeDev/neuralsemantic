"""Session management for MCPLoop"""
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime
import json
import hashlib


class SessionManager:
    """Manages MCPLoop sessions and context files"""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.context_dir = project_root / "context"
        self.context_dir.mkdir(exist_ok=True)
        self.cache_dir = project_root / ".mcploop" / "cache"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def save_context(self, content: str) -> Path:
        """Save compressed context to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save timestamped version
        context_file = self.context_dir / f"context_{timestamp}.md"
        context_file.write_text(content)
        
        # Also save as latest
        latest_file = self.project_root / "LATEST_CONTEXT.md"
        latest_file.write_text(content)
        
        # Update session metadata
        self._update_session_metadata(context_file, content)
        
        return context_file
    
    def load_latest_context(self) -> Optional[str]:
        """Load the most recent context"""
        # Try LATEST_CONTEXT.md first
        latest_file = self.project_root / "LATEST_CONTEXT.md"
        if latest_file.exists():
            return latest_file.read_text()
        
        # Fall back to most recent context file
        context_files = sorted(self.context_dir.glob("context_*.md"))
        if context_files:
            return context_files[-1].read_text()
        
        return None
    
    def get_recent_sessions(self, limit: Optional[int] = None) -> List[Dict]:
        """Get list of recent sessions"""
        sessions = []
        
        for context_file in sorted(self.context_dir.glob("context_*.md"), reverse=True):
            stat = context_file.stat()
            sessions.append({
                'file': context_file.name,
                'path': context_file,
                'timestamp': datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
                'size': stat.st_size
            })
            
            if limit and len(sessions) >= limit:
                break
        
        return sessions
    
    def _update_session_metadata(self, context_file: Path, content: str):
        """Update session metadata cache"""
        metadata_file = self.cache_dir / "sessions.json"
        
        # Load existing metadata
        if metadata_file.exists():
            with open(metadata_file, 'r') as f:
                metadata = json.load(f)
        else:
            metadata = {"sessions": []}
        
        # Add new session
        session_info = {
            "file": context_file.name,
            "timestamp": datetime.now().isoformat(),
            "size": len(content),
            "hash": hashlib.md5(content.encode()).hexdigest(),
            "stats": {
                "lines": len(content.split('\n')),
                "words": len(content.split()),
                "characters": len(content)
            }
        }
        
        metadata["sessions"].insert(0, session_info)
        
        # Keep only last 100 sessions
        metadata["sessions"] = metadata["sessions"][:100]
        
        # Save metadata
        with open(metadata_file, 'w') as f:
            json.dump(metadata, f, indent=2)
    
    def update_goals_from_commits(self, commits: List[Dict]) -> bool:
        """Update goals.md based on recent commits"""
        goals_file = self.project_root / "docs" / "goals.md"
        
        if not goals_file.exists():
            return False
        
        # Read current goals
        content = goals_file.read_text()
        
        # Check if we need to add completed items
        updated = False
        today = datetime.now().strftime("%Y-%m-%d")
        
        for commit in commits:
            if "feat:" in commit['message'] or "fix:" in commit['message']:
                # Add to completed section if not already there
                completed_marker = "## Completed"
                if completed_marker not in content:
                    content += f"\n\n{completed_marker}\n"
                
                task = f"- [{today}] {commit['message'].split(':', 1)[1].strip()}"
                if task not in content:
                    content = content.replace(
                        completed_marker,
                        f"{completed_marker}\n{task}"
                    )
                    updated = True
        
        if updated:
            goals_file.write_text(content)
        
        return updated
    
    def get_current_goals(self) -> List[str]:
        """Get current goals from goals.md"""
        goals_file = self.project_root / "docs" / "goals.md"
        
        if not goals_file.exists():
            return []
        
        content = goals_file.read_text()
        goals = []
        
        # Extract goals (lines starting with - or numbers)
        in_completed = False
        for line in content.split('\n'):
            if "## Completed" in line:
                in_completed = True
                continue
            
            if not in_completed and (line.strip().startswith('-') or 
                                    (line.strip() and line.strip()[0].isdigit())):
                goals.append(line.strip())
        
        return goals
    
    def clean_old_contexts(self, keep_last: int = 10):
        """Clean up old context files"""
        context_files = sorted(self.context_dir.glob("context_*.md"))
        
        if len(context_files) > keep_last:
            for old_file in context_files[:-keep_last]:
                old_file.unlink()
        
        return len(context_files) - keep_last