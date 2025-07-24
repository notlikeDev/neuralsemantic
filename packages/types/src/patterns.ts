/**
 * Pattern-related types for Neural Semantic Compiler
 */

/**
 * Pattern type enumeration
 */
export enum PatternType {
  PHRASE = "phrase",
  COMPOUND = "compound", 
  WORD = "word",
  ABBREVIATION = "abbreviation",
  STRUCTURE = "structure"
}

/**
 * Compression pattern definition
 */
export interface Pattern {
  id?: number;
  original: string;
  compressed: string;
  patternType: PatternType;
  priority: number;
  domain: string;
  language: string;
  frequency: number;
  successRate: number;
  version: number;
  isActive: boolean;
  metadata?: Record<string, any>;
  createdAt?: Date;
  updatedAt?: Date;
}

/**
 * Pattern creation input
 */
export interface PatternInput {
  original: string;
  compressed: string;
  patternType?: PatternType;
  priority?: number;
  domain?: string;
  language?: string;
}

/**
 * Pattern search filters
 */
export interface PatternFilters {
  domain?: string;
  patternType?: PatternType;
  language?: string;
  minPriority?: number;
  maxPriority?: number;
  isActive?: boolean;
  limit?: number;
}

/**
 * Pattern statistics
 */
export interface PatternStats {
  totalPatterns: number;
  patternsByDomain: Record<string, number>;
  patternsByType: Record<string, number>;
  averagePriority: number;
  averageSuccessRate: number;
  mostUsedPatterns: Array<{
    pattern: Pattern;
    usage: number;
  }>;
}

/**
 * Pattern conflict information
 */
export interface PatternConflict {
  pattern1: Pattern;
  pattern2: Pattern;
  conflictType: ConflictType;
  severity: ConflictSeverity;
  suggestions: string[];
}

/**
 * Pattern conflict types
 */
export enum ConflictType {
  CIRCULAR_REFERENCE = "circular_reference",
  AMBIGUOUS_COMPRESSION = "ambiguous_compression", 
  SUBSTRING_CONFLICT = "substring_conflict",
  COMPRESSED_COLLISION = "compressed_collision"
}

/**
 * Pattern conflict severity levels
 */
export enum ConflictSeverity {
  LOW = "low",
  MEDIUM = "medium",
  HIGH = "high", 
  CRITICAL = "critical"
}

/**
 * New pattern discovered through learning
 */
export interface NewPattern {
  original: string;
  compressed: string;
  frequency: number;
  estimatedSavings: number;
  confidence: number;
}

/**
 * Candidate phrase for pattern learning
 */
export interface CandidatePhrase {
  text: string;
  frequency: number;
  length: number;
  wordCount: number;
}
EOF < /dev/null