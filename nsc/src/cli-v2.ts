#!/usr/bin/env node

import { Command } from 'commander';
import { NSCEngine, CompressOptions } from './nsc-engine';
import * as fs from 'fs';
import * as path from 'path';
import chalk from 'chalk';

const program = new Command();
const engine = new NSCEngine();

// Cores para output
const success = chalk.green;
const error = chalk.red;
const info = chalk.blue;
const warning = chalk.yellow;
const dim = chalk.gray;

program
  .name('nsc')
  .description('NSC 2.0 - Neural Semantic Compiler')
  .version('2.0.0');

program
  .command('compress')
  .description('Compress text to reduce tokens')
  .option('-i, --input <file>', 'input file path')
  .option('-o, --output <file>', 'output file path')
  .option('-s, --stats', 'show detailed statistics')
  .option('--preserve-code', 'don\'t compress code blocks')
  .option('--preserve-headers', 'minimal compression on headers')
  .option('--cache', 'enable caching for repeated texts')
  .option('--debug', 'show debug information')
  .argument('[text]', 'text to compress (if no input file)')
  .action((text, options) => {
    let inputText = text || '';
    
    // Read from file if specified
    if (options.input) {
      try {
        inputText = fs.readFileSync(options.input, 'utf8');
      } catch (err) {
        console.error(error(`Error reading file: ${err instanceof Error ? err.message : String(err)}`));
        process.exit(1);
      }
    } else if (!text) {
      // Read from stdin
      inputText = fs.readFileSync(0, 'utf8');
    }
    
    // Compress with options
    const compressOptions: CompressOptions = {
      preserveCodeBlocks: options.preserveCode,
      preserveHeaders: options.preserveHeaders,
      enableCache: options.cache,
      debugMode: options.debug
    };
    
    const result = engine.compress(inputText, compressOptions);
    
    // Output compressed text
    if (options.output) {
      fs.writeFileSync(options.output, result.compressed);
      console.log(success(`✓ Compressed text saved to ${options.output}`));
    } else {
      console.log(result.compressed);
    }
    
    // Show statistics if requested
    if (options.stats || options.debug) {
      console.error('\n' + dim('─'.repeat(60)));
      console.error(info('Compression Statistics:'));
      console.error(dim('─'.repeat(60)));
      
      const m = result.metrics;
      console.error(`Original:    ${m.originalChars} chars, ${m.originalTokens} tokens`);
      console.error(`Compressed:  ${m.compressedChars} chars, ${m.compressedTokens} tokens`);
      console.error(`Reduction:   ${success(m.charReduction.toFixed(1) + '%')} chars, ${success(m.tokenReduction.toFixed(1) + '%')} tokens`);
      console.error(`Quality:     ${getQualityColor(m.compressionQuality)(m.compressionQuality)}`);
      console.error(`Patterns:    ${m.patternsApplied} unique patterns applied`);
      console.error(`Time:        ${m.processingTimeMs.toFixed(2)}ms`);
      
      if (options.debug) {
        console.error('\n' + info('Top Applied Patterns:'));
        result.appliedPatterns.slice(0, 10).forEach(p => {
          console.error(dim(`  "${p.pattern}" × ${p.count} = ${p.savings} chars saved`));
        });
      }
      
      if (result.warnings.length > 0) {
        console.error('\n' + warning('Warnings:'));
        result.warnings.forEach(w => console.error(warning(`  • ${w}`)));
      }
    }
  });

program
  .command('decompile')
  .description('Restore compressed text to original form')
  .option('-i, --input <file>', 'input file path')
  .option('-o, --output <file>', 'output file path')
  .argument('[text]', 'text to decompile (if no input file)')
  .action((text, options) => {
    let inputText = text || '';
    
    if (options.input) {
      inputText = fs.readFileSync(options.input, 'utf8');
    } else if (!text) {
      inputText = fs.readFileSync(0, 'utf8');
    }
    
    const result = engine.decompile(inputText);
    
    if (options.output) {
      fs.writeFileSync(options.output, result);
      console.log(success(`✓ Decompiled text saved to ${options.output}`));
    } else {
      console.log(result);
    }
  });

program
  .command('analyze')
  .description('Analyze text and suggest optimizations')
  .option('-i, --input <file>', 'input file path')
  .argument('[text]', 'text to analyze')
  .action((text, options) => {
    let inputText = text || '';
    
    if (options.input) {
      inputText = fs.readFileSync(options.input, 'utf8');
    } else if (!text) {
      inputText = fs.readFileSync(0, 'utf8');
    }
    
    // Compress to get metrics
    const result = engine.compress(inputText, { debugMode: true });
    
    console.log(info('Text Analysis Report'));
    console.log(dim('─'.repeat(60)));
    
    // Basic stats
    console.log(`Document length: ${inputText.length} characters`);
    console.log(`Estimated tokens: ${result.metrics.originalTokens}`);
    console.log(`Compression potential: ${result.metrics.charReduction.toFixed(1)}%`);
    console.log(`Quality assessment: ${getQualityColor(result.metrics.compressionQuality)(result.metrics.compressionQuality)}`);
    
    // Pattern suggestions
    const suggestions = engine.suggestNewPatterns(inputText);
    if (suggestions.length > 0) {
      console.log('\n' + info('Suggested New Patterns:'));
      suggestions.slice(0, 5).forEach(s => {
        console.log(`  "${s.original}" → "${s.compressed}" (saves ${s.savings} chars)`);
      });
    }
    
    // Pattern stats
    const stats = engine.getPatternStats();
    console.log('\n' + info('Pattern Library:'));
    console.log(`  Total patterns: ${stats.total}`);
    Object.entries(stats.byType).forEach(([type, count]) => {
      console.log(`  ${type}: ${count} patterns`);
    });
  });

program
  .command('test')
  .description('Test compression/decompression cycle')
  .option('-i, --input <file>', 'input file path')
  .action((options) => {
    const testFile = options.input || path.join(__dirname, '../../../docs/goals.md');
    
    console.log(info(`Testing NSC with ${testFile}...`));
    
    try {
      const original = fs.readFileSync(testFile, 'utf8');
      const compressed = engine.compress(original);
      const decompiled = engine.decompile(compressed.compressed);
      
      const isReversible = original === decompiled;
      
      console.log('\n' + info('Test Results:'));
      console.log(dim('─'.repeat(60)));
      console.log(`File: ${testFile}`);
      console.log(`Original size: ${original.length} chars`);
      console.log(`Compressed size: ${compressed.compressed.length} chars`);
      console.log(`Reduction: ${compressed.metrics.charReduction.toFixed(1)}%`);
      console.log(`Reversible: ${isReversible ? success('✓ YES') : error('✗ NO')}`);
      
      if (!isReversible) {
        // Find differences
        const diffs = findDifferences(original, decompiled);
        console.log('\n' + error('Differences found:'));
        diffs.slice(0, 5).forEach(d => {
          console.log(dim(`  Line ${d.line}: "${d.original}" ≠ "${d.decompiled}"`));
        });
      }
      
    } catch (err) {
      console.error(error(`Test failed: ${err instanceof Error ? err.message : String(err)}`));
      process.exit(1);
    }
  });

// Helper functions
function getQualityColor(quality: string) {
  switch (quality) {
    case 'excellent': return chalk.green.bold;
    case 'good': return chalk.green;
    case 'fair': return chalk.yellow;
    case 'poor': return chalk.red;
    default: return chalk.white;
  }
}

function findDifferences(original: string, decompiled: string) {
  const origLines = original.split('\n');
  const decompLines = decompiled.split('\n');
  const diffs = [];
  
  for (let i = 0; i < Math.max(origLines.length, decompLines.length); i++) {
    if (origLines[i] !== decompLines[i]) {
      diffs.push({
        line: i + 1,
        original: origLines[i] || '(empty)',
        decompiled: decompLines[i] || '(empty)'
      });
    }
  }
  
  return diffs;
}

program.parse();