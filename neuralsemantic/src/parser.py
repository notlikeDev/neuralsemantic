"""Context-aware parsing for Neural Semantic compression"""
from typing import Dict, List, Tuple, Optional
from enum import Enum
import re


class ContentType(Enum):
    """Types of content in documents"""
    HEADER = "header"
    CODE_BLOCK = "code_block"
    CODE_INLINE = "code_inline"
    LIST_ITEM = "list_item"
    PARAGRAPH = "paragraph"
    QUOTE = "quote"
    TABLE = "table"
    METADATA = "metadata"


class ContextParser:
    """Parse document structure for context-aware compression"""
    
    def __init__(self):
        self.patterns = {
            'header': re.compile(r'^#+\s+'),
            'list_item': re.compile(r'^[\s]*[-*+]\s+|^\d+\.\s+'),
            'code_fence': re.compile(r'^```'),
            'code_inline': re.compile(r'`[^`]+`'),
            'quote': re.compile(r'^>\s+'),
            'table_sep': re.compile(r'^\|[-:\s|]+\|$'),
            'metadata': re.compile(r'^---$')
        }
    
    def parse_document(self, text: str) -> Dict[int, ContentType]:
        """Parse document and return line-to-content-type mapping"""
        lines = text.split('\n')
        context_map = {}
        
        in_code_block = False
        in_metadata = False
        in_table = False
        
        for i, line in enumerate(lines):
            stripped = line.strip()
            
            # Handle multi-line contexts first
            if self.patterns['metadata'].match(stripped):
                in_metadata = not in_metadata
                context_map[i] = ContentType.METADATA
                continue
                
            if in_metadata:
                context_map[i] = ContentType.METADATA
                continue
            
            if self.patterns['code_fence'].match(stripped):
                in_code_block = not in_code_block
                context_map[i] = ContentType.CODE_BLOCK
                continue
                
            if in_code_block:
                context_map[i] = ContentType.CODE_BLOCK
                continue
            
            # Check for table
            if self.patterns['table_sep'].match(stripped):
                in_table = True
                context_map[i] = ContentType.TABLE
                continue
            
            if in_table and (not stripped or not stripped.startswith('|')):
                in_table = False
            
            if in_table:
                context_map[i] = ContentType.TABLE
                continue
            
            # Single line contexts
            if self.patterns['header'].match(stripped):
                context_map[i] = ContentType.HEADER
            elif self.patterns['list_item'].match(stripped):
                context_map[i] = ContentType.LIST_ITEM
            elif self.patterns['quote'].match(stripped):
                context_map[i] = ContentType.QUOTE
            elif self.patterns['code_inline'].search(line):
                context_map[i] = ContentType.CODE_INLINE
            else:
                context_map[i] = ContentType.PARAGRAPH
        
        return context_map
    
    def extract_sections(self, text: str) -> List[Tuple[str, ContentType, int, int]]:
        """Extract document sections with their types and positions"""
        sections = []
        lines = text.split('\n')
        context_map = self.parse_document(text)
        
        current_section = []
        current_type = None
        start_line = 0
        
        for i, line in enumerate(lines):
            line_type = context_map.get(i, ContentType.PARAGRAPH)
            
            if current_type is None:
                current_type = line_type
                start_line = i
            
            if line_type != current_type and current_section:
                # Save current section
                sections.append((
                    '\n'.join(current_section),
                    current_type,
                    start_line,
                    i - 1
                ))
                current_section = [line]
                current_type = line_type
                start_line = i
            else:
                current_section.append(line)
        
        # Save last section
        if current_section:
            sections.append((
                '\n'.join(current_section),
                current_type,
                start_line,
                len(lines) - 1
            ))
        
        return sections
    
    def get_compression_level(self, content_type: ContentType) -> str:
        """Get recommended compression level for content type"""
        compression_levels = {
            ContentType.HEADER: "light",         # Keep readable
            ContentType.CODE_BLOCK: "none",      # Don't compress
            ContentType.CODE_INLINE: "none",     # Don't compress
            ContentType.LIST_ITEM: "aggressive", # Maximum compression
            ContentType.PARAGRAPH: "normal",     # Standard compression
            ContentType.QUOTE: "normal",         # Standard compression
            ContentType.TABLE: "light",          # Keep structure clear
            ContentType.METADATA: "none"         # Don't compress
        }
        return compression_levels.get(content_type, "normal")
    
    def should_preserve_formatting(self, content_type: ContentType) -> bool:
        """Check if formatting should be preserved for content type"""
        preserve_types = {
            ContentType.CODE_BLOCK,
            ContentType.CODE_INLINE,
            ContentType.TABLE,
            ContentType.METADATA
        }
        return content_type in preserve_types
    
    def extract_code_blocks(self, text: str) -> List[Tuple[str, int, int]]:
        """Extract all code blocks with their positions"""
        code_blocks = []
        lines = text.split('\n')
        in_code = False
        start = 0
        code_lines = []
        
        for i, line in enumerate(lines):
            if self.patterns['code_fence'].match(line.strip()):
                if not in_code:
                    in_code = True
                    start = i
                    code_lines = [line]
                else:
                    code_lines.append(line)
                    code_blocks.append((
                        '\n'.join(code_lines),
                        start,
                        i
                    ))
                    in_code = False
                    code_lines = []
            elif in_code:
                code_lines.append(line)
        
        return code_blocks
    
    def extract_inline_code(self, text: str) -> List[Tuple[str, int, int]]:
        """Extract inline code segments with positions"""
        inline_segments = []
        
        for match in self.patterns['code_inline'].finditer(text):
            inline_segments.append((
                match.group(0),
                match.start(),
                match.end()
            ))
        
        return inline_segments