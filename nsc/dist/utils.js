"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
exports.countTokens = countTokens;
exports.escapeRegex = escapeRegex;
exports.sortPatternsByLength = sortPatternsByLength;
exports.measureTime = measureTime;
exports.createWordBoundaryRegex = createWordBoundaryRegex;
function countTokens(text) {
    // Aproximação simples: 1 token ≈ 4 caracteres
    // Na prática, usaríamos tiktoken ou similar
    return Math.ceil(text.length / 4);
}
function escapeRegex(str) {
    return str.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}
function sortPatternsByLength(patterns) {
    return patterns.sort((a, b) => {
        // Primeiro por prioridade (maior primeiro)
        if (a.priority !== b.priority) {
            return (b.priority || 0) - (a.priority || 0);
        }
        // Depois por tamanho do original (maior primeiro)
        return b.original.length - a.original.length;
    });
}
function measureTime(fn) {
    const start = performance.now();
    const result = fn();
    const end = performance.now();
    return [result, end - start];
}
function createWordBoundaryRegex(pattern, flags = 'gi') {
    // Adiciona word boundaries apenas se o padrão começar/terminar com caracteres de palavra
    const needsStartBoundary = /^\w/.test(pattern);
    const needsEndBoundary = /\w$/.test(pattern);
    let regexPattern = escapeRegex(pattern);
    if (needsStartBoundary)
        regexPattern = '\\b' + regexPattern;
    if (needsEndBoundary)
        regexPattern = regexPattern + '\\b';
    return new RegExp(regexPattern, flags);
}
//# sourceMappingURL=utils.js.map