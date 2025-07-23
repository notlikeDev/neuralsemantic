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
exports.NSCCompilerV2 = void 0;
const utils_1 = require("./utils");
const fs = __importStar(require("fs"));
const path = __importStar(require("path"));
/**
 * NSCCompiler V2 - Com reversibilidade garantida
 *
 * Usa marcadores únicos para cada substituição, garantindo que não haja
 * conflitos durante a descompilação.
 */
class NSCCompilerV2 {
    constructor(config) {
        this.patterns = [];
        this.compiledRegexes = new Map();
        this.markerPrefix = '§NSC_';
        this.markerSuffix = '§';
        if (config) {
            this.loadPatterns(config.patterns);
        }
        else {
            this.loadDefaultPatterns();
        }
    }
    loadDefaultPatterns() {
        const patternsDir = path.join(__dirname, '../patterns');
        try {
            // Carrega apenas padrões SCREEP para o MVP
            const screepPath = path.join(patternsDir, 'screep.json');
            if (fs.existsSync(screepPath)) {
                const screepPatterns = JSON.parse(fs.readFileSync(screepPath, 'utf8'));
                this.patterns.push(...screepPatterns);
            }
        }
        catch (error) {
            console.error('Erro ao carregar padrões:', error);
        }
        this.loadPatterns(this.patterns);
    }
    loadPatterns(patterns) {
        // Ordena padrões por tamanho (maior primeiro) e prioridade
        this.patterns = (0, utils_1.sortPatternsByLength)(patterns);
        // Pre-compila todas as regex
        this.patterns.forEach(pattern => {
            const regex = (0, utils_1.createWordBoundaryRegex)(pattern.original, pattern.flags || 'gi');
            this.compiledRegexes.set(pattern.id, regex);
        });
    }
    compile(text) {
        const [compiledText, processingTime] = (0, utils_1.measureTime)(() => {
            let result = text;
            let patternsApplied = 0;
            const replacementMap = new Map();
            // Primeira passada: substitui por marcadores únicos
            this.patterns.forEach((pattern, index) => {
                const regex = this.compiledRegexes.get(pattern.id);
                if (!regex)
                    return;
                const marker = `${this.markerPrefix}${index}${this.markerSuffix}`;
                let replacements = 0;
                result = result.replace(regex, (match) => {
                    replacements++;
                    replacementMap.set(marker, pattern.original);
                    return marker;
                });
                if (replacements > 0) {
                    patternsApplied++;
                }
            });
            // Segunda passada: substitui marcadores pelos valores comprimidos
            this.patterns.forEach((pattern, index) => {
                const marker = `${this.markerPrefix}${index}${this.markerSuffix}`;
                result = result.replace(new RegExp(marker, 'g'), pattern.compressed);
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
            reverseMap: new Map()
        };
    }
    decompile(text) {
        let result = text;
        // Primeira passada: substitui valores comprimidos por marcadores
        this.patterns.forEach((pattern, index) => {
            const marker = `${this.markerPrefix}${index}${this.markerSuffix}`;
            const regex = (0, utils_1.createWordBoundaryRegex)(pattern.compressed, 'g');
            result = result.replace(regex, marker);
        });
        // Segunda passada: substitui marcadores pelos valores originais
        this.patterns.forEach((pattern, index) => {
            const marker = `${this.markerPrefix}${index}${this.markerSuffix}`;
            result = result.replace(new RegExp(marker, 'g'), pattern.original);
        });
        return result;
    }
    getMetrics() {
        return null;
    }
    getPatterns() {
        return [...this.patterns];
    }
}
exports.NSCCompilerV2 = NSCCompilerV2;
//# sourceMappingURL=compiler-v2.js.map