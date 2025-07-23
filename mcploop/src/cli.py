#!/usr/bin/env python3
"""MCPLoop CLI - Unified interface for context compression"""
import argparse
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.core.neuralsemantic_wrapper import NeuralSemanticWrapper as NSCWrapper
from src.core.semantic_analyzer import SemanticAnalyzer
from src.utils.logger import MCPLoopLogger
from src.utils.session import SessionManager

class MCPLoopCLI:
    """Main CLI application"""
    
    def __init__(self):
        self.project_root = Path(__file__).parent
        self.logger = MCPLoopLogger()
        self.compressor = NSCWrapper()
        self.analyzer = SemanticAnalyzer()
        self.session = SessionManager(self.project_root)
    
    def clean(self, args):
        """Clean command - compress and save context"""
        self.logger.info("🧹 MCPLoop Clean - Finalizing session")
        
        # 1. Analyze git commits
        commits = self.session.analyze_git_commits()
        self.logger.info(f"📝 Found {len(commits)} recent commits")
        
        # 2. Update goals
        if self.session.update_goals(commits):
            self.logger.info("✅ Goals updated")
        
        # 3. Load compression dictionary
        self.logger.info("🔍 Loading compression dictionary...")
        self.compressor.reload_dictionary()
        self.logger.info(f"📚 Loaded {len(self.compressor.compression_dict)} compression patterns")
        
        # 4. Compress all docs
        docs_dir = self.project_root / "docs"
        compressed_parts = ["# MCPLOOP COMPRESSED CONTEXT\n"]
        total_original = 0
        total_compressed = 0
        
        if docs_dir.exists():
            for doc_file in sorted(docs_dir.glob("*.md")):
                content = doc_file.read_text()
                result = self.compressor.compress(content)
                
                compressed_parts.append(f"\n## {doc_file.stem.upper()}")
                compressed_parts.append(result['compressed'])
                
                total_original += result['metrics']['original_tokens']
                total_compressed += result['metrics']['compressed_tokens']
        
        # 4. Save context
        compressed_content = '\n'.join(compressed_parts)
        context_file = self.session.save_context(compressed_content)
        
        reduction = round((1 - total_compressed/max(total_original, 1)) * 100, 1)
        self.logger.compression_result(total_original, total_compressed, reduction)
        self.logger.info(f"📁 Saved to: {context_file.name}")
        
        # 5. Commit if requested
        if args.commit:
            if self.session.commit_changes("chore: mcploop session cleanup"):
                self.logger.info("✅ Changes committed")
            else:
                self.logger.info("ℹ️  No changes to commit")
        
        self.logger.info("\n🎯 Next: mcploop resume")
    
    def resume(self, args):
        """Resume command - load compressed context"""
        self.logger.info("🚀 MCPLoop Resume - Loading context")
        
        context = self.session.load_latest_context()
        if not context:
            self.logger.error("❌ No context found. Run 'mcploop clean' first!")
            return
        
        # Show stats
        tokens = len(context.split())
        lines = len(context.split('\n'))
        
        self.logger.info(f"📄 Context loaded: {tokens} tokens, {lines} lines")
        
        if args.output:
            # Save to file
            output_path = Path(args.output)
            output_path.write_text(context)
            self.logger.info(f"📁 Saved to: {output_path}")
        else:
            # Print to stdout
            print("\n" + "="*50)
            print(context)
            print("="*50)
            print("\n🎯 Copy the context above to continue with Claude!")
    
    def compress(self, args):
        """Compress command - compress text or file"""
        if args.file:
            text = Path(args.file).read_text()
            source = f"file: {args.file}"
        else:
            text = args.text
            source = "text input"
        
        self.logger.info(f"🗜️  Compressing {source}")
        
        result = self.compressor.compress(text, use_cache=not args.no_cache)
        
        if args.output:
            Path(args.output).write_text(result['compressed'])
            self.logger.info(f"📁 Saved to: {args.output}")
        else:
            print(result['compressed'])
        
        if args.verbose:
            print(f"\n📊 Metrics:")
            for key, value in result['metrics'].items():
                if key != 'timestamp':
                    print(f"  {key}: {value}")
    
    def stats(self, args):
        """Stats command - show compression statistics"""
        stats = self.compressor.get_stats()
        
        print("📊 MCPLoop Statistics")
        print("="*50)
        print(f"Cache entries: {stats['cache_size']}")
        print(f"Patterns: {stats['patterns_count']}")
        print(f"Semantic concepts: {stats['concepts_count']}")
        print(f"Average char reduction: {stats['avg_char_reduction']}%")
        print(f"Average token reduction: {stats['avg_token_reduction']}%")
    
    def test(self, args):
        """Test command - run test suite"""
        self.logger.info("🧪 Running tests...")
        
        import subprocess
        result = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", "-s", "src/tests", "-p", "test_*.py"],
            cwd=self.project_root
        )
        
        if result.returncode == 0:
            self.logger.info("✅ All tests passed!")
        else:
            self.logger.error("❌ Some tests failed")
            sys.exit(1)

def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="MCPLoop - Advanced Context Compression for Claude",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  mcploop clean                    # Compress and save session
  mcploop resume                   # Load compressed context
  mcploop compress -f file.txt     # Compress a file
  mcploop stats                    # Show statistics
  mcploop test                     # Run tests
        """
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Clean command
    clean_parser = subparsers.add_parser('clean', help='Compress and finalize session')
    clean_parser.add_argument('--commit', action='store_true', help='Auto-commit changes')
    
    # Resume command
    resume_parser = subparsers.add_parser('resume', help='Load compressed context')
    resume_parser.add_argument('-o', '--output', help='Save to file instead of stdout')
    
    # Compress command
    compress_parser = subparsers.add_parser('compress', help='Compress text or file')
    compress_parser.add_argument('-t', '--text', help='Text to compress')
    compress_parser.add_argument('-f', '--file', help='File to compress')
    compress_parser.add_argument('-o', '--output', help='Output file')
    compress_parser.add_argument('--no-cache', action='store_true', help='Disable caching')
    compress_parser.add_argument('-v', '--verbose', action='store_true', help='Show metrics')
    
    # Stats command
    stats_parser = subparsers.add_parser('stats', help='Show compression statistics')
    
    # Test command
    test_parser = subparsers.add_parser('test', help='Run test suite')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    # Execute command
    cli = MCPLoopCLI()
    command_map = {
        'clean': cli.clean,
        'resume': cli.resume,
        'compress': cli.compress,
        'stats': cli.stats,
        'test': cli.test
    }
    
    command_map[args.command](args)

if __name__ == '__main__':
    main()