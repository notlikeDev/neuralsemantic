/**
 * Quality Scorer for Neural Semantic Compiler
 */

import {
  QualityMetrics,
  CompressionResult,
  CompressionContext,
  CompressionConfig
} from '@neurosemantic/types';

export class QualityScorer {
  private config: CompressionConfig;

  constructor(config: CompressionConfig) {
    this.config = config;
  }

  async calculateQualityScore(result: CompressionResult, context: CompressionContext): Promise<number> {
    try {
      const metrics = await this.calculateDetailedMetrics(result, context);
      result.qualityMetrics = metrics;
      return metrics.compositeScore;
    } catch (error) {
      console.error('Failed to calculate quality score:', error);
      return this.fallbackQualityScore(result, context);
    }
  }

  async calculateDetailedMetrics(result: CompressionResult, context: CompressionContext): Promise<QualityMetrics> {
    // Calculate individual metrics
    const semanticPreservation = await this.calculateSemanticPreservation(
      result.originalText,
      result.compressedText,
      context
    );

    const informationDensity = this.calculateInformationDensity(
      result.originalText,
      result.compressedText
    );

    const compressionEfficiency = this.calculateCompressionEfficiency(
      result.compressionRatio,
      context.targetCompression
    );

    const llmInterpretability = this.calculateLLMInterpretability(
      result.compressedText,
      context
    );

    const structuralPreservation = this.calculateStructuralPreservation(
      result.originalText,
      result.compressedText,
      context
    );

    const linguisticCoherence = this.calculateLinguisticCoherence(
      result.compressedText
    );

    const entityPreservation = this.calculateEntityPreservation(
      result.originalText,
      result.compressedText,
      context
    );

    // Calculate composite score
    const compositeScore = this.calculateCompositeScore({
      semanticPreservation,
      informationDensity,
      compressionEfficiency,
      llmInterpretability,
      structuralPreservation,
      linguisticCoherence,
      entityPreservation
    }, context);

    return {
      compositeScore,
      semanticPreservation,
      informationDensity,
      compressionEfficiency,
      llmInterpretability,
      structuralPreservation,
      linguisticCoherence,
      entityPreservation,
      breakdownDetails: {
        weights: this.getQualityWeights(context),
        patternMatches: result.patternMatches.length,
        processingTime: result.processingTimeMs
      }
    };
  }

  async estimateQuality(originalText: string, compressedText: string, context: CompressionContext): Promise<number> {
    // Quick quality estimation without full metrics calculation
    const compressionRatio = compressedText.length / originalText.length;
    
    // Basic checks
    let qualityScore = 1.0;

    // Penalty for extreme compression
    if (compressionRatio < 0.2) {
      qualityScore -= 0.3;
    } else if (compressionRatio < 0.3) {
      qualityScore -= 0.1;
    }

    // Penalty for broken structure
    if (this.hasStructuralIssues(compressedText)) {
      qualityScore -= 0.2;
    }

    // Bonus for preserving important elements
    if (context.preserveCode && this.codePreserved(originalText, compressedText)) {
      qualityScore += 0.1;
    }

    if (context.preserveUrls && this.urlsPreserved(originalText, compressedText)) {
      qualityScore += 0.1;
    }

    return Math.max(0, Math.min(1, qualityScore));
  }

  private async calculateSemanticPreservation(original: string, compressed: string, context: CompressionContext): Promise<number> {
    // Simplified semantic preservation calculation
    // In production, this would use more sophisticated NLP techniques
    
    const originalWords = new Set(original.toLowerCase().split(/\s+/).filter(w => w.length > 2));
    const compressedWords = new Set(compressed.toLowerCase().split(/\s+/).filter(w => w.length > 2));
    
    const intersection = new Set([...originalWords].filter(w => compressedWords.has(w)));
    const preservation = intersection.size / originalWords.size;
    
    // Adjust based on context requirements
    if (context.requiresHighQuality) {
      return Math.min(1.0, preservation * 1.2); // Boost for high-quality contexts
    }
    
    return preservation;
  }

  private calculateInformationDensity(original: string, compressed: string): number {
    const originalWordCount = original.split(/\s+/).length;
    const compressedWordCount = compressed.split(/\s+/).length;
    
    if (compressedWordCount === 0) return 0;
    
    // Information density = original information / compressed space
    return Math.min(1.0, originalWordCount / compressedWordCount / 3); // Normalize by expected 3x compression
  }

  private calculateCompressionEfficiency(actualRatio: number, targetRatio: number): number {
    const efficiency = 1 - Math.abs(actualRatio - targetRatio) / targetRatio;
    return Math.max(0, efficiency);
  }

  private calculateLLMInterpretability(compressed: string, context: CompressionContext): number {
    let score = 1.0;
    
    // Penalty for very short words that might be ambiguous
    const words = compressed.split(/\s+/);
    const veryShortWords = words.filter(w => w.length <= 2).length;
    const shortWordPenalty = Math.min(0.5, veryShortWords / words.length);
    score -= shortWordPenalty;
    
    // Penalty for broken grammar patterns
    if (this.hasGrammarIssues(compressed)) {
      score -= 0.2;
    }
    
    // Bonus for maintaining readability
    if (this.isReadable(compressed)) {
      score += 0.1;
    }
    
    return Math.max(0, Math.min(1, score));
  }

  private calculateStructuralPreservation(original: string, compressed: string, context: CompressionContext): number {
    let score = 1.0;
    
    // Check for preserved code blocks
    if (context.preserveCode) {
      const originalCodeBlocks = this.extractCodeBlocks(original);
      const compressedCodeBlocks = this.extractCodeBlocks(compressed);
      
      if (originalCodeBlocks.length > 0) {
        const preservationRate = compressedCodeBlocks.length / originalCodeBlocks.length;
        score = preservationRate;
      }
    }
    
    // Check for preserved URLs
    if (context.preserveUrls) {
      const originalUrls = this.extractUrls(original);
      const compressedUrls = this.extractUrls(compressed);
      
      if (originalUrls.length > 0) {
        const urlPreservation = compressedUrls.length / originalUrls.length;
        score = Math.min(score, urlPreservation);
      }
    }
    
    return score;
  }

  private calculateLinguisticCoherence(compressed: string): number {
    let score = 1.0;
    
    // Check for sentence structure
    const sentences = compressed.split(/[.!?]+/).filter(s => s.trim().length > 0);
    
    for (const sentence of sentences) {
      const words = sentence.trim().split(/\s+/);
      
      // Penalty for very short sentences that might be incomplete
      if (words.length < 3) {
        score -= 0.1;
      }
      
      // Penalty for sentences with too many abbreviations
      const abbreviations = words.filter(w => /^[A-Z]{2,}$/.test(w)).length;
      if (abbreviations / words.length > 0.5) {
        score -= 0.1;
      }
    }
    
    return Math.max(0, score);
  }

  private calculateEntityPreservation(original: string, compressed: string, context: CompressionContext): number {
    // Extract entities (simplified)
    const originalEntities = this.extractEntities(original);
    const compressedEntities = this.extractEntities(compressed);
    
    if (originalEntities.length === 0) return 1.0;
    
    const preservedEntities = originalEntities.filter(entity => 
      compressedEntities.some(ce => ce.toLowerCase() === entity.toLowerCase())
    );
    
    return preservedEntities.length / originalEntities.length;
  }

  private calculateCompositeScore(
    metrics: Omit<QualityMetrics, 'compositeScore' | 'breakdownDetails'>,
    context: CompressionContext
  ): number {
    const weights = this.getQualityWeights(context);
    
    const score = 
      metrics.semanticPreservation * weights.semantic +
      metrics.informationDensity * weights.density +
      metrics.compressionEfficiency * weights.efficiency +
      metrics.llmInterpretability * weights.interpretability +
      metrics.structuralPreservation * weights.structural +
      metrics.linguisticCoherence * weights.linguistic +
      metrics.entityPreservation * weights.entity;
    
    return Math.max(0, Math.min(10, score * 10)); // Scale to 0-10
  }

  private getQualityWeights(context: CompressionContext): Record<string, number> {
    if (context.requiresHighQuality) {
      return {
        semantic: 0.25,
        density: 0.15,
        efficiency: 0.10,
        interpretability: 0.20,
        structural: 0.15,
        linguistic: 0.10,
        entity: 0.05
      };
    } else {
      return {
        semantic: 0.20,
        density: 0.20,
        efficiency: 0.25,
        interpretability: 0.15,
        structural: 0.10,
        linguistic: 0.05,
        entity: 0.05
      };
    }
  }

  private fallbackQualityScore(result: CompressionResult, context: CompressionContext): number {
    // Simple fallback scoring
    let score = 5.0; // Base score
    
    // Adjust based on compression ratio
    const targetRatio = context.targetCompression;
    const actualRatio = result.compressionRatio;
    const ratioDeviation = Math.abs(actualRatio - targetRatio);
    score -= ratioDeviation * 5; // Penalty for deviation
    
    // Adjust based on pattern matches
    if (result.patternMatches.length > 0) {
      const avgConfidence = result.patternMatches.reduce((sum, m) => sum + m.confidence, 0) / result.patternMatches.length;
      score += avgConfidence * 2;
    }
    
    return Math.max(0, Math.min(10, score));
  }

  private hasStructuralIssues(text: string): boolean {
    // Check for structural problems
    return /^\s*$/.test(text) || // Empty or whitespace only
           /[{}()\[\]<>]/.test(text) && !/```/.test(text); // Unmatched brackets outside code
  }

  private hasGrammarIssues(text: string): boolean {
    // Simple grammar checks
    return /\s{2,}/.test(text) || // Multiple spaces
           /[.,!?]{2,}/.test(text) || // Multiple punctuation
           /\w[.!?]\w/.test(text); // Missing spaces after punctuation
  }

  private isReadable(text: string): boolean {
    const words = text.split(/\s+/);
    const longWords = words.filter(w => w.length > 6).length;
    return longWords / words.length < 0.3; // Less than 30% very long words
  }

  private codePreserved(original: string, compressed: string): boolean {
    const originalCode = this.extractCodeBlocks(original);
    const compressedCode = this.extractCodeBlocks(compressed);
    return originalCode.length === compressedCode.length;
  }

  private urlsPreserved(original: string, compressed: string): boolean {
    const originalUrls = this.extractUrls(original);
    const compressedUrls = this.extractUrls(compressed);
    return originalUrls.length === compressedUrls.length;
  }

  private extractCodeBlocks(text: string): string[] {
    const blocks: string[] = [];
    const matches = text.match(/```[\s\S]*?```|`[^`]+`/g);
    return matches || [];
  }

  private extractUrls(text: string): string[] {
    const matches = text.match(/https?:\/\/[^\s<>"{}|\\^`[\]]+/g);
    return matches || [];
  }

  private extractEntities(text: string): string[] {
    // Simple entity extraction (capitalized words, email patterns, etc.)
    const entities: string[] = [];
    
    // Capitalized words (potential proper nouns)
    const capitalizedWords = text.match(/\b[A-Z][a-z]+\b/g) || [];
    entities.push(...capitalizedWords);
    
    // Email addresses
    const emails = text.match(/\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b/g) || [];
    entities.push(...emails);
    
    // Numbers
    const numbers = text.match(/\b\d+(?:\.\d+)?\b/g) || [];
    entities.push(...numbers);
    
    return entities;
  }
}