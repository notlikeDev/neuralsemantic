/**
 * Context Parser - Identifica o tipo de conteúdo para aplicar compressão apropriada
 */

export enum ContentType {
  HEADER = 'header',
  LIST_ITEM = 'list_item',
  CODE_BLOCK = 'code_block',
  INLINE_CODE = 'inline_code',
  PARAGRAPH = 'paragraph',
  COMMENT = 'comment'
}

export interface Context {
  type: ContentType;
  compressionLevel: 'none' | 'light' | 'normal' | 'aggressive';
  preserve: {
    case: boolean;
    punctuation: boolean;
    whitespace: boolean;
  };
}

export class ContextParser {
  
  analyzeText(text: string): Map<number, Context> {
    const contextMap = new Map<number, Context>();
    const lines = text.split('\n');
    let inCodeBlock = false;
    let offset = 0;
    
    lines.forEach((line, index) => {
      const context = this.analyzeLine(line, inCodeBlock);
      
      // Detecta início/fim de code blocks
      if (line.trim().startsWith('```')) {
        inCodeBlock = !inCodeBlock;
      }
      
      // Mapeia cada caractere da linha ao seu contexto
      for (let i = offset; i < offset + line.length; i++) {
        contextMap.set(i, context);
      }
      
      offset += line.length + 1; // +1 para o \n
    });
    
    return contextMap;
  }
  
  private analyzeLine(line: string, inCodeBlock: boolean): Context {
    const trimmed = line.trim();
    
    // Code block
    if (inCodeBlock || trimmed.startsWith('```')) {
      return {
        type: ContentType.CODE_BLOCK,
        compressionLevel: 'none',
        preserve: { case: true, punctuation: true, whitespace: true }
      };
    }
    
    // Headers (# ## ### etc)
    if (/^#{1,6}\s/.test(trimmed)) {
      return {
        type: ContentType.HEADER,
        compressionLevel: 'light',
        preserve: { case: true, punctuation: true, whitespace: false }
      };
    }
    
    // List items
    if (/^[-*+]\s/.test(trimmed) || /^\d+\.\s/.test(trimmed)) {
      return {
        type: ContentType.LIST_ITEM,
        compressionLevel: 'aggressive',
        preserve: { case: false, punctuation: false, whitespace: false }
      };
    }
    
    // Inline code (backticks)
    if (trimmed.includes('`')) {
      return {
        type: ContentType.INLINE_CODE,
        compressionLevel: 'light',
        preserve: { case: true, punctuation: true, whitespace: false }
      };
    }
    
    // Comments (HTML or markdown)
    if (trimmed.startsWith('<!--') || trimmed.startsWith('//')) {
      return {
        type: ContentType.COMMENT,
        compressionLevel: 'normal',
        preserve: { case: false, punctuation: false, whitespace: false }
      };
    }
    
    // Default: paragraph
    return {
      type: ContentType.PARAGRAPH,
      compressionLevel: 'normal',
      preserve: { case: false, punctuation: true, whitespace: false }
    };
  }
  
  shouldCompress(text: string, position: number, contextMap: Map<number, Context>): boolean {
    const context = contextMap.get(position);
    if (!context) return true;
    
    return context.compressionLevel !== 'none';
  }
  
  getCompressionLevel(position: number, contextMap: Map<number, Context>): string {
    const context = contextMap.get(position);
    return context?.compressionLevel || 'normal';
  }
}