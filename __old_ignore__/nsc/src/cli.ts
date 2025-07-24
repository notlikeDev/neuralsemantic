#!/usr/bin/env node

import { Command } from 'commander';
import { NSCCompiler } from './compiler';
import * as fs from 'fs';
import * as path from 'path';

const program = new Command();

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
    const compiler = new NSCCompiler();
    
    let inputText = text || '';
    
    // Lê do arquivo se especificado
    if (options.input) {
      inputText = fs.readFileSync(options.input, 'utf8');
    } else if (!text) {
      // Lê do stdin se não houver texto nem arquivo
      inputText = fs.readFileSync(0, 'utf8');
    }
    
    const result = compiler.compile(inputText);
    
    // Salva no arquivo se especificado
    if (options.output) {
      fs.writeFileSync(options.output, result.compiled);
    } else {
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
    const compiler = new NSCCompiler();
    
    let inputText = text || '';
    
    // Lê do arquivo se especificado
    if (options.input) {
      inputText = fs.readFileSync(options.input, 'utf8');
    } else if (!text) {
      // Lê do stdin se não houver texto nem arquivo
      inputText = fs.readFileSync(0, 'utf8');
    }
    
    const result = compiler.decompile(inputText);
    
    // Salva no arquivo se especificado
    if (options.output) {
      fs.writeFileSync(options.output, result);
    } else {
      console.log(result);
    }
  });

program
  .command('stats')
  .description('Show statistics for a text without compiling')
  .option('-i, --input <file>', 'input file path')
  .argument('[text]', 'text to analyze (if no input file)')
  .action((text, options) => {
    const compiler = new NSCCompiler();
    
    let inputText = text || '';
    
    if (options.input) {
      inputText = fs.readFileSync(options.input, 'utf8');
    } else if (!text) {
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