/**
 * Test suite for Neural Semantic Compiler TypeScript implementation
 */

import { NeuralSemanticCompiler } from '../compiler';
import { CompressionLevel, PatternType } from '@neurosemantic/types';

describe('NeuralSemanticCompiler', () => {
  let compiler: NeuralSemanticCompiler;

  beforeEach(() => {
    compiler = NeuralSemanticCompiler.createDefault();
  });

  afterEach(async () => {
    await compiler.close();
  });

  describe('Initialization', () => {
    it('should create default compiler', () => {
      expect(compiler).toBeDefined();
      expect(compiler).toBeInstanceOf(NeuralSemanticCompiler);
    });

    it('should create compiler with custom config', () => {
      const customCompiler = NeuralSemanticCompiler.fromConfig({
        compression: {
          defaultLevel: CompressionLevel.AGGRESSIVE
        }
      });

      expect(customCompiler).toBeDefined();
      customCompiler.close();
    });
  });

  describe('Basic Compression', () => {
    it('should compress text successfully', async () => {
      const text = 'Build a production-ready React application with authentication';
      const result = await compiler.compress(text);

      expect(result.originalText).toBe(text);
      expect(result.compressedText).not.toBe(text);
      expect(result.compressionRatio).toBeLessThan(1.0);
      expect(result.qualityScore).toBeGreaterThan(0);
      expect(result.originalTokens).toBeGreaterThan(0);
      expect(result.compressedTokens).toBeGreaterThan(0);
      expect(result.engineUsed).toBeDefined();
    });

    it('should handle empty text', async () => {
      await expect(compiler.compress('')).rejects.toThrow();
      await expect(compiler.compress(null as any)).rejects.toThrow();
    });

    it('should preserve meaning in compressed text', async () => {
      const text = 'Implement user authentication system';
      const result = await compiler.compress(text);

      // Should contain key concepts
      const compressed = result.compressedText.toLowerCase();
      expect(compressed).toMatch(/auth|user|implement/);
    });
  });

  describe('Compression Levels', () => {
    const testText = 'Implement authentication and authorization mechanisms';

    it('should respect light compression level', async () => {
      const result = await compiler.compress(testText, {
        level: CompressionLevel.LIGHT
      });

      expect(result.compressionRatio).toBeGreaterThan(0.7);
      expect(result.qualityScore).toBeGreaterThan(8.0);
    });

    it('should respect balanced compression level', async () => {
      const result = await compiler.compress(testText, {
        level: CompressionLevel.BALANCED
      });

      expect(result.compressionRatio).toBeLessThan(0.8);
      expect(result.qualityScore).toBeGreaterThan(7.0);
    });

    it('should respect aggressive compression level', async () => {
      const result = await compiler.compress(testText, {
        level: CompressionLevel.AGGRESSIVE
      });

      expect(result.compressionRatio).toBeLessThan(0.7);
      expect(result.qualityScore).toBeGreaterThan(5.0);
    });

    it('should show progression in compression ratios', async () => {
      const light = await compiler.compress(testText, { level: CompressionLevel.LIGHT });
      const balanced = await compiler.compress(testText, { level: CompressionLevel.BALANCED });
      const aggressive = await compiler.compress(testText, { level: CompressionLevel.AGGRESSIVE });

      expect(aggressive.compressionRatio).toBeLessThanOrEqual(balanced.compressionRatio);
      expect(balanced.compressionRatio).toBeLessThanOrEqual(light.compressionRatio);
    });
  });

  describe('Domain-Specific Compression', () => {
    it('should apply web development patterns', async () => {
      const text = 'Create React components with TypeScript interfaces';
      const result = await compiler.compress(text, {
        domain: 'web-development'
      });

      expect(result.compressedText).not.toBe(text);
      expect(result.patternMatches.length).toBeGreaterThan(0);
    });

    it('should apply agile patterns', async () => {
      const text = 'Sprint planning meeting with product owner';
      const result = await compiler.compress(text, {
        domain: 'agile'
      });

      expect(result.compressedText).not.toBe(text);
      // Should compress agile terminology
      expect(result.compressedText.toLowerCase()).toMatch(/spr|plan|po|owner/);
    });
  });

  describe('Pattern Management', () => {
    it('should add custom patterns', async () => {
      const success = await compiler.addPattern(
        'machine learning',
        'ML',
        {
          patternType: PatternType.COMPOUND,
          domain: 'ai',
          priority: 800
        }
      );

      expect(success).toBe(true);
    });

    it('should use added patterns in compression', async () => {
      await compiler.addPattern('neural network', 'NN', {
        patternType: PatternType.COMPOUND,
        domain: 'ai'
      });

      const text = 'Train a neural network model';
      const result = await compiler.compress(text, { domain: 'ai' });

      expect(result.compressedText).toContain('NN');
    });

    it('should get patterns list', async () => {
      const patterns = await compiler.getPatterns();
      expect(Array.isArray(patterns)).toBe(true);
    });

    it('should search patterns', async () => {
      const results = await compiler.searchPatterns('application');
      expect(Array.isArray(results)).toBe(true);
    });
  });

  describe('Batch Processing', () => {
    it('should process multiple texts', async () => {
      const texts = [
        'Build React application',
        'Implement user authentication',
        'Create database schema',
        'Setup CI/CD pipeline'
      ];

      const results = await compiler.compressBatch(texts);

      expect(results).toHaveLength(texts.length);
      results.forEach((result, index) => {
        expect(result.originalText).toBe(texts[index]);
        expect(result.compressedText).not.toBe(texts[index]);
      });
    });
  });

  describe('Engine Comparison', () => {
    it('should compare different engines', async () => {
      const text = 'Implement microservices architecture with Docker';
      const comparison = await compiler.compareEngines(text);

      expect(typeof comparison).toBe('object');
      expect(Object.keys(comparison).length).toBeGreaterThan(0);

      Object.values(comparison).forEach(result => {
        if (!result.error) {
          expect(result.compressionRatio).toBeDefined();
          expect(result.qualityScore).toBeDefined();
        }
      });
    });

    it('should get engine recommendations', async () => {
      const text = 'Build production-ready application';
      const recommendations = await compiler.getEngineRecommendations(text);

      expect(recommendations.optimalEngine).toBeDefined();
      expect(recommendations.recommendedEngine).toBeDefined();
      expect(recommendations.reasoning).toBeDefined();
      expect(Array.isArray(recommendations.alternativeEngines)).toBe(true);
    });
  });

  describe('Analytics and Reporting', () => {
    it('should collect statistics', async () => {
      // Perform some compressions
      await compiler.compress('Build React app');
      await compiler.compress('Implement auth');

      const stats = await compiler.getStatistics();

      expect(stats.session.compressions).toBe(2);
      expect(stats.session.totalInputTokens).toBeGreaterThan(0);
      expect(stats.session.totalOutputTokens).toBeGreaterThan(0);
      expect(stats.patterns).toBeDefined();
      expect(stats.engines).toBeDefined();
    });

    it('should generate session report', async () => {
      await compiler.compress('Test compression for reporting');

      const report = compiler.getSessionReport();

      expect(typeof report).toBe('string');
      expect(report).toContain('Neural Semantic Compiler');
      expect(report).toContain('Session Report');
      expect(report).toContain('compressions: 1');
    });

    it('should provide compression explanation', async () => {
      const text = 'Build production React application';
      const explanation = await compiler.explainCompression(text);

      expect(explanation.input.text).toBe(text);
      expect(explanation.output.text).not.toBe(text);
      expect(explanation.compression).toBeDefined();
      expect(explanation.engine).toBeDefined();
      expect(Array.isArray(explanation.patternsApplied)).toBe(true);
    });
  });

  describe('System Health', () => {
    it('should validate system health', async () => {
      const health = await compiler.validateSystemHealth();

      expect(health.overallStatus).toMatch(/healthy|warning|error/);
      expect(health.components).toBeDefined();
      expect(health.components.patternManager).toBeDefined();
      expect(health.components.engines).toBeDefined();
      expect(Array.isArray(health.issues)).toBe(true);
    });
  });

  describe('Configuration Options', () => {
    it('should respect preserve code option', async () => {
      const codeText = `
        function authenticate(user) {
          return user.password === 'secret';
        }
      `;

      const result = await compiler.compress(codeText, {
        preserveCode: true
      });

      expect(result.compressedText).toContain('function');
      expect(result.compressedText).toContain('authenticate');
    });

    it('should respect target compression option', async () => {
      const text = 'Build comprehensive application architecture';

      const result = await compiler.compress(text, {
        targetCompression: 0.5 // 50% compression target
      });

      expect(result.compressionRatio).toBeLessThanOrEqual(0.8);
    });

    it('should respect quality requirements', async () => {
      const text = 'Important business logic implementation';

      const result = await compiler.compress(text, {
        requiresHighQuality: true
      });

      expect(result.qualityScore).toBeGreaterThan(7.0);
    });
  });

  describe('Error Handling', () => {
    it('should handle compression errors gracefully', async () => {
      // This should not crash the entire system
      try {
        await compiler.compress('');
      } catch (error) {
        expect(error.message).toContain('Invalid input');
      }
    });

    it('should provide meaningful error messages', async () => {
      try {
        await compiler.compress(null as any);
      } catch (error) {
        expect(error.message).toBeDefined();
        expect(typeof error.message).toBe('string');
      }
    });
  });

  describe('Performance', () => {
    it('should compress text in reasonable time', async () => {
      const text = 'Build a comprehensive production-ready application with authentication and authorization';

      const startTime = Date.now();
      const result = await compiler.compress(text);
      const endTime = Date.now();

      const processingTime = endTime - startTime;

      expect(processingTime).toBeLessThan(1000); // Should complete within 1 second
      expect(result.processingTimeMs).toBeLessThan(500); // Internal timing
    });

    it('should handle long text efficiently', async () => {
      const longText = 'Build application '.repeat(100);

      const result = await compiler.compress(longText);

      expect(result.compressionRatio).toBeLessThan(1.0);
      expect(result.processingTimeMs).toBeLessThan(2000);
    });
  });

  describe('Memory Management', () => {
    it('should clean up resources properly', async () => {
      const initialMemory = process.memoryUsage().heapUsed;

      // Perform many compressions
      for (let i = 0; i < 50; i++) {
        await compiler.compress(`Test compression ${i}`);
      }

      await compiler.close();

      const finalMemory = process.memoryUsage().heapUsed;
      const memoryIncrease = finalMemory - initialMemory;

      // Memory increase should be reasonable (less than 50MB)
      expect(memoryIncrease).toBeLessThan(50 * 1024 * 1024);
    });
  });
});