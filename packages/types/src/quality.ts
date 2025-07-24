/**
 * Quality assessment types for Neural Semantic Compiler
 */

import { PatternMatch } from './compression';

/**
 * Quality scorer interface
 */
export interface QualityScorer {
  calculateQualityScore(
    original: string,
    compressed: string,
    matches: PatternMatch[],
    context: any
  ): Promise<number>;
  
  calculateComprehensiveQuality(
    original: string,
    compressed: string,
    context: any
  ): Promise<QualityMetrics>;
}

/**
 * Quality metrics breakdown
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
  breakdownDetails: QualityBreakdown;
}

/**
 * Detailed quality breakdown
 */
export interface QualityBreakdown {
  semanticModelsAgreement: number;
  compressionRatio: number;
  tokenReduction: number;
  conceptPreservationMap: Record<string, number>;
  [key: string]: any;
}

/**
 * Quality threshold configuration
 */
export interface QualityThresholds {
  minimum: number;
  target: number;
  excellent: number;
  semanticPreservation: number;
  compressionEfficiency: number;
}

/**
 * Quality validation result
 */
export interface QualityValidationResult {
  passes: boolean;
  score: number;
  issues: QualityIssue[];
  recommendations: string[];
}

/**
 * Quality issue
 */
export interface QualityIssue {
  type: QualityIssueType;
  severity: QualityIssueSeverity;
  description: string;
  suggestion?: string;
}

/**
 * Quality issue types
 */
export enum QualityIssueType {
  OVER_COMPRESSION = "over_compression",
  UNDER_COMPRESSION = "under_compression",
  SEMANTIC_LOSS = "semantic_loss",
  CONTEXT_MISMATCH = "context_mismatch",
  PATTERN_CONFLICT = "pattern_conflict"
}

/**
 * Quality issue severity levels
 */
export enum QualityIssueSeverity {
  LOW = "low",
  MEDIUM = "medium", 
  HIGH = "high",
  CRITICAL = "critical"
}

/**
 * Quality assessment context
 */
export interface QualityAssessmentContext {
  domain?: string;
  contentType?: string;
  targetAudience?: string;
  criticalityLevel?: QualityCriticality;
  customThresholds?: Partial<QualityThresholds>;
}

/**
 * Quality criticality levels
 */
export enum QualityCriticality {
  LOW = "low",           // Informal content, aggressive compression OK
  MEDIUM = "medium",     // Standard content, balanced approach  
  HIGH = "high",         // Important content, conservative compression
  CRITICAL = "critical"  // Mission-critical content, minimal compression
}
EOF < /dev/null