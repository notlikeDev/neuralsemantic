/**
 * Pattern Generator - Cria padrões inteligentes baseados no contexto SCREEP
 */
export interface SmartPattern {
    id: string;
    original: string;
    compressed: string;
    priority: number;
    type: 'phrase' | 'compound' | 'word' | 'abbrev';
    category: string;
    savings: number;
}
export declare class PatternGenerator {
    /**
     * Gera padrões otimizados para o projeto SCREEP
     */
    generatePatterns(): SmartPattern[];
    /**
     * Filtra padrões seguros (sem conflitos)
     */
    filterSafePatterns(patterns: SmartPattern[]): SmartPattern[];
    /**
     * Analisa texto e sugere novos padrões
     */
    analyzeForNewPatterns(text: string, existingPatterns: SmartPattern[]): SmartPattern[];
    private generateAbbreviation;
}
//# sourceMappingURL=pattern-generator.d.ts.map