"""Session management for MCPLoop"""
from pathlib import Path
from typing import List, Dict, Optional, Any
from datetime import datetime
import json
import subprocess


class SessionManager:
    """Manages MCPLoop sessions and context files"""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.context_dir = project_root / "context"
        self.context_dir.mkdir(exist_ok=True)
        
    def save_context(self, content: str) -> Path:
        """Save context with timestamp"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"context_{timestamp}.md"
        filepath = self.context_dir / filename
        
        filepath.write_text(content)
        return filepath
    
    def load_latest_context(self) -> Optional[str]:
        """Load most recent context file"""
        context_files = sorted(
            self.context_dir.glob("context_*.md"),
            key=lambda p: p.stat().st_mtime,
            reverse=True
        )
        
        if context_files:
            return context_files[0].read_text()
        return None
    
    def get_recent_sessions(self, limit: Optional[int] = 5) -> List[Dict[str, Any]]:
        """Get recent session information"""
        sessions = []
        
        context_files = sorted(
            self.context_dir.glob("context_*.md"),
            key=lambda p: p.stat().st_mtime,
            reverse=True
        )
        
        for file in context_files[:limit] if limit else context_files:
            stat = file.stat()
            sessions.append({
                'file': file.name,
                'timestamp': datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M"),
                'size': stat.st_size
            })
        
        return sessions
    
    def get_recent_commits(self, limit: int = 5) -> List[str]:
        """Get recent git commits"""
        try:
            result = subprocess.run(
                ['git', 'log', '--oneline', f'-{limit}'],
                cwd=self.project_root,
                capture_output=True,
                text=True,
                check=True
            )
            return result.stdout.strip().split('\n') if result.stdout else []
        except:
            return []
    
    def get_current_goals(self) -> List[str]:
        """Extract current goals from documentation"""
        goals_file = self.project_root / "mcploop" / "projectdata" / "goals.md"
        if not goals_file.exists():
            goals_file = self.project_root / "docs" / "goals.md"
        
        if goals_file.exists():
            content = goals_file.read_text()
            # Simple extraction of unchecked items
            goals = []
            for line in content.split('\n'):
                if line.strip().startswith('- [ ]'):
                    goals.append(line.strip()[6:])
            return goals[:5]  # Return top 5
        
        return []