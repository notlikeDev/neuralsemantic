# MCPLoop API Documentation

## Overview

MCPLoop is a Claude Code CLI automation tool that manages conversation contexts and leverages Neural Semantic compression to optimize token usage.

## Core Classes

### ContextManager

Manages context building for Claude conversations.

```python
from mcploop import ContextManager

manager = ContextManager(project_root=Path.cwd())
```

#### Methods

##### build_context() -> str

Build context from documentation and project files.

```python
context = manager.build_context()
print(f"Context size: {len(context)} characters")
```

##### add_custom_context(content: str, section_name: str)

Add custom content to context.

```python
manager.add_custom_context(
    content="Additional project info...",
    section_name="architecture"
)
```

##### get_context_size() -> Dict[str, int]

Get size metrics for current context.

```python
size = manager.get_context_size()
print(f"Estimated tokens: {size['estimated_tokens']}")
```

### SessionManager

Manages MCPLoop sessions and context files.

```python
from mcploop import SessionManager

session = SessionManager(project_root=Path.cwd())
```

#### Methods

##### save_context(content: str) -> Path

Save compressed context to file.

```python
context_file = session.save_context(compressed_content)
print(f"Saved to: {context_file}")
```

##### load_latest_context() -> Optional[str]

Load the most recent context.

```python
context = session.load_latest_context()
if context:
    print(f"Loaded {len(context)} characters")
```

##### get_recent_sessions(limit: Optional[int] = None) -> List[Dict]

Get list of recent sessions.

```python
sessions = session.get_recent_sessions(limit=5)
for s in sessions:
    print(f"{s['timestamp']} - {s['size'] / 1024:.1f}KB")
```

##### update_goals_from_commits(commits: List[Dict]) -> bool

Update goals.md based on recent commits.

```python
updated = session.update_goals_from_commits(commits)
if updated:
    print("Goals updated with completed tasks")
```

##### clean_old_contexts(keep_last: int = 10)

Clean up old context files.

```python
removed = session.clean_old_contexts(keep_last=10)
print(f"Removed {removed} old context files")
```

### GitAnalyzer

Analyze git repository for context building.

```python
from mcploop import GitAnalyzer

git = GitAnalyzer(project_root=Path.cwd())
```

#### Methods

##### get_current_branch() -> Optional[str]

Get current git branch.

```python
branch = git.get_current_branch()
print(f"Current branch: {branch}")
```

##### get_recent_commits(days: int = 7, limit: int = 20) -> List[Dict]

Get recent commits from git log.

```python
commits = git.get_recent_commits(days=7)
for commit in commits[:5]:
    print(f"{commit['timestamp']}: {commit['message']}")
```

##### get_changed_files(since_commit: Optional[str] = None) -> List[Dict]

Get files changed since a commit or in working directory.

```python
changes = git.get_changed_files()
for change in changes:
    print(f"{change['status']}: {change['path']}")
```

##### commit_changes(message: str) -> bool

Commit current changes.

```python
success = git.commit_changes("chore: update documentation")
if success:
    print("Changes committed")
```

##### get_commit_summary(days: int = 7) -> str

Get a summary of recent commits grouped by type.

```python
summary = git.get_commit_summary(days=7)
print(summary)
```

## Configuration

MCPLoop uses JSON configuration stored in `.mcploop/config/mcploop.json`:

```json
{
  "version": "1.0",
  "compression": {
    "enabled": true,
    "engine": "neuralsemantic"
  },
  "context": {
    "include_patterns": ["*.md", "*.py", "*.ts"],
    "exclude_patterns": ["node_modules", "__pycache__", ".git"]
  }
}
```

### Configuration Options

- **compression.enabled**: Enable/disable Neural Semantic compression
- **compression.engine**: Compression engine to use (currently only "neuralsemantic")
- **context.include_patterns**: File patterns to include in context
- **context.exclude_patterns**: Patterns to exclude from context

## CLI Commands

### Initialize Project

```python
# Equivalent to: mcploop init
from pathlib import Path

dirs = [
    Path.cwd() / "docs",
    Path.cwd() / "context", 
    Path.cwd() / ".mcploop" / "cache",
    Path.cwd() / ".mcploop" / "config"
]

for dir_path in dirs:
    dir_path.mkdir(parents=True, exist_ok=True)
```

### Clean Session

```python
# Equivalent to: mcploop clean
from mcploop import ContextManager, SessionManager, GitAnalyzer
from neuralsemantic import NeuralSemanticEngine

# Build context
context_mgr = ContextManager(Path.cwd())
context = context_mgr.build_context()

# Compress
engine = NeuralSemanticEngine()
result = engine.compress(context)

# Save
session = SessionManager(Path.cwd())
session.save_context(result.compressed_text)
```

### Resume Session

```python
# Equivalent to: mcploop resume
session = SessionManager(Path.cwd())
context = session.load_latest_context()

if context:
    print(context)  # Or save to file
```

## Integration Example

Complete workflow example:

```python
from pathlib import Path
from mcploop import ContextManager, SessionManager, GitAnalyzer
from neuralsemantic import NeuralSemanticEngine

class MCPLoopWorkflow:
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.context_mgr = ContextManager(project_root)
        self.session = SessionManager(project_root)
        self.git = GitAnalyzer(project_root)
        self.engine = NeuralSemanticEngine()
    
    def clean_session(self, commit: bool = False):
        """Complete clean workflow"""
        
        # 1. Analyze recent work
        commits = self.git.get_recent_commits()
        print(f"Found {len(commits)} recent commits")
        
        # 2. Update goals
        if self.session.update_goals_from_commits(commits):
            print("Goals updated")
        
        # 3. Build context
        context = self.context_mgr.build_context()
        
        # 4. Compress
        result = self.engine.compress(context)
        print(f"Compression: {result.token_reduction:.1%}")
        
        # 5. Save
        context_file = self.session.save_context(result.compressed_text)
        print(f"Saved to: {context_file}")
        
        # 6. Optionally commit
        if commit:
            self.git.commit_changes("chore: mcploop session cleanup")
    
    def resume_session(self) -> str:
        """Load latest context"""
        context = self.session.load_latest_context()
        if not context:
            raise ValueError("No context found")
        return context
    
    def get_status(self) -> dict:
        """Get current status"""
        return {
            'branch': self.git.get_current_branch(),
            'sessions': self.session.get_recent_sessions(limit=5),
            'context_size': self.context_mgr.get_context_size(),
            'repo_stats': self.git.get_repo_stats()
        }

# Usage
workflow = MCPLoopWorkflow(Path.cwd())
workflow.clean_session(commit=True)
context = workflow.resume_session()
```

## File Structure

After initialization:

```
project/
├── docs/                    # Documentation (included in context)
│   ├── goals.md            # Project goals (auto-updated)
│   ├── architecture.md     # Architecture docs
│   └── *.md               # Other documentation
├── context/                # Saved contexts
│   ├── context_20240123_140523.md
│   └── context_20240123_093012.md
├── .mcploop/              # MCPLoop data
│   ├── config/
│   │   └── mcploop.json   # Configuration
│   └── cache/
│       └── sessions.json  # Session metadata
└── LATEST_CONTEXT.md      # Most recent context
```

## Error Handling

```python
from mcploop import SessionManager

session = SessionManager(Path.cwd())

try:
    context = session.load_latest_context()
    if not context:
        print("No context found. Run 'mcploop clean' first.")
except Exception as e:
    print(f"Error loading context: {e}")
```

## Best Practices

1. **Regular Cleaning**: Run `clean` after significant work sessions
2. **Goal Tracking**: Keep `docs/goals.md` updated
3. **Documentation**: Maintain clear documentation in `docs/`
4. **Context Size**: Monitor context size to stay within limits
5. **Git Integration**: Use semantic commit messages for auto-tracking

## Performance Considerations

1. **Context Building**: Optimize include/exclude patterns
2. **Compression**: Enable caching for repeated operations
3. **File I/O**: Use batch operations when possible
4. **Git Operations**: Limit commit history analysis depth