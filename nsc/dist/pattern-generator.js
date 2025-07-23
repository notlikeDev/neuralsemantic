"use strict";
/**
 * Pattern Generator - Cria padrões inteligentes baseados no contexto SCREEP
 */
Object.defineProperty(exports, "__esModule", { value: true });
exports.PatternGenerator = void 0;
class PatternGenerator {
    /**
     * Gera padrões otimizados para o projeto SCREEP
     */
    generatePatterns() {
        const patterns = [];
        let idCounter = 0;
        // FASE 1: Frases completas (máxima compressão)
        const phrases = [
            // Frases técnicas completas
            ["Build a production-ready desktop application", "bld-prod-dsktp-app"],
            ["Implement authentication and session management", "impl-auth&sess-mgmt"],
            ["Configure database with schema migrations", "cfg-db-w/schm-migr"],
            ["Create high-quality training datasets", "crt-hq-trn-dsets"],
            ["extracting social media content", "xtrct-sm-cnt"],
            ["with complete offline processing capabilities", "w/cmpl-ofln-proc-caps"],
            // Frases de desenvolvimento
            ["Test-driven development approach", "TDD-approach"],
            ["Continuous integration/deployment", "CI/CD"],
            ["Clear separation of concerns", "clear-SoC"],
            ["Efficient resource utilization", "eff-rsrc-util"],
            // Headers comuns
            ["Phase 1: Foundation", "P1:Found"],
            ["Phase 2: Authentication & Session Management", "P2:Auth&SessMgmt"],
            ["Phase 3: Content Collection Engine", "P3:CntCollectEng"],
            ["Phase 4: Data Management", "P4:DataMgmt"],
            ["Phase 5: Export System", "P5:ExpSys"],
            ["Phase 6: Performance & Optimization", "P6:Perf&Opt"]
        ];
        phrases.forEach(([original, compressed]) => {
            patterns.push({
                id: `phrase_${idCounter++}`,
                original,
                compressed,
                priority: 1000 - idCounter, // Frases têm prioridade máxima
                type: 'phrase',
                category: 'technical_phrases',
                savings: original.length - compressed.length
            });
        });
        // FASE 2: Compostos técnicos
        const compounds = [
            // Termos do projeto
            ["desktop application", "dsktp-app"],
            ["social media content", "sm-cnt"],
            ["training datasets", "trn-dsets"],
            ["authentication flow", "auth-flow"],
            ["session management", "sess-mgmt"],
            ["content deduplication", "cnt-dedup"],
            ["metadata extraction", "meta-xtrct"],
            ["file organization", "file-org"],
            ["database CRUD", "db-CRUD"],
            ["export progress", "exp-prog"],
            ["concurrent downloads", "concur-dl"],
            ["memory usage", "mem-usage"],
            ["error handling", "err-hdl"],
            ["data validation", "data-valid"],
            ["batch export", "batch-exp"],
            // Tecnologias
            ["React frontend", "rct-frntnd"],
            ["Rust backend", "rs-bknd"],
            ["Python virtual environment", "py-venv"],
            ["SQLite database", "sqlite-db"],
            ["TypeScript", "TS"],
            ["Tauri project", "tauri-proj"],
            // Ações compostas
            ["Implement secure", "impl-sec"],
            ["Create basic", "crt-basic"],
            ["Build efficient", "bld-eff"],
            ["Setup automated", "setup-auto"],
            ["Configure React", "cfg-rct"],
            ["Optimize database", "opt-db"]
        ];
        compounds.forEach(([original, compressed]) => {
            patterns.push({
                id: `compound_${idCounter++}`,
                original,
                compressed,
                priority: 800 - (idCounter % 100),
                type: 'compound',
                category: 'technical_compounds',
                savings: original.length - compressed.length
            });
        });
        // FASE 3: Palavras técnicas
        const words = [
            // Verbos
            ["implementation", "impl"],
            ["implement", "impl"],
            ["configuration", "cfg"],
            ["configure", "cfg"],
            ["authentication", "auth"],
            ["management", "mgmt"],
            ["optimization", "opt"],
            ["optimize", "opt"],
            ["create", "crt"],
            ["build", "bld"],
            ["setup", "setup"],
            ["handle", "hdl"],
            ["process", "proc"],
            ["extract", "xtrct"],
            // Substantivos
            ["application", "app"],
            ["database", "db"],
            ["system", "sys"],
            ["function", "func"],
            ["functionality", "func"],
            ["performance", "perf"],
            ["security", "sec"],
            ["privacy", "priv"],
            ["storage", "stor"],
            ["interface", "intf"],
            ["component", "comp"],
            ["development", "dev"],
            ["production", "prod"],
            ["architecture", "arch"],
            ["infrastructure", "infra"],
            ["environment", "env"],
            ["repository", "repo"],
            ["directory", "dir"],
            ["configuration", "cfg"],
            ["documentation", "docs"],
            ["integration", "intg"],
            ["deployment", "depl"],
            ["continuous", "cont"],
            ["automatic", "auto"],
            ["mechanism", "mech"],
            ["capabilities", "caps"],
            ["requirements", "reqs"],
            ["dependencies", "deps"],
            // Adjetivos
            ["comprehensive", "comp"],
            ["efficient", "eff"],
            ["responsive", "resp"],
            ["scalable", "scale"],
            ["reliable", "rel"],
            ["secure", "sec"],
            ["minimal", "min"],
            ["maximum", "max"],
            ["advanced", "adv"],
            ["basic", "basic"],
            ["complete", "cmpl"],
            ["offline", "ofln"],
            ["online", "onln"],
            ["concurrent", "concur"],
            ["asynchronous", "async"],
            ["synchronous", "sync"]
        ];
        words.forEach(([original, compressed]) => {
            patterns.push({
                id: `word_${idCounter++}`,
                original,
                compressed,
                priority: 600 - (idCounter % 100),
                type: 'word',
                category: 'technical_words',
                savings: original.length - compressed.length
            });
        });
        // FASE 4: Abreviações comuns
        const abbrevs = [
            ["with", "w/"],
            ["without", "w/o"],
            ["for", "4"],
            ["to", "2"],
            ["and", "&"],
            ["at", "@"],
            ["number", "#"],
            ["information", "info"],
            ["message", "msg"],
            ["response", "res"],
            ["request", "req"],
            ["parameter", "param"],
            ["argument", "arg"],
            ["variable", "var"],
            ["function", "fn"],
            ["callback", "cb"],
            ["promise", "prom"],
            ["async", "async"],
            ["await", "await"],
            ["return", "ret"],
            ["error", "err"],
            ["warning", "warn"],
            ["success", "succ"],
            ["failure", "fail"]
        ];
        abbrevs.forEach(([original, compressed]) => {
            patterns.push({
                id: `abbrev_${idCounter++}`,
                original,
                compressed,
                priority: 400 - (idCounter % 100),
                type: 'abbrev',
                category: 'common_abbrevs',
                savings: original.length - compressed.length
            });
        });
        // Ordena por savings (maior economia primeiro) e depois por prioridade
        return patterns.sort((a, b) => {
            if (a.savings !== b.savings) {
                return b.savings - a.savings;
            }
            return b.priority - a.priority;
        });
    }
    /**
     * Filtra padrões seguros (sem conflitos)
     */
    filterSafePatterns(patterns) {
        const compressed = new Set();
        const safe = [];
        for (const pattern of patterns) {
            // Evita valores comprimidos duplicados
            if (!compressed.has(pattern.compressed)) {
                compressed.add(pattern.compressed);
                safe.push(pattern);
            }
        }
        return safe;
    }
    /**
     * Analisa texto e sugere novos padrões
     */
    analyzeForNewPatterns(text, existingPatterns) {
        const suggestions = [];
        const words = text.match(/\b\w+\b/g) || [];
        const wordFreq = new Map();
        // Conta frequência de palavras
        words.forEach(word => {
            const lower = word.toLowerCase();
            wordFreq.set(lower, (wordFreq.get(lower) || 0) + 1);
        });
        // Sugere padrões para palavras frequentes e longas
        wordFreq.forEach((freq, word) => {
            if (word.length > 8 && freq > 3) {
                // Verifica se já existe
                const exists = existingPatterns.some(p => p.original.toLowerCase() === word);
                if (!exists) {
                    suggestions.push({
                        id: `suggested_${word}`,
                        original: word,
                        compressed: this.generateAbbreviation(word),
                        priority: freq * 10,
                        type: 'word',
                        category: 'suggested',
                        savings: word.length - this.generateAbbreviation(word).length
                    });
                }
            }
        });
        return suggestions;
    }
    generateAbbreviation(word) {
        // Remove vogais do meio
        const consonants = word.replace(/[aeiou]/gi, '');
        if (consonants.length >= 3) {
            return consonants.slice(0, 4);
        }
        // Fallback: primeiras 3 letras
        return word.slice(0, 3);
    }
}
exports.PatternGenerator = PatternGenerator;
//# sourceMappingURL=pattern-generator.js.map