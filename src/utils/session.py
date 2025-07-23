"""Session management utilities"""
import subprocess
from pathlib import Path
from typing import List, Dict, Optional
from datetime import datetime

class SessionManager:
    """Manage MCPLoop sessions"""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.docs_dir = project_root / "docs"
        self.context_dir = project_root / "context"
        self.context_dir.mkdir(exist_ok=True)
    
    def analyze_git_commits(self, hours: int = 3) -> List[str]:
        """Get recent git commits"""
        try:
            result = subprocess.run(
                ["git", "log", f"--since={hours} hours ago", "--oneline"],
                capture_output=True,
                text=True,
                cwd=self.project_root
            )
            if result.returncode == 0 and result.stdout:
                return result.stdout.strip().split('\n')
        except Exception:
            pass
        return []
    
    def update_goals(self, commits: List[str]) -> bool:
        """Update goals based on commits"""
        goals_file = self.docs_dir / "goals.md"
        if not goals_file.exists():
            return False
        
        try:
            content = goals_file.read_text()
            lines = content.split('\n')
            updated = []
            
            for line in lines:
                if line.strip().startswith('- [ ]'):
                    # Check if task mentioned in commits
                    task_words = [w.lower() for w in line.split() if len(w) > 4][:3]
                    for commit in commits:
                        commit_lower = commit.lower()
                        if any(word in commit_lower for word in task_words):
                            line = line.replace('- [ ]', '- [x]')
                            break
                updated.append(line)
            
            goals_file.write_text('\n'.join(updated))
            return True
        except Exception:
            return False
    
    def save_context(self, compressed_content: str) -> Path:
        """Save compressed context with timestamp"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save timestamped version
        context_file = self.context_dir / f"context_{timestamp}.md"
        context_file.write_text(compressed_content)
        
        # Update latest link
        latest_file = self.project_root / "LATEST_CONTEXT.md"
        latest_file.write_text(compressed_content)
        
        return context_file
    
    def load_latest_context(self) -> Optional[str]:
        """Load most recent context"""
        latest_file = self.project_root / "LATEST_CONTEXT.md"
        if latest_file.exists():
            return latest_file.read_text()
        
        # Fallback to most recent in context dir
        context_files = sorted(self.context_dir.glob("context_*.md"))
        if context_files:
            return context_files[-1].read_text()
        
        return None
    
    def commit_changes(self, message: str = "chore: session update") -> bool:
        """Commit current changes"""
        try:
            subprocess.run(["git", "add", "."], cwd=self.project_root, check=True)
            subprocess.run(
                ["git", "commit", "-m", message], 
                cwd=self.project_root, 
                check=True
            )
            return True
        except subprocess.CalledProcessError:
            return False