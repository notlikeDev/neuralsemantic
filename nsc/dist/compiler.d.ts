import { Pattern, CompilationResult, CompilationMetrics, NSCConfig } from './types';
export declare class NSCCompiler {
    private patterns;
    private compiledRegexes;
    private reverseMap;
    constructor(config?: NSCConfig);
    private loadDefaultPatterns;
    private loadPatterns;
    compile(text: string): CompilationResult;
    decompile(text: string): string;
    getMetrics(): CompilationMetrics | null;
    addPattern(pattern: Pattern): void;
    removePattern(id: string): void;
    getPatterns(): Pattern[];
}
//# sourceMappingURL=compiler.d.ts.map