/**
 * Embedding Manager for Neural Semantic Compiler
 */

import {
  EmbeddingManager as IEmbeddingManager
} from '@neurosemantic/types';

export class EmbeddingManager implements IEmbeddingManager {
  private model: any;
  private cache: Map<string, number[]> = new Map();
  private maxCacheSize = 1000;

  constructor(modelName: string = 'sentence-transformers/all-MiniLM-L6-v2') {
    this.initializeModel(modelName);
  }

  async getEmbedding(text: string): Promise<number[]> {
    const cacheKey = this.hashText(text);
    
    if (this.cache.has(cacheKey)) {
      return this.cache.get(cacheKey)!;
    }

    try {
      let embedding: number[];

      if (this.model) {
        // Use actual embedding model if available
        embedding = await this.model.encode(text);
      } else {
        // Fallback to simple hash-based embedding
        embedding = this.createHashEmbedding(text);
      }

      this.addToCache(cacheKey, embedding);
      return embedding;

    } catch (error) {
      console.error('Failed to get embedding:', error);
      return this.createHashEmbedding(text);
    }
  }

  async similarity(text1: string, text2: string): Promise<number> {
    const [embedding1, embedding2] = await Promise.all([
      this.getEmbedding(text1),
      this.getEmbedding(text2)
    ]);

    return this.cosineSimilarity(embedding1, embedding2);
  }

  async batchEncode(texts: string[]): Promise<number[][]> {
    const embeddings: number[][] = [];

    for (const text of texts) {
      const embedding = await this.getEmbedding(text);
      embeddings.push(embedding);
    }

    return embeddings;
  }

  getCacheStats(): Record<string, any> {
    return {
      cache_size: this.cache.size,
      max_cache_size: this.maxCacheSize,
      cache_hit_rate: 0, // Would need to track hits/misses
      model_loaded: !!this.model
    };
  }

  private async initializeModel(modelName: string): Promise<void> {
    try {
      // Try to load sentence transformers model
      // This would require additional dependencies
      console.log(`Initializing embedding model: ${modelName}`);
      this.model = null; // Placeholder - would load actual model here
    } catch (error) {
      console.warn('Embedding model not available, using fallback:', error);
      this.model = null;
    }
  }

  private createHashEmbedding(text: string, dimensions: number = 384): number[] {
    // Simple hash-based embedding for fallback
    const embedding = new Array(dimensions).fill(0);
    const words = text.toLowerCase().split(/\s+/);

    for (let i = 0; i < words.length; i++) {
      const word = words[i];
      const hash = this.simpleHash(word);
      
      for (let j = 0; j < dimensions; j++) {
        const position = (hash + j) % dimensions;
        embedding[position] += Math.sin(hash + j) * 0.1;
      }
    }

    // Normalize
    const magnitude = Math.sqrt(embedding.reduce((sum, val) => sum + val * val, 0));
    return embedding.map(val => magnitude > 0 ? val / magnitude : 0);
  }

  private cosineSimilarity(embedding1: number[], embedding2: number[]): number {
    if (embedding1.length !== embedding2.length) {
      throw new Error('Embeddings must have the same dimensions');
    }

    let dotProduct = 0;
    let norm1 = 0;
    let norm2 = 0;

    for (let i = 0; i < embedding1.length; i++) {
      dotProduct += embedding1[i] * embedding2[i];
      norm1 += embedding1[i] * embedding1[i];
      norm2 += embedding2[i] * embedding2[i];
    }

    const magnitude = Math.sqrt(norm1) * Math.sqrt(norm2);
    return magnitude > 0 ? dotProduct / magnitude : 0;
  }

  private hashText(text: string): string {
    let hash = 0;
    for (let i = 0; i < text.length; i++) {
      const char = text.charCodeAt(i);
      hash = ((hash << 5) - hash) + char;
      hash = hash & hash;
    }
    return hash.toString();
  }

  private simpleHash(text: string): number {
    let hash = 0;
    for (let i = 0; i < text.length; i++) {
      const char = text.charCodeAt(i);
      hash = ((hash << 5) - hash) + char;
      hash = hash & hash;
    }
    return Math.abs(hash);
  }

  private addToCache(key: string, embedding: number[]): void {
    if (this.cache.size >= this.maxCacheSize) {
      const firstKey = this.cache.keys().next().value;
      this.cache.delete(firstKey);
    }
    
    this.cache.set(key, embedding);
  }
}