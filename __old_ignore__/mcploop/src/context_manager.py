"""Context management for MCPLoop"""
from pathlib import Path
from typing import List, Dict, Optional
import json
from datetime import datetime


class ContextManager:
    """Manages context building for Claude conversations"""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.docs_dir = project_root / "docs"
        self.config_dir = project_root / ".mcploop" / "config"
        self.config = self._load_config()
    
    def _load_config(self) -> Dict:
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
        
        # Git info
        git_dir = self.project_root / ".git"
        if git_dir.exists():
            metadata.append("- Git repository")
        
        # Project structure
        src_dirs = [d.name for d in self.project_root.iterdir() 
                   if d.is_dir() and not d.name.startswith('.')]
        if src_dirs:
            metadata.append(f"- Main directories: {', '.join(src_dirs[:5])}")
        
        return '\n'.join(metadata) if metadata else "No project metadata found"
    
    def _get_recent_changes_summary(self) -> str:
        """Get summary of recent changes"""
        # This would integrate with git to show recent commits
        # For now, return placeholder
        return "See git log for recent changes"
    
    def add_custom_context(self, content: str, section_name: str):
        """Add custom content to context"""
        custom_file = self.docs_dir / f"_custom_{section_name}.md"
        custom_file.write_text(content)
    
    def get_context_size(self) -> Dict[str, int]:
        """Get size metrics for current context"""
        context = self.build_context()
        
        return {
            'characters': len(context),
            'lines': len(context.split('\n')),
            'words': len(context.split()),
            'estimated_tokens': len(context.split()) // 2  # Rough estimate
        }