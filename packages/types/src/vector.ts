/**
 * Vector store and similarity search type definitions
 */

import { Pattern, SimilarPattern } from './index';

export interface VectorStore {
  initialize(config: VectorStoreConfig): Promise<void>;
  addPattern(pattern: Pattern): Promise<void>;
  addPatterns(patterns: Pattern[]): Promise<void>;
  findSimilar(text: string, options: SimilaritySearchOptions): Promise<SimilarPattern[]>;
  updatePattern(patternId: string, updates: Partial<Pattern>): Promise<boolean>;
  deletePattern(patternId: string): Promise<boolean>;
  getStats(): Promise<VectorStoreStats>;
  clear(): Promise<void>;
  close(): Promise<void>;
}

export interface VectorStoreConfig {
  provider: 'chromadb' | 'pinecone' | 'weaviate' | 'qdrant' | 'milvus';
  connectionString?: string;
  apiKey?: string;
  collectionName: string;
  dimensions: number;
  embeddingModel: string;
  persistDirectory?: string;
  indexOptions?: VectorIndexOptions;
  batchSize?: number;
  maxRetries?: number;
  timeout?: number;
}

export interface VectorIndexOptions {
  metric: 'cosine' | 'euclidean' | 'dot_product' | 'manhattan';
  efConstruction?: number;
  m?: number;
  maxElements?: number;
  randomSeed?: number;
  spaceType?: string;
  indexType?: 'hnsw' | 'ivf' | 'brute_force';
}

export interface SimilaritySearchOptions {
  threshold?: number;
  maxResults?: number;
  filter?: VectorFilter;
  includeMetadata?: boolean;
  includeDistances?: boolean;
  searchParams?: Record<string, any>;
}

export interface VectorFilter {
  domain?: string | string[];
  patternType?: string | string[];
  language?: string | string[];
  priority?: {
    min?: number;
    max?: number;
  };
  createdAfter?: number;
  customFilters?: Record<string, any>;
}

export interface VectorStoreStats {
  totalVectors: number;
  indexSize: number;
  memoryUsage: number;
  queryPerformance: {
    averageQueryTime: number;
    queriesPerSecond: number;
    indexUtilization: number;
  };
  distributionStats: {
    domainDistribution: Record<string, number>;
    typeDistribution: Record<string, number>;
    languageDistribution: Record<string, number>;
  };
  healthStatus: 'healthy' | 'degraded' | 'unhealthy';
  lastUpdated: number;
}

export interface EmbeddingProvider {
  name: string;
  modelName: string;
  dimensions: number;
  maxTokens: number;
  
  generateEmbedding(text: string): Promise<number[]>;
  generateEmbeddings(texts: string[]): Promise<number[][]>;
  calculateSimilarity(embedding1: number[], embedding2: number[]): number;
  
  getModelInfo(): EmbeddingModelInfo;
  isHealthy(): Promise<boolean>;
}

export interface EmbeddingModelInfo {
  name: string;
  version: string;
  dimensions: number;
  maxTokens: number;
  languages: string[];
  specializations: string[];
  performance: {
    throughput: number; // embeddings per second
    latency: number; // ms per embedding
    accuracy: number; // similarity correlation score
  };
  pricing?: {
    costPerThousandTokens: number;
    currency: string;
  };
}

export interface EmbeddingCache {
  get(text: string): Promise<number[] | null>;
  set(text: string, embedding: number[], ttl?: number): Promise<void>;
  delete(text: string): Promise<boolean>;
  clear(): Promise<void>;
  getStats(): Promise<{
    size: number;
    hitRate: number;
    missRate: number;
    evictions: number;
  }>;
}

export interface SimilarityCalculator {
  cosine(a: number[], b: number[]): number;
  euclidean(a: number[], b: number[]): number;
  dotProduct(a: number[], b: number[]): number;
  manhattan(a: number[], b: number[]): number;
  
  batchSimilarity(query: number[], candidates: number[][], metric?: string): number[];
  findTopK(query: number[], candidates: number[][], k: number, metric?: string): Array<{
    index: number;
    similarity: number;
  }>;
}

export interface VectorSearchResult {
  pattern: Pattern;
  similarity: number;
  distance: number;
  metadata: Record<string, any>;
  embedding?: number[];
}

export interface VectorBatchOperation {
  operation: 'add' | 'update' | 'delete';
  patterns?: Pattern[];
  patternIds?: string[];
  updates?: Array<{ id: string; updates: Partial<Pattern> }>;
}

export interface VectorBatchResult {
  successful: number;
  failed: number;
  errors: Array<{
    operation: VectorBatchOperation;
    error: string;
  }>;
  processingTime: number;
}

// Advanced vector operations
export interface VectorAnalytics {
  calculateClusterAnalysis(): Promise<{
    clusters: Array<{
      centroid: number[];
      patterns: string[];
      avgSimilarity: number;
      domain?: string;
    }>;
    silhouetteScore: number;
    optimalClusters: number;
  }>;
  
  findOutliers(threshold?: number): Promise<Array<{
    pattern: Pattern;
    outlierScore: number;
    nearestNeighbors: SimilarPattern[];
  }>>;
  
  analyzeSimilarityDistribution(): Promise<{
    mean: number;
    std: number;
    distribution: number[];
    percentiles: Record<string, number>;
  }>;
  
  detectDuplicates(threshold?: number): Promise<Array<{
    pattern1: Pattern;
    pattern2: Pattern;
    similarity: number;
  }>>;
}

export interface VectorMigration {
  fromVersion: string;
  toVersion: string;
  description: string;
  
  migrate(store: VectorStore): Promise<{
    success: boolean;
    migratedCount: number;
    errors: string[];
    backupPath?: string;
  }>;
  
  rollback?(store: VectorStore, backupPath: string): Promise<boolean>;
}

export interface VectorReplication {
  sourceStore: VectorStore;
  targetStores: VectorStore[];
  replicationMode: 'real-time' | 'batch' | 'scheduled';
  conflictResolution: 'source-wins' | 'target-wins' | 'merge' | 'manual';
  
  startReplication(): Promise<void>;
  stopReplication(): Promise<void>;
  syncNow(): Promise<ReplicationResult>;
  getReplicationStatus(): Promise<ReplicationStatus>;
}

export interface ReplicationResult {
  synchronized: number;
  conflicts: number;
  errors: number;
  startTime: number;
  endTime: number;
  details: Array<{
    operation: string;
    patternId: string;
    status: 'success' | 'conflict' | 'error';
    message?: string;
  }>;
}

export interface ReplicationStatus {
  isActive: boolean;
  lastSync: number;
  pendingOperations: number;
  totalSynced: number;
  totalConflicts: number;
  totalErrors: number;
  health: 'healthy' | 'degraded' | 'error';
}

// Vector search enhancements
export interface HybridSearch {
  vectorWeight: number; // 0-1
  keywordWeight: number; // 0-1
  
  search(query: string, options: SimilaritySearchOptions & {
    keywordBoost?: Record<string, number>;
    vectorBoost?: Record<string, number>;
  }): Promise<SimilarPattern[]>;
}

export interface SemanticRouter {
  routes: Array<{
    pattern: RegExp | string;
    vectorStore: VectorStore;
    weight: number;
  }>;
  
  route(query: string): Promise<{
    selectedStore: VectorStore;
    confidence: number;
    alternatives: Array<{
      store: VectorStore;
      confidence: number;
    }>;
  }>;
}

export interface VectorPerformanceProfiler {
  startProfiling(operationType: string): string; // returns session ID
  endProfiling(sessionId: string): VectorPerformanceMetrics;
  
  getAggregatedMetrics(timeRange?: {
    start: number;
    end: number;
  }): Promise<VectorPerformanceReport>;
}

export interface VectorPerformanceMetrics {
  operationType: string;
  duration: number;
  memoryUsage: number;
  ioOperations: number;
  cacheHits: number;
  cacheMisses: number;
  vectorsProcessed: number;
  throughput: number;
}

export interface VectorPerformanceReport {
  timeRange: { start: number; end: number };
  totalOperations: number;
  operationBreakdown: Record<string, VectorPerformanceMetrics>;
  averageMetrics: VectorPerformanceMetrics;
  bottlenecks: Array<{
    operation: string;
    issue: string;
    impact: 'low' | 'medium' | 'high';
    recommendation: string;
  }>;
  trends: Array<{
    metric: string;
    trend: 'improving' | 'stable' | 'degrading';
    changePercent: number;
  }>;
}