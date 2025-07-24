# API Reference

## Core API

### Compression

```typescript
interface CompressionOptions {
  engine: 'semantic' | 'extreme' | 'hybrid';
  quality?: number;
  maxTokens?: number;
}

function compress(text: string, options: CompressionOptions): CompressedData;
```

### Pattern Management

```typescript
interface Pattern {
  id: string;
  regex: RegExp;
  replacement: string;
  priority: number;
}

class PatternManager {
  addPattern(pattern: Pattern): void;
  removePattern(id: string): void;
  getPatterns(): Pattern[];
}
```

### Vector Operations

```typescript
interface VectorStore {
  addEmbedding(text: string, vector: number[]): void;
  search(query: string, k: number): SimilarityResult[];
  clear(): void;
}
```

## REST API Endpoints

- `POST /compress` - Compress text
- `POST /decompress` - Decompress data
- `GET /patterns` - List patterns
- `POST /patterns` - Add pattern
- `DELETE /patterns/:id` - Remove pattern