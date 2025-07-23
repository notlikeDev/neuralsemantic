#!/usr/bin/env python3
"""MCPLoop CLI - Claude Code automation with Neural Semantic optimization"""
import click
import sys
from pathlib import Path
from datetime import datetime
from typing import Optional

# Add neuralsemantic to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from neuralsemantic.src.engine import NeuralSemanticEngine
from .context_manager import ContextManager
from .session import SessionManager
from .git_analyzer import GitAnalyzer


@click.group()
@click.version_option(version='1.0.0', prog_name='mcploop')
def cli():
    """MCPLoop - Claude Code CLI automation with Neural Semantic optimization"""
    pass


@cli.command()
@click.option('--commit', '-c', is_flag=True, help='Commit changes after cleaning')
@click.option('--no-compress', is_flag=True, help='Skip compression (for debugging)')
def clean(commit: bool, no_compress: bool):
    """Finalize session and compress context for Claude"""
    click.echo("🧹 MCPLoop Clean - Finalizing session")
    
    # Initialize components
    project_root = Path.cwd()
    session = SessionManager(project_root)
    git = GitAnalyzer(project_root)
    context_mgr = ContextManager(project_root)
    
    # 1. Analyze git commits
    recent_commits = git.get_recent_commits()
    click.echo(f"📝 Found {len(recent_commits)} recent commits")
    
    # 2. Update goals if needed
    if session.update_goals_from_commits(recent_commits):
        click.echo("✅ Goals updated")
    
    # 3. Build context
    click.echo("📚 Building context from documentation...")
    context_content = context_mgr.build_context()
    
    # 4. Compress if enabled
    if not no_compress:
        click.echo("🔍 Compressing with Neural Semantic...")
        engine = NeuralSemanticEngine()
        result = engine.compress(context_content)
        
        compressed_content = result.compressed_text
        
        # Show stats
        click.echo(f"📊 Compression Results:")
        click.echo(f"   Original: {result.original_tokens:,} tokens")
        click.echo(f"   Compressed: {result.compressed_tokens:,} tokens")
        click.echo(f"   Reduction: {result.token_reduction:.1%}")
        click.echo(f"   Quality: {result.quality_score:.2f}/1.0")
        
        if result.warnings:
            click.echo(f"   ⚠️  {', '.join(result.warnings)}")
    else:
        compressed_content = context_content
    
    # 5. Save context
    context_file = session.save_context(compressed_content)
    click.echo(f"📁 Saved to: {context_file.name}")
    
    # 6. Commit if requested
    if commit:
        if git.commit_changes("chore: mcploop session cleanup"):
            click.echo("✅ Changes committed")
        else:
            click.echo("ℹ️  No changes to commit")
    
    click.echo("\n🎯 Next: mcploop resume")


@cli.command()
@click.option('--output', '-o', type=click.Path(), help='Save to file instead of stdout')
@click.option('--decompress', '-d', is_flag=True, help='Attempt to decompress context')
def resume(output: Optional[str], decompress: bool):
    """Resume conversation with compressed context"""
    click.echo("🚀 MCPLoop Resume - Loading context")
    
    # Initialize components
    project_root = Path.cwd()
    session = SessionManager(project_root)
    
    # Load latest context
    context = session.load_latest_context()
    if not context:
        click.echo("❌ No context found. Run 'mcploop clean' first!", err=True)
        sys.exit(1)
    
    # Decompress if requested
    if decompress:
        click.echo("🔄 Attempting to decompress...")
        engine = NeuralSemanticEngine()
        context = engine.decompress(context)
    
    # Show stats
    tokens = len(context.split())
    lines = len(context.split('\n'))
    click.echo(f"📄 Context loaded: {tokens:,} tokens, {lines:,} lines")
    
    # Output
    if output:
        output_path = Path(output)
        output_path.write_text(context)
        click.echo(f"📁 Saved to: {output_path}")
    else:
        click.echo("\n" + "="*50)
        click.echo(context)
        click.echo("="*50)


@cli.command()
@click.option('--all', '-a', is_flag=True, help='Show all sessions')
@click.option('--limit', '-n', default=5, help='Number of sessions to show')
def status(all: bool, limit: int):
    """Show MCPLoop session status"""
    project_root = Path.cwd()
    session = SessionManager(project_root)
    git = GitAnalyzer(project_root)
    
    click.echo("📊 MCPLoop Status\n")
    
    # Current branch
    branch = git.get_current_branch()
    click.echo(f"🌿 Branch: {branch}")
    
    # Recent sessions
    sessions = session.get_recent_sessions(limit if not all else None)
    
    if sessions:
        click.echo(f"\n📅 Recent Sessions:")
        for sess in sessions:
            size_kb = sess['size'] / 1024
            click.echo(f"   {sess['timestamp']} - {size_kb:.1f}KB - {sess['file']}")
    else:
        click.echo("\n📅 No sessions found")
    
    # Current goals
    goals = session.get_current_goals()
    if goals:
        click.echo(f"\n🎯 Current Goals:")
        for goal in goals[:3]:
            click.echo(f"   - {goal}")


@cli.command()
@click.argument('pattern', required=False)
@click.option('--add', '-a', help='Add a new compression pattern')
@click.option('--list', '-l', is_flag=True, help='List current patterns')
def patterns(pattern: Optional[str], add: Optional[str], list: bool):
    """Manage Neural Semantic compression patterns"""
    from neuralsemantic.src.patterns import PatternManager, CompressionPattern, PatternType
    
    manager = PatternManager()
    
    if list:
        click.echo("📚 Current Compression Patterns:\n")
        patterns = manager.get_patterns_by_priority()[:20]
        
        for p in patterns:
            click.echo(f"   '{p.original}' → '{p.compressed}' "
                      f"(priority: {p.priority}, saves: {p.savings} chars)")
    
    elif add and pattern:
        # Add new pattern
        try:
            new_pattern = CompressionPattern(
                original=pattern,
                compressed=add,
                pattern_type=PatternType.WORD,
                priority=500
            )
            
            if manager.add_pattern(new_pattern):
                click.echo(f"✅ Added pattern: '{pattern}' → '{add}'")
            else:
                click.echo("❌ Pattern would create conflict!", err=True)
        except Exception as e:
            click.echo(f"❌ Error: {e}", err=True)
    
    elif pattern:
        # Search for pattern
        found = False
        for p in manager.get_patterns_by_priority():
            if pattern.lower() in p.original.lower():
                click.echo(f"   '{p.original}' → '{p.compressed}' "
                          f"(priority: {p.priority})")
                found = True
        
        if not found:
            click.echo(f"No patterns found matching '{pattern}'")


@cli.command()
def init():
    """Initialize MCPLoop in current directory"""
    project_root = Path.cwd()
    
    # Create directories
    dirs = [
        project_root / "docs",
        project_root / "context",
        project_root / ".mcploop" / "cache",
        project_root / ".mcploop" / "config"
    ]
    
    for dir_path in dirs:
        dir_path.mkdir(parents=True, exist_ok=True)
    
    # Create initial config
    config_file = project_root / ".mcploop" / "config" / "mcploop.json"
    if not config_file.exists():
        config = {
            "version": "1.0",
            "compression": {
                "enabled": True,
                "engine": "neuralsemantic"
            },
            "context": {
                "include_patterns": ["*.md", "*.py", "*.ts"],
                "exclude_patterns": ["node_modules", "__pycache__", ".git"]
            }
        }
        
        import json
        with open(config_file, 'w') as f:
            json.dump(config, f, indent=2)
    
    click.echo("✅ MCPLoop initialized in current directory")
    click.echo("\n📁 Created structure:")
    click.echo("   docs/        - Project documentation")
    click.echo("   context/     - Saved contexts")
    click.echo("   .mcploop/    - Configuration and cache")
    click.echo("\n🎯 Next steps:")
    click.echo("   1. Add documentation to docs/")
    click.echo("   2. Run 'mcploop clean' to compress context")
    click.echo("   3. Run 'mcploop resume' to load context into Claude")


if __name__ == '__main__':
    cli()