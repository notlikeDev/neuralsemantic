import { NSCCompiler } from '../src/compiler';
import { Pattern } from '../src/types';

describe('NSCCompiler', () => {
  let compiler: NSCCompiler;
  
  beforeEach(() => {
    // Cria compilador com padrões de teste
    const testPatterns: Pattern[] = [
      {
        id: 'test1',
        original: 'implementation',
        compressed: 'impl',
        priority: 100
      },
      {
        id: 'test2',
        original: 'configuration',
        compressed: 'cfg',
        priority: 90
      },
      {
        id: 'test3',
        original: 'database',
        compressed: 'db',
        priority: 80
      }
    ];
    
    compiler = new NSCCompiler({ patterns: testPatterns });
  });
  
  describe('compile', () => {
    it('should compress simple text', () => {
      const text = 'The implementation of the database configuration';
      const result = compiler.compile(text);
      
      expect(result.compiled).toBe('The impl of the db cfg');
      expect(result.metrics.patternsApplied).toBe(3);
    });
    
    it('should preserve case sensitivity', () => {
      const text = 'Implementation and implementation';
      const result = compiler.compile(text);
      
      expect(result.compiled).toBe('impl and impl');
    });
    
    it('should respect word boundaries', () => {
      const text = 'implementations and implementation';
      const result = compiler.compile(text);
      
      expect(result.compiled).toBe('implementations and impl');
    });
    
    it('should calculate metrics correctly', () => {
      const text = 'database configuration implementation';
      const result = compiler.compile(text);
      
      expect(result.metrics.originalTokens).toBeGreaterThan(0);
      expect(result.metrics.compressedTokens).toBeLessThan(result.metrics.originalTokens);
      expect(result.metrics.reductionRate).toBeGreaterThan(0);
      expect(result.metrics.processingTime).toBeGreaterThanOrEqual(0);
    });
  });
  
  describe('decompile', () => {
    it('should restore original text', () => {
      const original = 'The implementation of the database configuration';
      const compiled = compiler.compile(original);
      const decompiled = compiler.decompile(compiled.compiled);
      
      expect(decompiled).toBe(original);
    });
    
    it('should handle multiple occurrences', () => {
      const original = 'database and database configuration';
      const compiled = compiler.compile(original);
      const decompiled = compiler.decompile(compiled.compiled);
      
      expect(decompiled).toBe(original);
    });
  });
  
  describe('pattern management', () => {
    it('should add new patterns', () => {
      const newPattern: Pattern = {
        id: 'test4',
        original: 'function',
        compressed: 'fn',
        priority: 70
      };
      
      compiler.addPattern(newPattern);
      const result = compiler.compile('function implementation');
      
      expect(result.compiled).toBe('fn impl');
    });
    
    it('should remove patterns', () => {
      compiler.removePattern('test1');
      const result = compiler.compile('implementation');
      
      expect(result.compiled).toBe('implementation');
    });
  });
  
  describe('performance', () => {
    it('should process 10k tokens in less than 50ms', () => {
      // Gera texto grande
      const largeText = Array(1000).fill('The implementation of database configuration systems').join(' ');
      
      const start = performance.now();
      const result = compiler.compile(largeText);
      const end = performance.now();
      
      expect(end - start).toBeLessThan(50);
      expect(result.metrics.processingTime).toBeLessThan(50);
    });
  });
});