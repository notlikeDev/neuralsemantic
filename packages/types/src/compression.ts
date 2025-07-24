/**
 * Compression-related types for Neural Semantic Compiler
 */

/**
 * Compression level enumeration
 */
export enum CompressionLevel {
  NONE = "none",         // Code blocks, no compression
  LIGHT = "light",       // Headers, minimal compression
  BALANCED = "balanced", // Paragraphs, moderate compression
  AGGRESSIVE = "aggressive" // Lists, maximum compression
}

/**
 * Compression context for operations
 */
export interface CompressionContext {
  level: CompressionLevel;
  domain?: string;
  language: string;
  preserveCode: boolean;
  preserveUrls: boolean;
  preserveNumbers: boolean;
  targetCompression: number;
  requiresHighQuality: boolean;
  contextType: string;
}

/**
 * Result of a compression operation
 */
export interface CompressionResult {
  originalText: string;
  compressedText: string;
  originalTokens: number;
  compressedTokens: number;
  compressionRatio: number;
  qualityScore: number;
  patternMatches: PatternMatch[];
  processingTimeMs: number;
  engineUsed: string;
  warnings: string[];
  qualityMetrics?: QualityMetrics;
  sessionId?: string;
}

/**
 * Pattern match result
 */
export interface PatternMatch {
  pattern: Pattern;
  position: number;
  originalText: string;
  compressedText: string;
  confidence: number;
  context: string;
}

/**
 * Quality assessment metrics
 */
export interface QualityMetrics {
  compositeScore: number;
  semanticPreservation: number;
  informationDensity: number;
  compressionEfficiency: number;
  llmInterpretability: number;
  structuralPreservation: number;
  linguisticCoherence: number;
  entityPreservation: number;
  breakdownDetails: Record<string, any>;
}

/**
 * Helper functions
 */
export interface CompressionResultHelpers {
  getTokenSavings(): number;
  getSavingsPercentage(): number;
}

// Extend CompressionResult with helper methods
declare module './compression' {
  interface CompressionResult extends CompressionResultHelpers {}
}
EOF < /dev/null