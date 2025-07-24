/**
 * Similarity and vector search types for Neural Semantic Compiler
 */

import { Pattern } from './patterns';

/**
 * Similar pattern from vector search
 */
export interface SimilarPattern {
  original: string;
  compressed: string;
  similarity: number;
  patternType: string;
  domain: string;
  priority: number;
  confidence: number;
  semanticBreakdown?: Record<string, number>;
}

/**
 * Semantic concept for analysis
 */
export interface SemanticConcept {
  text: string;
  type: string;
  importance: number;
  contextRelevance: number;
}

/**
 * Vector search configuration
 */
export interface VectorSearchConfig {
  modelName: string;
  persistDirectory: string;
  similarityThreshold: number;
  maxResults: number;
  enableGpu: boolean;
}

/**
 * Similarity search engine interface
 */
export interface SimilaritySearchEngine {
  findSimilarPatterns(
    text: string,
    patterns: Pattern[],
    context: any,
    nResults?: number
  ): Promise<SimilarPattern[]>;
  
  explainSimilarity(
    text: string,
    pattern: Pattern,
    context: any
  ): Promise<SimilarityExplanation>;
}

/**
 * Similarity explanation
 */
export interface SimilarityExplanation {
  queryText: string;
  patternOriginal: string;
  patternCompressed: string;
  similarityMetrics: Record<string, number>;
  weightsUsed: Record<string, number>;
  threshold: number;
  explanation: Record<string, string>;
}

/**
 * Vector store interface
 */
export interface VectorStore {
  enabled: boolean;
  addPattern(pattern: Pattern): Promise<void>;
  findSimilarPatterns(
    text: string,
    nResults?: number,
    threshold?: number,
    domain?: string
  ): Promise<SimilarPattern[]>;
  getCollectionStats(): Promise<VectorStoreStats>;
  clearCollection(): Promise<void>;
}

/**
 * Vector store statistics
 */
export interface VectorStoreStats {
  enabled: boolean;
  totalPatterns: number;
  collectionName: string;
  modelName: string;
  error?: string;
}

/**
 * Embedding manager interface
 */
export interface EmbeddingManager {
  getEmbedding(text: string): Promise<number[]>;
  similarity(text1: string, text2: string): Promise<number>;
  batchEncode(texts: string[]): Promise<number[][]>;
  getCacheStats(): EmbeddingCacheStats;
  clearCache(): void;
}

/**
 * Embedding cache statistics
 */
export interface EmbeddingCacheStats {
  enabled: boolean;
  modelName: string;
  cacheSize: number;
  cacheHits: number;
  cacheMisses: number;
  hitRate: number;
}
EOF < /dev/null