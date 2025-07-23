"use strict";
/**
 * Context Parser - Identifica o tipo de conteúdo para aplicar compressão apropriada
 */
Object.defineProperty(exports, "__esModule", { value: true });
exports.ContextParser = exports.ContentType = void 0;
var ContentType;
(function (ContentType) {
    ContentType["HEADER"] = "header";
    ContentType["LIST_ITEM"] = "list_item";
    ContentType["CODE_BLOCK"] = "code_block";
    ContentType["INLINE_CODE"] = "inline_code";
    ContentType["PARAGRAPH"] = "paragraph";
    ContentType["COMMENT"] = "comment";
})(ContentType || (exports.ContentType = ContentType = {}));
class ContextParser {
    analyzeText(text) {
        const contextMap = new Map();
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
    analyzeLine(line, inCodeBlock) {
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
    shouldCompress(text, position, contextMap) {
        const context = contextMap.get(position);
        if (!context)
            return true;
        return context.compressionLevel !== 'none';
    }
    getCompressionLevel(position, contextMap) {
        const context = contextMap.get(position);
        return context?.compressionLevel || 'normal';
    }
}
exports.ContextParser = ContextParser;
//# sourceMappingURL=context-parser.js.map