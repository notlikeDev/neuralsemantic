/**
 * NSC 2.0 - Neural Semantic Compiler
 * Compressão semântica inteligente com zero conflitos
 */
interface Pattern {
    id: string;
    original: string;
    compressed: string;
    priority: number;
    type: 'phrase' | 'compound' | 'word' | 'abbrev';
    regex?: RegExp;
}
interface CompressionResult {
    original: string;
    compressed: string;
    tokens: {
        before: number;
        after: number;
        reduction: number;
    };
    replacements: number;
    processingTime: number;
}
declare class NSCv2 {
    private trie;
    private resolver;
    private markerPrefix;
    private markerSuffix;
    private replacementMap;
    constructor(patterns: Pattern[]);
    private loadPatterns;
    compress(text: string): CompressionResult;
    private estimateTokens;
}
export { NSCv2, Pattern, CompressionResult };
//# sourceMappingURL=nsc-v2.d.ts.map