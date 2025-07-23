/**
 * NSC Engine - Motor principal do Neural Semantic Compiler
 * Sistema completo com todas as features
 */
import { SmartPattern } from './pattern-generator';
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
declare class NSCEngine {
    private contextParser;
    private patternGenerator;
    private patterns;
    private patternMap;
    private cache;
    constructor();
    private initialize;
    compress(text: string, options?: CompressOptions): CompressResult;
    decompile(compressed: string): string;
    private createSmartRegex;
    private shouldApplyPattern;
    private assessQuality;
    private estimateTokens;
    getPatternStats(): {
        total: number;
        byType: Record<string, number>;
        topPatterns: SmartPattern[];
    };
    suggestNewPatterns(text: string): SmartPattern[];
    clearCache(): void;
}
export { NSCEngine, CompressOptions, CompressResult, CompressMetrics };
//# sourceMappingURL=nsc-engine.d.ts.map