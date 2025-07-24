/**
 * Configuration types for Neural Semantic Compiler
 */

import { CompressionLevel } from './compression';

/**
 * Database configuration
 */
export interface DatabaseConfig {
  path: string;
  connectionPoolSize: number;
  enableWalMode: boolean;
  cacheSizeMb: number;
}

/**
 * Vector configuration
 */
export interface VectorConfig {
  modelName: string;
  persistDirectory: string;
  similarityThreshold: number;
  maxResults: number;
  enableGpu: boolean;
}

/**
 * Compression configuration
 */
export interface CompressionConfig {
  defaultLevel: CompressionLevel;
  preserveCode: boolean;
  preserveUrls: boolean;
  preserveNumbers: boolean;
  minCompressionRatio: number;
  maxCompressionRatio: number;
  semanticThreshold: number;
  targetSemanticScore: number;
}

/**
 * Learning configuration
 */
export interface LearningConfig {
  enableAutoDiscovery: boolean;
  minPatternFrequency: number;
  patternQualityThreshold: number;
  feedbackLearningRate: number;
}

/**
 * Main compiler configuration
 */
export interface CompilerConfig {
  database: DatabaseConfig;
  vector: VectorConfig;
  compression: CompressionConfig;
  learning: LearningConfig;
  
  // Logging configuration
  logLevel: string;
  logFile?: string;
  
  // Performance settings
  enableCaching: boolean;
  cacheTtlSeconds: number;
  maxCacheSize: number;
  
  // Domain-specific settings
  activeDomains: string[];
  domainWeights: Record<string, number>;
}

/**
 * Configuration manager interface
 */
export interface ConfigManager {
  loadConfig(configPath?: string): Promise<CompilerConfig>;
  createDefaultConfig(): CompilerConfig;
  validateConfig(config: CompilerConfig): ValidationResult;
}

/**
 * Configuration validation result
 */
export interface ValidationResult {
  isValid: boolean;
  errors: string[];
  warnings: string[];
}

/**
 * Runtime configuration options
 */
export interface RuntimeConfig {
  verbose?: boolean;
  quiet?: boolean;
  configFile?: string;
  enableMetrics?: boolean;
  enableDebug?: boolean;
}
EOF < /dev/null