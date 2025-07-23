/**
 * Context Parser - Identifica o tipo de conteúdo para aplicar compressão apropriada
 */
export declare enum ContentType {
    HEADER = "header",
    LIST_ITEM = "list_item",
    CODE_BLOCK = "code_block",
    INLINE_CODE = "inline_code",
    PARAGRAPH = "paragraph",
    COMMENT = "comment"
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
export declare class ContextParser {
    analyzeText(text: string): Map<number, Context>;
    private analyzeLine;
    shouldCompress(text: string, position: number, contextMap: Map<number, Context>): boolean;
    getCompressionLevel(position: number, contextMap: Map<number, Context>): string;
}
//# sourceMappingURL=context-parser.d.ts.map