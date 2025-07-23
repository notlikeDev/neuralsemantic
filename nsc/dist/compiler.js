"use strict";
var __createBinding = (this && this.__createBinding) || (Object.create ? (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    var desc = Object.getOwnPropertyDescriptor(m, k);
    if (!desc || ("get" in desc ? !m.__esModule : desc.writable || desc.configurable)) {
      desc = { enumerable: true, get: function() { return m[k]; } };
    }
    Object.defineProperty(o, k2, desc);
}) : (function(o, m, k, k2) {
    if (k2 === undefined) k2 = k;
    o[k2] = m[k];
}));
var __setModuleDefault = (this && this.__setModuleDefault) || (Object.create ? (function(o, v) {
    Object.defineProperty(o, "default", { enumerable: true, value: v });
}) : function(o, v) {
    o["default"] = v;
});
var __importStar = (this && this.__importStar) || (function () {
    var ownKeys = function(o) {
        ownKeys = Object.getOwnPropertyNames || function (o) {
            var ar = [];
            for (var k in o) if (Object.prototype.hasOwnProperty.call(o, k)) ar[ar.length] = k;
            return ar;
        };
        return ownKeys(o);
    };
    return function (mod) {
        if (mod && mod.__esModule) return mod;
        var result = {};
        if (mod != null) for (var k = ownKeys(mod), i = 0; i < k.length; i++) if (k[i] !== "default") __createBinding(result, mod, k[i]);
        __setModuleDefault(result, mod);
        return result;
    };
})();
Object.defineProperty(exports, "__esModule", { value: true });
exports.NSCCompiler = void 0;
const utils_1 = require("./utils");
const fs = __importStar(require("fs"));
const path = __importStar(require("path"));
class NSCCompiler {
    constructor(config) {
        this.patterns = [];
        this.compiledRegexes = new Map();
        this.reverseMap = new Map();
        if (config) {
            this.loadPatterns(config.patterns);
        }
        else {
            // Carrega padrões padrão
            this.loadDefaultPatterns();
        }
    }
    loadDefaultPatterns() {
        const patternsDir = path.join(__dirname, '../patterns');
        try {
            // Carrega padrões base
            const basePath = path.join(patternsDir, 'base.json');
            if (fs.existsSync(basePath)) {
                const basePatterns = JSON.parse(fs.readFileSync(basePath, 'utf8'));
                this.patterns.push(...basePatterns);
            }
            // Carrega padrões técnicos
            const techPath = path.join(patternsDir, 'tech.json');
            if (fs.existsSync(techPath)) {
                const techPatterns = JSON.parse(fs.readFileSync(techPath, 'utf8'));
                this.patterns.push(...techPatterns);
            }
            // Carrega padrões SCREEP seguros (sem conflitos)
            const screepSafePath = path.join(patternsDir, 'screep_safe.json');
            if (fs.existsSync(screepSafePath)) {
                const screepPatterns = JSON.parse(fs.readFileSync(screepSafePath, 'utf8'));
                this.patterns.push(...screepPatterns);
            }
            else {
                // Fallback para padrões originais se não houver versão segura
                const screepPath = path.join(patternsDir, 'screep.json');
                if (fs.existsSync(screepPath)) {
                    const screepPatterns = JSON.parse(fs.readFileSync(screepPath, 'utf8'));
                    this.patterns.push(...screepPatterns);
                }
            }
        }
        catch (error) {
            console.error('Erro ao carregar padrões:', error);
            // Continua sem padrões se houver erro
        }
        this.loadPatterns(this.patterns);
    }
    loadPatterns(patterns) {
        // Ordena padrões por tamanho (maior primeiro) e prioridade
        this.patterns = (0, utils_1.sortPatternsByLength)(patterns);
        // Pre-compila todas as regex para melhor performance
        this.patterns.forEach(pattern => {
            const regex = (0, utils_1.createWordBoundaryRegex)(pattern.original, pattern.flags || 'gi');
            this.compiledRegexes.set(pattern.id, regex);
        });
    }
    compile(text) {
        const [compiledText, processingTime] = (0, utils_1.measureTime)(() => {
            let result = text;
            let patternsApplied = 0;
            // Limpa mapa reverso
            this.reverseMap.clear();
            // Aplica cada padrão
            this.patterns.forEach(pattern => {
                const regex = this.compiledRegexes.get(pattern.id);
                if (!regex)
                    return;
                // Conta quantas substituições foram feitas
                let replacements = 0;
                result = result.replace(regex, (match) => {
                    replacements++;
                    // Armazena no mapa reverso
                    this.reverseMap.set(pattern.compressed, pattern.original);
                    return pattern.compressed;
                });
                if (replacements > 0) {
                    patternsApplied++;
                }
            });
            return { result, patternsApplied };
        });
        const originalTokens = (0, utils_1.countTokens)(text);
        const compressedTokens = (0, utils_1.countTokens)(compiledText.result);
        const reductionRate = ((originalTokens - compressedTokens) / originalTokens) * 100;
        const metrics = {
            originalTokens,
            compressedTokens,
            reductionRate,
            processingTime,
            patternsApplied: compiledText.patternsApplied
        };
        return {
            compiled: compiledText.result,
            original: text,
            metrics,
            reverseMap: new Map(this.reverseMap)
        };
    }
    decompile(text) {
        let result = text;
        // Aplica padrões na ordem reversa (menor primeiro)
        const reversedPatterns = [...this.patterns].reverse();
        reversedPatterns.forEach(pattern => {
            // Cria regex para o padrão comprimido
            const regex = (0, utils_1.createWordBoundaryRegex)(pattern.compressed, 'gi');
            result = result.replace(regex, pattern.original);
        });
        return result;
    }
    getMetrics() {
        // Retorna métricas da última compilação
        return null; // Implementar cache de métricas se necessário
    }
    addPattern(pattern) {
        this.patterns.push(pattern);
        this.loadPatterns(this.patterns);
    }
    removePattern(id) {
        this.patterns = this.patterns.filter(p => p.id !== id);
        this.compiledRegexes.delete(id);
    }
    getPatterns() {
        return [...this.patterns];
    }
}
exports.NSCCompiler = NSCCompiler;
//# sourceMappingURL=compiler.js.map