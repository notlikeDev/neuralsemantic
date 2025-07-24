"""Context management for MCPLoop"""
from pathlib import Path
from typing import List, Dict, Optional, Any, Tuple
import json
from datetime import datetime


class ContextManager:
    """Manages context building for Claude conversations"""
    
    def __init__(self, project_root: Path) -> None:
        self.project_root: Path = project_root
        # Changed to read from mcploop/projectdata instead of docs
        self.docs_dir: Path = project_root / "mcploop" / "projectdata"
        self.config_dir: Path = project_root / ".mcploop" / "config"
        self.config: Dict[str, Any] = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """Load MCPLoop configuration"""
        config_file = self.config_dir / "mcploop.json"
        if config_file.exists():
            with open(config_file, 'r') as f:
                return json.load(f)
        return {
            "context": {
                "include_patterns": ["*.md"],
                "exclude_patterns": []
            }
        }
    
    def build_context(self) -> str:
        """Build context from documentation and project files"""
        context_parts = [
            "# MCPLOOP CONTEXT",
            f"Generated: {datetime.now().isoformat()}",
            ""
        ]
        
        # 1. Add main documentation
        if self.docs_dir.exists():
            doc_files = self._get_documentation_files()
            
            for doc_file in doc_files:
                content = doc_file.read_text()
                
                # Add section header
                context_parts.append(f"\n## {doc_file.stem.upper()}")
                context_parts.append(content)
        
        # 2. Add project metadata
        context_parts.extend([
            "\n## PROJECT METADATA",
            self._get_project_metadata()
        ])
        
        # 3. Add recent changes summary
        context_parts.extend([
            "\n## RECENT CHANGES",
            self._get_recent_changes_summary()
        ])
        
        return '\n'.join(context_parts)
    
    def _get_documentation_files(self) -> List[Path]:
        """Get documentation files based on config"""
        if not self.docs_dir.exists():
            return []
        
        files = []
        include_patterns = self.config.get('context', {}).get('include_patterns', ['*.md'])
        
        for pattern in include_patterns:
            files.extend(self.docs_dir.glob(pattern))
        
        # Sort by priority (goals.md first, then alphabetical)
        def sort_key(path: Path) -> tuple:
            if path.name == "goals.md":
                return (0, path.name)
            elif path.name == "sprint.md":
                return (1, path.name)
            else:
                return (2, path.name)
        
        return sorted(files, key=sort_key)
    
    def _get_project_metadata(self) -> str:
        """Get project metadata for context"""
        metadata = []
        
        # Python project info
        pyproject = self.project_root / "pyproject.toml"
        if pyproject.exists():
            metadata.append("- Python project with pyproject.toml")
        
        # Node project info
        package_json = self.project_root / "package.json"
        if package_json.exists():
            metadata.append("- Node.js project with package.json")
        
        # List main directories
        main_dirs = [d.name for d in self.project_root.iterdir() 
                    if d.is_dir() and not d.name.startswith('.')]
        if main_dirs:
            metadata.append(f"- Main directories: {', '.join(sorted(main_dirs)[:5])}")
        
        return '\n'.join(metadata) if metadata else "No specific project metadata found"
    
    def _get_recent_changes_summary(self) -> str:
        """Get summary of recent changes"""
        try:
            # Simple git log check
            from subprocess import run, PIPE
            result = run(
                ['git', 'log', '--oneline', '-5'],
                cwd=self.project_root,
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0 and result.stdout.strip():
                return result.stdout.strip()
        except:
            pass
        
        return "See git log for recent changes"