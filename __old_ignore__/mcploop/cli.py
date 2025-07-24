"""MCPLoop CLI - Context management for Claude conversations"""
import click
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime
import json

from .context_manager import ContextManager
from .session import SessionManager
from neuralsemantic.engine_extreme import ExtremeCompressor


@click.group()
@click.version_option(version='0.1.0', prog_name='mcploop')
def cli():
    """MCPLoop - Automate Claude Code context management"""
    pass


@cli.command()
@click.option('--commit', '-c', is_flag=True, help='Create git commit')
@click.option('--no-compress', is_flag=True, help='Skip compression (for debugging)')
def clean(commit: bool, no_compress: bool):
    """Finalize session and compress context for Claude"""
    project_root = Path.cwd()
    
    click.echo("🧹 MCPLoop Clean - Finalizing session")
    
    # Initialize managers
    context_manager = ContextManager(project_root)
    session = SessionManager(project_root)
    
    # 1. Get recent commits
    recent_commits = session.get_recent_commits(limit=5)
    click.echo(f"📝 Found {len(recent_commits)} recent commits")
    
    # 2. Build context from documentation
    click.echo("📚 Building context from documentation...")
    context_content = context_manager.build_context()
    
    # 3. Create commit if requested
    if commit:
        click.echo("📦 Creating git commit...")
        # Implementation would go here
        click.echo("   ⚠️  Git commit not implemented yet")
    
    # 4. Compress if enabled
    if not no_compress:
        click.echo("🔍 Compressing with Neural Semantic...")
        # Use EXTREME compression for guaranteed 50%+ reduction
        engine = ExtremeCompressor()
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
    
    # 6. Show next steps
    click.echo("\n🎯 Next: mcploop resume")


@cli.command()
@click.option('--output', '-o', type=click.Path(), help='Output file')
@click.option('--decompress', '-d', is_flag=True, help='Attempt to decompress context')
def resume(output: Optional[str], decompress: bool):
    """Resume conversation with compressed context"""
    project_root = Path.cwd()
    session = SessionManager(project_root)
    
    click.echo("🔄 MCPLoop Resume - Loading context")
    
    # Load latest context
    context = session.load_latest_context()
    
    if not context:
        click.echo("❌ No context found. Run 'mcploop clean' first!", err=True)
        sys.exit(1)
    
    # Decompress if requested
    if decompress:
        click.echo("🔄 Attempting to decompress...")
        engine = ExtremeCompressor()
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
    
    click.echo("📊 MCPLoop Status")
    click.echo(f"📁 Project: {project_root.name}")
    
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


if __name__ == '__main__':
    cli()