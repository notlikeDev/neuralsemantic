export function countTokens(text: string): number {
  // Aproximação simples: 1 token ≈ 4 caracteres
  // Na prática, usaríamos tiktoken ou similar
  return Math.ceil(text.length / 4);
}

export function escapeRegex(str: string): string {
  return str.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
}

export function sortPatternsByLength(patterns: any[]): any[] {
  return patterns.sort((a, b) => {
    // Primeiro por prioridade (maior primeiro)
    if (a.priority !== b.priority) {
      return (b.priority || 0) - (a.priority || 0);
    }
    // Depois por tamanho do original (maior primeiro)
    return b.original.length - a.original.length;
  });
}

export function measureTime<T>(fn: () => T): [T, number] {
  const start = performance.now();
  const result = fn();
  const end = performance.now();
  return [result, end - start];
}

export function createWordBoundaryRegex(pattern: string, flags: string = 'gi'): RegExp {
  // Adiciona word boundaries apenas se o padrão começar/terminar com caracteres de palavra
  const needsStartBoundary = /^\w/.test(pattern);
  const needsEndBoundary = /\w$/.test(pattern);
  
  let regexPattern = escapeRegex(pattern);
  if (needsStartBoundary) regexPattern = '\\b' + regexPattern;
  if (needsEndBoundary) regexPattern = regexPattern + '\\b';
  
  return new RegExp(regexPattern, flags);
}