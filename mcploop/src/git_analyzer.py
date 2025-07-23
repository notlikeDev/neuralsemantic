"""Git integration for MCPLoop"""
from pathlib import Path
from typing import List, Dict, Optional
import subprocess
import json
from datetime import datetime, timedelta


class GitAnalyzer:
    """Analyze git repository for context building"""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.git_dir = project_root / ".git"
    
    def is_git_repo(self) -> bool:
        """Check if current directory is a git repository"""
        return self.git_dir.exists()
    
    def get_current_branch(self) -> Optional[str]:
        """Get current git branch"""
        if not self.is_git_repo():
            return None
        
        try:
            result = subprocess.run(
                ["git", "branch", "--show-current"],
                cwd=self.project_root,
                capture_output=True,
                text=True
            )
            return result.stdout.strip() if result.returncode == 0 else None
        except:
            return None
    
    def get_recent_commits(self, days: int = 7, limit: int = 20) -> List[Dict]:
        """Get recent commits from git log"""
        if not self.is_git_repo():
            return []
        
        try:
            # Get commits from last N days
            since_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
            
            result = subprocess.run([
                "git", "log",
                f"--since={since_date}",
                f"--max-count={limit}",
                "--pretty=format:%H|%an|%ae|%at|%s",
                "--no-merges"
            ], cwd=self.project_root, capture_output=True, text=True)
            
            if result.returncode != 0:
                return []
            
            commits = []
            for line in result.stdout.strip().split('\n'):
                if not line:
                    continue
                    
                parts = line.split('|', 4)
                if len(parts) == 5:
                    commits.append({
                        'hash': parts[0],
                        'author': parts[1],
                        'email': parts[2],
                        'timestamp': datetime.fromtimestamp(int(parts[3])),
                        'message': parts[4]
                    })
            
            return commits
        except:
            return []
    
    def get_changed_files(self, since_commit: Optional[str] = None) -> List[Dict]:
        """Get files changed since a commit or in working directory"""
        if not self.is_git_repo():
            return []
        
        try:
            if since_commit:
                # Get changes since specific commit
                cmd = ["git", "diff", "--name-status", f"{since_commit}..HEAD"]
            else:
                # Get current working directory changes
                cmd = ["git", "status", "--porcelain"]
            
            result = subprocess.run(cmd, cwd=self.project_root, 
                                  capture_output=True, text=True)
            
            if result.returncode != 0:
                return []
            
            files = []
            for line in result.stdout.strip().split('\n'):
                if not line:
                    continue
                
                if since_commit:
                    # Format: M\tfilename
                    parts = line.split('\t', 1)
                    if len(parts) == 2:
                        files.append({
                            'status': parts[0],
                            'path': parts[1]
                        })
                else:
                    # Format: XY filename
                    if len(line) > 3:
                        files.append({
                            'status': line[:2].strip(),
                            'path': line[3:]
                        })
            
            return files
        except:
            return []
    
    def commit_changes(self, message: str) -> bool:
        """Commit current changes"""
        if not self.is_git_repo():
            return False
        
        try:
            # Check if there are changes
            status = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=self.project_root,
                capture_output=True,
                text=True
            )
            
            if not status.stdout.strip():
                return False  # No changes
            
            # Add all changes
            subprocess.run(["git", "add", "-A"], cwd=self.project_root)
            
            # Commit
            result = subprocess.run(
                ["git", "commit", "-m", message],
                cwd=self.project_root,
                capture_output=True,
                text=True
            )
            
            return result.returncode == 0
        except:
            return False
    
    def get_repo_stats(self) -> Dict:
        """Get repository statistics"""
        if not self.is_git_repo():
            return {}
        
        stats = {
            'branch': self.get_current_branch(),
            'recent_commits': len(self.get_recent_commits(days=7)),
            'changed_files': len(self.get_changed_files()),
            'authors': set()
        }
        
        # Get unique authors from recent commits
        for commit in self.get_recent_commits(days=30, limit=100):
            stats['authors'].add(commit['author'])
        
        stats['authors'] = list(stats['authors'])
        stats['author_count'] = len(stats['authors'])
        
        return stats
    
    def get_commit_summary(self, days: int = 7) -> str:
        """Get a summary of recent commits"""
        commits = self.get_recent_commits(days=days)
        
        if not commits:
            return "No recent commits"
        
        summary = []
        
        # Group by type
        features = []
        fixes = []
        others = []
        
        for commit in commits:
            msg = commit['message']
            if msg.startswith('feat:') or msg.startswith('feature:'):
                features.append(msg)
            elif msg.startswith('fix:'):
                fixes.append(msg)
            else:
                others.append(msg)
        
        if features:
            summary.append(f"Features ({len(features)}):")
            for feat in features[:5]:
                summary.append(f"  - {feat}")
        
        if fixes:
            summary.append(f"\nFixes ({len(fixes)}):")
            for fix in fixes[:5]:
                summary.append(f"  - {fix}")
        
        if others:
            summary.append(f"\nOther ({len(others)}):")
            for other in others[:3]:
                summary.append(f"  - {other}")
        
        return '\n'.join(summary)