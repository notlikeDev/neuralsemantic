/**
 * NSC Engine - Motor principal do Neural Semantic Compiler
 * Sistema completo com todas as features
 */

import { ContextParser, Context, ContentType } from './context-parser';
import { PatternGenerator, SmartPattern } from './pattern-generator';

interface CompressOptions {
  preserveCodeBlocks?: boolean;
  preserveHeaders?: boolean;
  minSavingsThreshold?: number;
  enableCache?: boolean;
  debugMode?: boolean;
}

interface CompressMetrics {
  originalChars: number;
  compressedChars: number;
  originalTokens: number;
  compressedTokens: number;
  charReduction: number;
  tokenReduction: number;
  patternsApplied: number;
  processingTimeMs: number;
  compressionQuality: 'excellent' | 'good' | 'fair' | 'poor';
}

interface CompressResult {
  original: string;
  compressed: string;
  metrics: CompressMetrics;
  appliedPatterns: Array<{
    pattern: string;
    count: number;
    savings: number;
  }>;
  warnings: string[];
}

class NSCEngine {
  private contextParser = new ContextParser();
  private patternGenerator = new PatternGenerator();
  private patterns: SmartPattern[] = [];
  private patternMap = new Map<string, SmartPattern>();
  private cache = new Map<string, CompressResult>();
  
  constructor() {
    this.initialize();
  }
  
  private initialize(): void {
    // Gera e filtra padrões seguros
    const allPatterns = this.patternGenerator.generatePatterns();
    this.patterns = this.patternGenerator.filterSafePatterns(allPatterns);
    
    // Cria mapa para busca rápida
    this.patterns.forEach(p => {
      this.patternMap.set(p.original.toLowerCase(), p);
    });
    
    console.log(`NSC Engine initialized with ${this.patterns.length} patterns`);
  }
  
  compress(text: string, options: CompressOptions = {}): CompressResult {
    const startTime = performance.now();
    
    // Check cache
    if (options.enableCache) {
      const cached = this.cache.get(text);
      if (cached) return cached;
    }
    
    // Analisa contexto
    const contextMap = this.contextParser.analyzeText(text);
    
    // Prepara resultado
    let compressed = text;
    const appliedPatterns = new Map<string, number>();
    const warnings: string[] = [];
    let totalReplacements = 0;
    
    // Aplica padrões por tipo (ordem importante!)
    const patternTypes: Array<'phrase' | 'compound' | 'word' | 'abbrev'> = 
      ['phrase', 'compound', 'word', 'abbrev'];
    
    for (const type of patternTypes) {
      const typePatterns = this.patterns.filter(p => p.type === type);
      
      for (const pattern of typePatterns) {
        const regex = this.createSmartRegex(pattern);
        let count = 0;
        
        compressed = compressed.replace(regex, (match, ...args) => {
          const offset = args[args.length - 2];
          
          // Verifica contexto
          const context = contextMap.get(offset);
          if (!this.shouldApplyPattern(pattern, context, options)) {
            return match;
          }
          
          count++;
          totalReplacements++;
          return pattern.compressed;
        });
        
        if (count > 0) {
          appliedPatterns.set(pattern.original, count);
        }
      }
    }
    
    // Valida qualidade
    const quality = this.assessQuality(text, compressed, totalReplacements);
    if (quality === 'poor' && !options.debugMode) {
      warnings.push('Compression quality is poor. Consider adjusting patterns.');
    }
    
    // Calcula métricas
    const metrics: CompressMetrics = {
      originalChars: text.length,
      compressedChars: compressed.length,
      originalTokens: this.estimateTokens(text),
      compressedTokens: this.estimateTokens(compressed),
      charReduction: ((text.length - compressed.length) / text.length) * 100,
      tokenReduction: 0, // calculado abaixo
      patternsApplied: appliedPatterns.size,
      processingTimeMs: performance.now() - startTime,
      compressionQuality: quality
    };
    
    metrics.tokenReduction = ((metrics.originalTokens - metrics.compressedTokens) / metrics.originalTokens) * 100;
    
    // Prepara resultado final
    const result: CompressResult = {
      original: text,
      compressed,
      metrics,
      appliedPatterns: Array.from(appliedPatterns.entries()).map(([pattern, count]) => ({
        pattern,
        count,
        savings: (this.patternMap.get(pattern.toLowerCase())?.savings || 0) * count
      })).sort((a, b) => b.savings - a.savings),
      warnings
    };
    
    // Cache resultado
    if (options.enableCache) {
      this.cache.set(text, result);
    }
    
    return result;
  }
  
  decompile(compressed: string): string {
    let decompiled = compressed;
    
    // Aplica padrões na ordem reversa
    const reversePatterns = [...this.patterns].reverse();
    
    for (const pattern of reversePatterns) {
      const regex = new RegExp(
        pattern.compressed.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'),
        'g'
      );
      decompiled = decompiled.replace(regex, pattern.original);
    }
    
    return decompiled;
  }
  
  private createSmartRegex(pattern: SmartPattern): RegExp {
    const escaped = pattern.original.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    
    // Adiciona word boundaries apenas se apropriado
    const needsWordBoundary = /^\w/.test(pattern.original) && /\w$/.test(pattern.original);
    
    if (needsWordBoundary) {
      return new RegExp(`\\b${escaped}\\b`, 'gi');
    } else {
      return new RegExp(escaped, 'gi');
    }
  }
  
  private shouldApplyPattern(
    pattern: SmartPattern, 
    context: Context | undefined,
    options: CompressOptions
  ): boolean {
    if (!context) return true;
    
    // Não comprime em blocos de código
    if (context.type === ContentType.CODE_BLOCK && options.preserveCodeBlocks !== false) {
      return false;
    }
    
    // Compressão leve em headers
    if (context.type === ContentType.HEADER && options.preserveHeaders) {
      return pattern.type !== 'abbrev'; // Permite apenas padrões maiores
    }
    
    // Verifica threshold de economia
    if (options.minSavingsThreshold && pattern.savings < options.minSavingsThreshold) {
      return false;
    }
    
    // Aplica baseado no nível de compressão do contexto
    switch (context.compressionLevel) {
      case 'none': return false;
      case 'light': return pattern.type === 'phrase' || pattern.type === 'compound';
      case 'normal': return pattern.type !== 'abbrev' || pattern.savings > 2;
      case 'aggressive': return true;
      default: return true;
    }
  }
  
  private assessQuality(original: string, compressed: string, replacements: number): 'excellent' | 'good' | 'fair' | 'poor' {
    const reduction = ((original.length - compressed.length) / original.length) * 100;
    const replacementDensity = replacements / (original.split(/\s+/).length);
    
    if (reduction > 40 && replacementDensity > 0.5) return 'excellent';
    if (reduction > 25 && replacementDensity > 0.3) return 'good';
    if (reduction > 15 && replacementDensity > 0.2) return 'fair';
    return 'poor';
  }
  
  private estimateTokens(text: string): number {
    // Estimativa mais precisa considerando pontuação e espaços
    const words = text.match(/\b\w+\b/g) || [];
    const punctuation = text.match(/[^\w\s]/g) || [];
    return Math.ceil(words.length * 1.3 + punctuation.length * 0.3);
  }
  
  // Métodos públicos adicionais
  
  getPatternStats(): {
    total: number;
    byType: Record<string, number>;
    topPatterns: SmartPattern[];
  } {
    const byType: Record<string, number> = {};
    
    this.patterns.forEach(p => {
      byType[p.type] = (byType[p.type] || 0) + 1;
    });
    
    return {
      total: this.patterns.length,
      byType,
      topPatterns: this.patterns.slice(0, 20)
    };
  }
  
  suggestNewPatterns(text: string): SmartPattern[] {
    return this.patternGenerator.analyzeForNewPatterns(text, this.patterns);
  }
  
  clearCache(): void {
    this.cache.clear();
  }
}

export { NSCEngine, CompressOptions, CompressResult, CompressMetrics };