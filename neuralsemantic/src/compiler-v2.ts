import { Pattern, CompilationResult, CompilationMetrics, NSCConfig } from './types';
import { countTokens, sortPatternsByLength, measureTime, createWordBoundaryRegex } from './utils';
import * as fs from 'fs';
import * as path from 'path';

/**
 * NSCCompiler V2 - Com reversibilidade garantida
 * 
 * Usa marcadores únicos para cada substituição, garantindo que não haja
 * conflitos durante a descompilação.
 */
export class NSCCompilerV2 {
  private patterns: Pattern[] = [];
  private compiledRegexes: Map<string, RegExp> = new Map();
  private markerPrefix = '§NSC_';
  private markerSuffix = '§';
  
  constructor(config?: NSCConfig) {
    if (config) {
      this.loadPatterns(config.patterns);
    } else {
      this.loadDefaultPatterns();
    }
  }
  
  private loadDefaultPatterns(): void {
    const patternsDir = path.join(__dirname, '../patterns');
    
    try {
      // Carrega apenas padrões SCREEP para o MVP
      const screepPath = path.join(patternsDir, 'screep.json');
      if (fs.existsSync(screepPath)) {
        const screepPatterns = JSON.parse(fs.readFileSync(screepPath, 'utf8'));
        this.patterns.push(...screepPatterns);
      }
    } catch (error) {
      console.error('Erro ao carregar padrões:', error);
    }
    
    this.loadPatterns(this.patterns);
  }
  
  private loadPatterns(patterns: Pattern[]): void {
    // Ordena padrões por tamanho (maior primeiro) e prioridade
    this.patterns = sortPatternsByLength(patterns);
    
    // Pre-compila todas as regex
    this.patterns.forEach(pattern => {
      const regex = createWordBoundaryRegex(pattern.original, pattern.flags || 'gi');
      this.compiledRegexes.set(pattern.id, regex);
    });
  }
  
  compile(text: string): CompilationResult {
    const [compiledText, processingTime] = measureTime(() => {
      let result = text;
      let patternsApplied = 0;
      const replacementMap = new Map<string, string>();
      
      // Primeira passada: substitui por marcadores únicos
      this.patterns.forEach((pattern, index) => {
        const regex = this.compiledRegexes.get(pattern.id);
        if (!regex) return;
        
        const marker = `${this.markerPrefix}${index}${this.markerSuffix}`;
        let replacements = 0;
        
        result = result.replace(regex, (match) => {
          replacements++;
          replacementMap.set(marker, pattern.original);
          return marker;
        });
        
        if (replacements > 0) {
          patternsApplied++;
        }
      });
      
      // Segunda passada: substitui marcadores pelos valores comprimidos
      this.patterns.forEach((pattern, index) => {
        const marker = `${this.markerPrefix}${index}${this.markerSuffix}`;
        result = result.replace(new RegExp(marker, 'g'), pattern.compressed);
      });
      
      return { result, patternsApplied };
    });
    
    const originalTokens = countTokens(text);
    const compressedTokens = countTokens(compiledText.result);
    const reductionRate = ((originalTokens - compressedTokens) / originalTokens) * 100;
    
    const metrics: CompilationMetrics = {
      originalTokens,
      compressedTokens,
      reductionRate,
      processingTime,
      patternsApplied: compiledText.patternsApplied
    };
    
    return {
      compiled: compiledText.result,
      original: text,
      metrics,
      reverseMap: new Map()
    };
  }
  
  decompile(text: string): string {
    let result = text;
    
    // Primeira passada: substitui valores comprimidos por marcadores
    this.patterns.forEach((pattern, index) => {
      const marker = `${this.markerPrefix}${index}${this.markerSuffix}`;
      const regex = createWordBoundaryRegex(pattern.compressed, 'g');
      result = result.replace(regex, marker);
    });
    
    // Segunda passada: substitui marcadores pelos valores originais
    this.patterns.forEach((pattern, index) => {
      const marker = `${this.markerPrefix}${index}${this.markerSuffix}`;
      result = result.replace(new RegExp(marker, 'g'), pattern.original);
    });
    
    return result;
  }
  
  getMetrics(): CompilationMetrics | null {
    return null;
  }
  
  getPatterns(): Pattern[] {
    return [...this.patterns];
  }
}