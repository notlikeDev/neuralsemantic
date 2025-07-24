/**
 * Engine-related types for Neural Semantic Compiler
 */

import { CompressionContext, CompressionResult } from './compression';

/**
 * Base compression engine interface
 */
export interface CompressionEngine {
  name: string;
  compress(text: string, context: CompressionContext): Promise<CompressionResult>;
  getCapabilities(): EngineCapabilities;
  getEngineInfo(): EngineInfo;
}

/**
 * Engine capabilities
 */
export interface EngineCapabilities {
  patternMatching: boolean;
  semanticAnalysis: boolean;
  contextAwareness: boolean;
  vectorSimilarity: boolean;
  learning: boolean;
  qualityValidation?: boolean;
  selectiveDecompression?: boolean;
}

/**
 * Engine information
 */
export interface EngineInfo {
  name: string;
  type: string;
  version?: string;
  description?: string;
  tokenizerAvailable: boolean;
  capabilities: EngineCapabilities;
}

/**
 * Engine comparison result
 */
export interface EngineComparison {
  [engineName: string]: {
    result?: CompressionResult;
    error?: string;
    performance: {
      compressionRatio: number;
      qualityScore: number;
      tokenSavings: number;
      processingTimeMs: number;
    };
  };
}

/**
 * Engine recommendation
 */
export interface EngineRecommendation {
  optimalEngine: string;
  reasoning: string;
  alternatives: Array<{
    engine: string;
    reason: string;
    score: number;
  }>;
}

/**
 * Engine factory interface
 */
export interface EngineFactory {
  getEngine(name: string): CompressionEngine | null;
  getRecommendedEngine(context: CompressionContext): CompressionEngine;
  compareEngines(text: string, context: CompressionContext): Promise<EngineComparison>;
  getEngineRecommendations(text: string, context: CompressionContext): EngineRecommendation;
  getAvailableEngines(): string[];
  getEngineStats(): EngineStats;
}

/**
 * Engine statistics
 */
export interface EngineStats {
  totalEngines: number;
  availableEngines: string[];
  defaultEngine: string;
  enginePerformance: Record<string, {
    usageCount: number;
    averageCompressionRatio: number;
    averageQualityScore: number;
    averageProcessingTime: number;
  }>;
}

/**
 * Engine configuration
 */
export interface EngineConfig {
  defaultEngine?: string;
  enabledEngines?: string[];
  engineSettings?: Record<string, any>;
}
EOF < /dev/null