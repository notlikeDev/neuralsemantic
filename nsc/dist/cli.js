#!/usr/bin/env node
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
const commander_1 = require("commander");
const compiler_1 = require("./compiler");
const fs = __importStar(require("fs"));
const program = new commander_1.Command();
program
    .name('nsc')
    .description('NeuroSemantic Compiler - Natural language compression for AI contexts')
    .version('0.1.0');
program
    .command('compile')
    .description('Compile text to reduce tokens')
    .option('-i, --input <file>', 'input file path')
    .option('-o, --output <file>', 'output file path')
    .option('-s, --stats', 'show compression statistics')
    .argument('[text]', 'text to compile (if no input file)')
    .action((text, options) => {
    const compiler = new compiler_1.NSCCompiler();
    let inputText = text || '';
    // Lê do arquivo se especificado
    if (options.input) {
        inputText = fs.readFileSync(options.input, 'utf8');
    }
    else if (!text) {
        // Lê do stdin se não houver texto nem arquivo
        inputText = fs.readFileSync(0, 'utf8');
    }
    const result = compiler.compile(inputText);
    // Salva no arquivo se especificado
    if (options.output) {
        fs.writeFileSync(options.output, result.compiled);
    }
    else {
        console.log(result.compiled);
    }
    // Mostra estatísticas se solicitado
    if (options.stats) {
        console.error('\n--- Compression Stats ---');
        console.error(`Original tokens: ${result.metrics.originalTokens}`);
        console.error(`Compressed tokens: ${result.metrics.compressedTokens}`);
        console.error(`Reduction: ${result.metrics.reductionRate.toFixed(1)}%`);
        console.error(`Processing time: ${result.metrics.processingTime.toFixed(2)}ms`);
        console.error(`Patterns applied: ${result.metrics.patternsApplied}`);
    }
});
program
    .command('decompile')
    .description('Decompile text back to original form')
    .option('-i, --input <file>', 'input file path')
    .option('-o, --output <file>', 'output file path')
    .argument('[text]', 'text to decompile (if no input file)')
    .action((text, options) => {
    const compiler = new compiler_1.NSCCompiler();
    let inputText = text || '';
    // Lê do arquivo se especificado
    if (options.input) {
        inputText = fs.readFileSync(options.input, 'utf8');
    }
    else if (!text) {
        // Lê do stdin se não houver texto nem arquivo
        inputText = fs.readFileSync(0, 'utf8');
    }
    const result = compiler.decompile(inputText);
    // Salva no arquivo se especificado
    if (options.output) {
        fs.writeFileSync(options.output, result);
    }
    else {
        console.log(result);
    }
});
program
    .command('stats')
    .description('Show statistics for a text without compiling')
    .option('-i, --input <file>', 'input file path')
    .argument('[text]', 'text to analyze (if no input file)')
    .action((text, options) => {
    const compiler = new compiler_1.NSCCompiler();
    let inputText = text || '';
    if (options.input) {
        inputText = fs.readFileSync(options.input, 'utf8');
    }
    else if (!text) {
        inputText = fs.readFileSync(0, 'utf8');
    }
    const result = compiler.compile(inputText);
    console.log('--- Text Analysis ---');
    console.log(`Original length: ${inputText.length} chars`);
    console.log(`Compressed length: ${result.compiled.length} chars`);
    console.log(`Original tokens: ${result.metrics.originalTokens}`);
    console.log(`Compressed tokens: ${result.metrics.compressedTokens}`);
    console.log(`Reduction: ${result.metrics.reductionRate.toFixed(1)}%`);
    console.log(`Patterns applied: ${result.metrics.patternsApplied}`);
});
program.parse();
//# sourceMappingURL=cli.js.map