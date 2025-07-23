# MCPLoop

MCPLoop is a Claude Code CLI automation tool that uses Neural Semantic compression to optimize context management for AI-assisted development.

## What is MCPLoop?

MCPLoop solves the context limit problem when working with Claude Code CLI by:

1. **Compressing** your project context using Neural Semantic technology
2. **Managing** conversation sessions across multiple interactions
3. **Tracking** project goals and progress automatically
4. **Optimizing** token usage to reduce API costs

## Installation

```bash
# From the neuralsemantic project root
pip install -e .

# Or install just mcploop
cd mcploop
pip install -e .
```

## Quick Start

```bash
# Initialize MCPLoop in your project
mcploop init

# After working on your project, compress the context
mcploop clean

# Resume conversation with compressed context
mcploop resume

# Check status
mcploop status
```

## Commands

### `mcploop init`
Initialize MCPLoop in your project directory. Creates necessary folders and configuration.

### `mcploop clean`
Finalize your current session:
- Analyzes recent git commits
- Updates project goals
- Compresses documentation using Neural Semantic
- Saves optimized context

Options:
- `--commit` - Commit changes after cleaning
- `--no-compress` - Skip compression (for debugging)

### `mcploop resume`
Load the compressed context for Claude:
- Loads latest saved context
- Shows token statistics
- Outputs to stdout or file

Options:
- `--output FILE` - Save to file instead of stdout
- `--decompress` - Attempt to decompress the context

### `mcploop status`
Show current session information:
- Current git branch
- Recent sessions
- Current goals

Options:
- `--all` - Show all sessions
- `--limit N` - Number of sessions to show

### `mcploop patterns`
Manage compression patterns:
- List current patterns
- Search for patterns
- Add custom patterns

## Project Structure

After initialization:

```
your-project/
├── docs/           # Project documentation (included in context)
│   ├── goals.md    # Project goals (auto-updated)
│   └── *.md        # Other documentation
├── context/        # Saved compressed contexts
├── .mcploop/       # MCPLoop configuration
│   ├── config/
│   └── cache/
└── LATEST_CONTEXT.md  # Most recent compressed context
```

## Configuration

Edit `.mcploop/config/mcploop.json`:

```json
{
  "version": "1.0",
  "compression": {
    "enabled": true,
    "engine": "neuralsemantic"
  },
  "context": {
    "include_patterns": ["*.md", "*.py", "*.ts"],
    "exclude_patterns": ["node_modules", "__pycache__"]
  }
}
```

## Integration with Claude Code CLI

1. Run `mcploop clean` after making significant changes
2. Copy the output of `mcploop resume` into Claude
3. Claude will have full context with 30-50% fewer tokens

## How It Works

MCPLoop uses the Neural Semantic Compiler to:

1. **Analyze** your documentation structure
2. **Apply** context-aware compression
3. **Preserve** code blocks and important formatting
4. **Optimize** for Claude's understanding

Example compression:
```
Original: "Build a production-ready desktop application"
Compressed: "bld prod-rdy dsktp app"
Tokens saved: ~40%
```

## Best Practices

1. **Keep docs/ updated** - This is your primary context source
2. **Use semantic commit messages** - They help track progress
3. **Run clean regularly** - Keeps context fresh and relevant
4. **Review compression** - Check warnings for quality issues

## Troubleshooting

### No context found
Run `mcploop init` first, then add documentation to `docs/`

### Low compression rate
- Check if your content has many code blocks (not compressed)
- Review warnings in compression output
- Consider adding domain-specific patterns

### Context too large
- Split documentation into focused files
- Use `.mcploop/config/mcploop.json` to exclude unnecessary files
- Increase compression aggressiveness (coming soon)

## Advanced Usage

### Custom Patterns

Add domain-specific compression patterns:

```bash
mcploop patterns "machine learning" --add "ml"
mcploop patterns "artificial intelligence" --add "ai"
```

### Batch Processing

Compress multiple projects:

```bash
for dir in project1 project2 project3; do
  cd $dir && mcploop clean --commit
done
```

## Contributing

MCPLoop is part of the Neural Semantic project. Contributions welcome!

## License

MIT License - See LICENSE file for details.