# Reorganization Plan: MCPLoop + Neural Semantic

## Overview
Separating the project into two distinct components:
1. **MCPLoop** - Automation application using Claude Code CLI
2. **NeuralSemantic** - Semantic compression engine

## New Directory Structure

```
neuralsemantic/
├── mcploop/                    # Automation application
│   ├── src/
│   │   ├── cli.py             # MCPLoop CLI entry point
│   │   ├── context_manager.py # Context management for Claude
│   │   ├── session.py         # Session handling
│   │   └── git_analyzer.py    # Git integration
│   ├── config/
│   │   └── mcploop.json       # MCPLoop specific config
│   ├── context/               # Saved contexts
│   └── README.md
│
├── neuralsemantic/            # Compression engine (from nsc/)
│   ├── src/
│   │   ├── engine.py         # Main compression engine
│   │   ├── patterns/         # Pattern management
│   │   ├── parser.py         # Context parser
│   │   └── metrics.py        # Compression metrics
│   ├── patterns/             # Pattern definitions
│   │   ├── screep_safe.json
│   │   └── domains/          # Domain-specific patterns
│   ├── cli.py               # Standalone CLI
│   └── __init__.py
│
├── src/                      # Shared Python modules
│   ├── core/
│   │   ├── compressor.py    # To be refactored
│   │   └── compression_modules/
│   └── utils/
│       └── logger.py
│
├── docs/
│   ├── api/                 # API documentation
│   │   ├── mcploop.md
│   │   └── neuralsemantic.md
│   ├── architecture/
│   └── guides/
│
├── tests/
│   ├── mcploop/
│   └── neuralsemantic/
│
├── pyproject.toml
├── README.md
└── requirements.txt
```

## Migration Steps

### Phase 1: Create New Structure
1. Create mcploop/ directory
2. Create neuralsemantic/ directory
3. Move nsc/* → neuralsemantic/
4. Update imports and references

### Phase 2: Refactor Core Components
1. Split compressor.py into:
   - engine.py (core compression logic)
   - pattern_manager.py (pattern handling)
   - metrics.py (performance tracking)
2. Extract MCPLoop specific code to mcploop/src/

### Phase 3: Update Naming
1. NSC → NeuralSemantic in all files
2. nsc commands → neuralsemantic commands
3. Update configuration files

### Phase 4: Documentation
1. Create API documentation
2. Update README files
3. Add architecture diagrams

## Key Changes

### MCPLoop (mcploop/)
- Focus on Claude Code CLI automation
- Context management and optimization
- Session handling
- Git integration for context building

### NeuralSemantic (neuralsemantic/)
- Pure compression engine
- Pattern management
- Multi-domain support
- Standalone CLI for testing

### Benefits
1. Clear separation of concerns
2. MCPLoop can use NeuralSemantic as a library
3. NeuralSemantic can be used independently
4. Easier to maintain and scale
5. Ready for the roadmap vision (npm packages, etc.)