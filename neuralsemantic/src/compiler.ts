import { Pattern, CompilationResult, CompilationMetrics, NSCConfig } from './types';
import { countTokens, sortPatternsByLength, measureTime, createWordBoundaryRegex } from './utils';
import * as fs from 'fs';
import * as path from 'path';

export class NSCCompiler {
  private patterns: Pattern[] = [];
  private compiledRegexes: Map<string, RegExp> = new Map();
  private reverseMap: Map<string, string> = new Map();
  
  constructor(config?: NSCConfig) {
    if (config) {
      this.loadPatterns(config.patterns);
    } else {
      // Carrega padrões padrão
      this.loadDefaultPatterns();
    }
  }
  
  private loadDefaultPatterns(): void {
    const patternsDir = path.join(__dirname, '../patterns');
    
    try {
      // Carrega padrões base
      const basePath = path.join(patternsDir, 'base.json');
      if (fs.existsSync(basePath)) {
        const basePatterns = JSON.parse(fs.readFileSync(basePath, 'utf8'));
        this.patterns.push(...basePatterns);
      }
      
      // Carrega padrões técnicos
      const techPath = path.join(patternsDir, 'tech.json');
      if (fs.existsSync(techPath)) {
        const techPatterns = JSON.parse(fs.readFileSync(techPath, 'utf8'));
        this.patterns.push(...techPatterns);
      }
      
      // Carrega padrões SCREEP seguros (sem conflitos)
      const screepSafePath = path.join(patternsDir, 'screep_safe.json');
      if (fs.existsSync(screepSafePath)) {
        const screepPatterns = JSON.parse(fs.readFileSync(screepSafePath, 'utf8'));
        this.patterns.push(...screepPatterns);
      } else {
        // Fallback para padrões originais se não houver versão segura
        const screepPath = path.join(patternsDir, 'screep.json');
        if (fs.existsSync(screepPath)) {
          const screepPatterns = JSON.parse(fs.readFileSync(screepPath, 'utf8'));
          this.patterns.push(...screepPatterns);
        }
      }
    } catch (error) {
      console.error('Erro ao carregar padrões:', error);
      // Continua sem padrões se houver erro
    }
    
    this.loadPatterns(this.patterns);
  }
  
  private loadPatterns(patterns: Pattern[]): void {
    // Ordena padrões por tamanho (maior primeiro) e prioridade
    this.patterns = sortPatternsByLength(patterns);
    
    // Pre-compila todas as regex para melhor performance
    this.patterns.forEach(pattern => {
      const regex = createWordBoundaryRegex(pattern.original, pattern.flags || 'gi');
      this.compiledRegexes.set(pattern.id, regex);
    });
  }
  
  compile(text: string): CompilationResult {
    const [compiledText, processingTime] = measureTime(() => {
      let result = text;
      let patternsApplied = 0;
      
      // Limpa mapa reverso
      this.reverseMap.clear();
      
      // Aplica cada padrão
      this.patterns.forEach(pattern => {
        const regex = this.compiledRegexes.get(pattern.id);
        if (!regex) return;
        
        // Conta quantas substituições foram feitas
        let replacements = 0;
        result = result.replace(regex, (match) => {
          replacements++;
          // Armazena no mapa reverso
          this.reverseMap.set(pattern.compressed, pattern.original);
          return pattern.compressed;
        });
        
        if (replacements > 0) {
          patternsApplied++;
        }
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
      reverseMap: new Map(this.reverseMap)
    };
  }
  
  decompile(text: string): string {
    let result = text;
    
    // Aplica padrões na ordem reversa (menor primeiro)
    const reversedPatterns = [...this.patterns].reverse();
    
    reversedPatterns.forEach(pattern => {
      // Cria regex para o padrão comprimido
      const regex = createWordBoundaryRegex(pattern.compressed, 'gi');
      result = result.replace(regex, pattern.original);
    });
    
    return result;
  }
  
  getMetrics(): CompilationMetrics | null {
    // Retorna métricas da última compilação
    return null; // Implementar cache de métricas se necessário
  }
  
  addPattern(pattern: Pattern): void {
    this.patterns.push(pattern);
    this.loadPatterns(this.patterns);
  }
  
  removePattern(id: string): void {
    this.patterns = this.patterns.filter(p => p.id !== id);
    this.compiledRegexes.delete(id);
  }
  
  getPatterns(): Pattern[] {
    return [...this.patterns];
  }
}