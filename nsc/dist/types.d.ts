export interface Pattern {
    id: string;
    original: string;
    compressed: string;
    regex?: string;
    flags?: string;
    priority?: number;
    category?: string;
}
export interface CompilationResult {
    compiled: string;
    original: string;
    metrics: CompilationMetrics;
    reverseMap: Map<string, string>;
}
export interface CompilationMetrics {
    originalTokens: number;
    compressedTokens: number;
    reductionRate: number;
    processingTime: number;
    patternsApplied: number;
}
export interface NSCConfig {
    patterns: Pattern[];
    options?: {
        caseSensitive?: boolean;
        preserveWhitespace?: boolean;
        useWordBoundaries?: boolean;
    };
}
export interface CLIOptions {
    input?: string;
    output?: string;
    stats?: boolean;
    verbose?: boolean;
}
//# sourceMappingURL=types.d.ts.map