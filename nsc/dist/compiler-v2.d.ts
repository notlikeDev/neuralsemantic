import { Pattern, CompilationResult, CompilationMetrics, NSCConfig } from './types';
/**
 * NSCCompiler V2 - Com reversibilidade garantida
 *
 * Usa marcadores únicos para cada substituição, garantindo que não haja
 * conflitos durante a descompilação.
 */
export declare class NSCCompilerV2 {
    private patterns;
    private compiledRegexes;
    private markerPrefix;
    private markerSuffix;
    constructor(config?: NSCConfig);
    private loadDefaultPatterns;
    private loadPatterns;
    compile(text: string): CompilationResult;
    decompile(text: string): string;
    getMetrics(): CompilationMetrics | null;
    getPatterns(): Pattern[];
}
//# sourceMappingURL=compiler-v2.d.ts.map