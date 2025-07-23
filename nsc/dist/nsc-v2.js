"use strict";
/**
 * NSC 2.0 - Neural Semantic Compiler
 * Compressão semântica inteligente com zero conflitos
 */
Object.defineProperty(exports, "__esModule", { value: true });
exports.NSCv2 = void 0;
class PatternTrie {
    constructor() {
        this.root = new TrieNode();
    }
    insert(pattern) {
        let current = this.root;
        const chars = pattern.original.toLowerCase().split('');
        for (const char of chars) {
            if (!current.children.has(char)) {
                current.children.set(char, new TrieNode());
            }
            current = current.children.get(char);
        }
        current.isEndOfWord = true;
        current.pattern = pattern;
    }
    findAllMatches(text, startIndex) {
        const matches = [];
        let current = this.root;
        const lowerText = text.toLowerCase();
        for (let i = startIndex; i < text.length; i++) {
            const char = lowerText[i];
            if (!current.children.has(char)) {
                break;
            }
            current = current.children.get(char);
            if (current.isEndOfWord && current.pattern) {
                // Verifica word boundaries
                const endIndex = i + 1;
                const beforeOk = startIndex === 0 || !/\w/.test(text[startIndex - 1]);
                const afterOk = endIndex >= text.length || !/\w/.test(text[endIndex]);
                if (beforeOk && afterOk) {
                    matches.push(current.pattern);
                }
            }
        }
        return matches;
    }
}
class TrieNode {
    constructor() {
        this.children = new Map();
        this.isEndOfWord = false;
    }
}
class ConflictResolver {
    resolve(matches) {
        if (matches.length === 0)
            return null;
        if (matches.length === 1)
            return matches[0];
        // Ordena por: tipo (phrase > compound > word) e priority
        return matches.sort((a, b) => {
            const typeOrder = { phrase: 4, compound: 3, word: 2, abbrev: 1 };
            const typeCompare = typeOrder[b.type] - typeOrder[a.type];
            if (typeCompare !== 0)
                return typeCompare;
            // Maior prioridade primeiro
            const priorityCompare = b.priority - a.priority;
            if (priorityCompare !== 0)
                return priorityCompare;
            // Maior comprimento primeiro
            return b.original.length - a.original.length;
        })[0];
    }
}
class NSCv2 {
    constructor(patterns) {
        this.trie = new PatternTrie();
        this.resolver = new ConflictResolver();
        this.markerPrefix = '§NSC_';
        this.markerSuffix = '§';
        this.replacementMap = new Map();
        this.loadPatterns(patterns);
    }
    loadPatterns(patterns) {
        // Ordena por tipo e tamanho
        const sorted = patterns.sort((a, b) => {
            const typeOrder = { phrase: 1, compound: 2, word: 3, abbrev: 4 };
            const typeCompare = typeOrder[a.type] - typeOrder[b.type];
            if (typeCompare !== 0)
                return typeCompare;
            return b.original.length - a.original.length;
        });
        sorted.forEach(pattern => {
            this.trie.insert(pattern);
        });
    }
    compress(text) {
        const startTime = performance.now();
        let compressed = text;
        let replacements = 0;
        // FASE 1: Identificar todos os matches e criar marcadores
        const markers = [];
        let markerCount = 0;
        for (let i = 0; i < text.length; i++) {
            const matches = this.trie.findAllMatches(text, i);
            const bestMatch = this.resolver.resolve(matches);
            if (bestMatch) {
                const marker = `${this.markerPrefix}${markerCount}${this.markerSuffix}`;
                markers.push({
                    start: i,
                    end: i + bestMatch.original.length,
                    marker,
                    pattern: bestMatch
                });
                this.replacementMap.set(marker, bestMatch.compressed);
                // Pula para o fim do match
                i += bestMatch.original.length - 1;
                markerCount++;
                replacements++;
            }
        }
        // FASE 2: Aplicar marcadores (de trás para frente para não bagunçar índices)
        markers.reverse().forEach(({ start, end, marker }) => {
            compressed = compressed.slice(0, start) + marker + compressed.slice(end);
        });
        // FASE 3: Substituir todos os marcadores pelos valores comprimidos
        this.replacementMap.forEach((compressed, marker) => {
            compressed = compressed.replace(new RegExp(marker, 'g'), compressed);
        });
        // Limpar mapa para próxima compressão
        this.replacementMap.clear();
        const endTime = performance.now();
        return {
            original: text,
            compressed,
            tokens: {
                before: this.estimateTokens(text),
                after: this.estimateTokens(compressed),
                reduction: 0 // será calculado depois
            },
            replacements,
            processingTime: endTime - startTime
        };
    }
    estimateTokens(text) {
        // Estimativa simples: ~4 chars por token
        return Math.ceil(text.length / 4);
    }
}
exports.NSCv2 = NSCv2;
//# sourceMappingURL=nsc-v2.js.map