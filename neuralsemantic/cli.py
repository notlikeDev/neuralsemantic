"""Neural Semantic CLI - Standalone compression tool"""
import click
import json
from pathlib import Path
from typing import Optional

from .src.engine import NeuralSemanticEngine
from .src.patterns import PatternManager
from .src.parser import ContextParser


@click.group()
@click.version_option(version='1.0.0', prog_name='neuralsemantic')
def cli():
    """Neural Semantic Compiler - Intelligent compression for LLMs"""
    pass


@cli.command()
@click.argument('input_file', type=click.Path(exists=True))
@click.option('-o', '--output', type=click.Path(), help='Output file (default: stdout)')
@click.option('--stats', is_flag=True, help='Show compression statistics')
@click.option('--no-cache', is_flag=True, help='Disable compression cache')
@click.option('--format', type=click.Choice(['text', 'json']), default='text', 
              help='Output format')
def compress(input_file: str, output: Optional[str], stats: bool, 
             no_cache: bool, format: str):
    """Compress a text file"""
    input_path = Path(input_file)
    text = input_path.read_text()
    
    # Initialize engine
    engine = NeuralSemanticEngine(enable_cache=not no_cache)
    
    # Compress
    result = engine.compress(text)
    
    # Output based on format
    if format == 'json':
        output_data = {
            'compressed': result.compressed_text,
            'metrics': {
                'original_tokens': result.original_tokens,
                'compressed_tokens': result.compressed_tokens,
                'token_reduction': result.token_reduction,
                'quality_score': result.quality_score,
                'warnings': result.warnings
            }
        }
        output_text = json.dumps(output_data, indent=2)
    else:
        output_text = result.compressed_text
        
        if stats:
            output_text += f"\n\n--- Compression Stats ---\n"
            output_text += f"Original: {result.original_tokens} tokens\n"
            output_text += f"Compressed: {result.compressed_tokens} tokens\n"
            output_text += f"Reduction: {result.token_reduction:.1%}\n"
            output_text += f"Quality: {result.quality_score:.2f}/1.0\n"
            output_text += f"Time: {result.compression_time_ms:.1f}ms\n"
            
            if result.warnings:
                output_text += f"Warnings: {', '.join(result.warnings)}\n"
    
    # Write output
    if output:
        Path(output).write_text(output_text)
        click.echo(f"✓ Compressed to {output}")
    else:
        click.echo(output_text)


@cli.command()
@click.argument('input_file', type=click.Path(exists=True))
@click.option('-o', '--output', type=click.Path(), help='Output file (default: stdout)')
def decompress(input_file: str, output: Optional[str]):
    """Decompress a compressed file (limited reversibility)"""
    input_path = Path(input_file)
    text = input_path.read_text()
    
    # Initialize engine
    engine = NeuralSemanticEngine()
    
    # Decompress
    decompressed = engine.decompress(text)
    
    # Write output
    if output:
        Path(output).write_text(decompressed)
        click.echo(f"✓ Decompressed to {output}")
    else:
        click.echo(decompressed)


@cli.command()
@click.argument('input_file', type=click.Path(exists=True))
@click.option('--json', 'output_json', is_flag=True, help='Output as JSON')
def analyze(input_file: str, output_json: bool):
    """Analyze text for compression opportunities"""
    input_path = Path(input_file)
    text = input_path.read_text()
    
    # Initialize engine
    engine = NeuralSemanticEngine()
    
    # Analyze
    analysis = engine.analyze_text(text)
    
    if output_json:
        click.echo(json.dumps(analysis, indent=2))
    else:
        click.echo("=== Neural Semantic Analysis ===\n")
        click.echo(f"Total characters: {analysis['total_chars']:,}")
        click.echo(f"Total words: {analysis['total_words']:,}")
        click.echo(f"Estimated tokens: {analysis['estimated_tokens']:,}")
        click.echo(f"\nCompression preview:")
        click.echo(f"  Token reduction: {analysis['preview']['token_reduction']}")
        click.echo(f"  Quality score: {analysis['preview']['quality_score']:.2f}/1.0")
        
        if analysis['preview']['warnings']:
            click.echo(f"  Warnings: {', '.join(analysis['preview']['warnings'])}")
        
        if analysis['potential_patterns']:
            click.echo(f"\nFrequent long words (compression opportunities):")
            for pattern in analysis['potential_patterns'][:5]:
                click.echo(f"  - '{pattern['word']}' appears {pattern['frequency']} times")
                click.echo(f"    (potential savings: {pattern['potential_savings']} chars)")


@cli.command()
@click.argument('input_file', type=click.Path(exists=True))
def parse(input_file: str):
    """Parse document structure and show content types"""
    input_path = Path(input_file)
    text = input_path.read_text()
    
    # Parse document
    parser = ContextParser()
    sections = parser.extract_sections(text)
    
    click.echo("=== Document Structure ===\n")
    
    for content, content_type, start, end in sections:
        lines = end - start + 1
        compression = parser.get_compression_level(content_type)
        preview = content.split('\n')[0][:50] + "..." if len(content) > 50 else content.split('\n')[0]
        
        click.echo(f"Lines {start+1}-{end+1} ({lines} lines): {content_type.value}")
        click.echo(f"  Compression: {compression}")
        click.echo(f"  Preview: {preview}")
        click.echo()


@cli.command()
def report():
    """Show compression performance report"""
    engine = NeuralSemanticEngine()
    report = engine.metrics.get_summary_report()
    click.echo(report)


@cli.command()
@click.argument('pattern_file', type=click.Path())
def patterns(pattern_file: str):
    """Export current patterns to file"""
    manager = PatternManager()
    output_path = Path(pattern_file)
    manager.export_patterns(output_path)
    
    patterns = manager.get_patterns_by_priority()
    click.echo(f"✓ Exported {len(patterns)} patterns to {output_path}")


if __name__ == '__main__':
    cli()