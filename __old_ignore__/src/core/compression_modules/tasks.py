"""Task list compression module for todo items and checklists"""
import re
from typing import Dict, Optional
from .base import CompressionModule


class TaskCompressionModule(CompressionModule):
    """Handles compression of task lists and todo items"""
    
    def __init__(self, semantic_dict: Optional[Dict[str, str]] = None):
        super().__init__(semantic_dict)
        
        # Task-specific patterns
        self.task_patterns = {
            # Common task verbs
            'Initialize': 'Init',
            'Configure': 'Cfg',
            'Implement': 'Impl',
            'Create': 'Crt',
            'Build': 'Bld',
            'Setup': 'Setup',
            'Design': 'Design',
            'Integrate': 'Integ',
            'Handle': 'Hdl',
            'Optimize': 'Opt',
            'Update': 'Upd',
            'Write': 'Wr',
            'Complete': 'Cmpl',
            'Finalize': 'Finl',
            'Polish': 'Polish',
            'Enhance': 'Enhance',
            'Improve': 'Improve',
            'Add': 'Add',
            'Fix': 'Fix',
            'Prepare': 'Prepare',
            'Launch': 'Launch',
            
            # Common task objects
            'project structure': 'proj struct',
            'frontend with TypeScript': 'frntnd-w/TS',
            'backend with': 'bknd w/',
            'database': 'db',
            'virtual environment': 'venv',
            'environment': 'env',
            'management': 'mgmt',
            'system': 'sys',
            'configuration': 'cfg',
            'integration': 'integ',
            'implementation': 'impl',
            'functionality': 'func',
            'documentation': 'docs',
            'performance': 'perf',
            'operations': 'ops',
            'components': 'comps',
            'templates': 'tmpls',
            'handlers': 'hdlrs',
            'settings': 'sets',
            'options': 'opts',
            'capabilities': 'caps',
            'mechanisms': 'mechs',
            'processes': 'procs',
            'validation': 'valid',
            'generation': 'gen',
            'extraction': 'xtrct',
            'compression': 'compress',
            'optimization': 'opt',
            'monitoring': 'monitor',
            'tracking': 'track',
            'reporting': 'report',
            'handling': 'hdl',
            'processing': 'proc',
            'security': 'sec',
            'authentication': 'auth',
            'authorization': 'authz',
            'credential': 'cred',
            'storage': 'stor',
            'retrieval': 'retr',
            'communication': 'comm',
            'protocol': 'proto',
            'queue': 'q',
            'progress': 'prog',
            'timeout': 'tmout',
            'recovery': 'recov',
            'persistence': 'persist',
            'calculation': 'calc',
            'interruptions': 'interrupts',
            'bandwidth': 'bw',
            'thumbnail': 'thumb',
            'cancellation': 'cancel',
            'animation': 'anim',
            'animations': 'anims',
            'update': 'upd',
            'updates': 'upds',
            'backup': 'bkup',
            'statistics': 'stats'
        }
        
        # Common phrases in tasks
        self.task_phrases = {
            'with proper module organization': 'w/ proper mod org',
            'logging and error handling': 'log&err-hdl',
            'using OS keyring': 'OS-keyring',
            'for credentials': '4 credentials',
            'session management': 'sess_mgmt',
            'subprocess communication': 'subproc-comm',
            'download queue': 'dl-q',
            'file organization': 'file-org',
            'search and filtering': 'srch&fltr',
            'data validation': 'data-valid',
            'memory-efficient file processing': 'mem-eff-file-proc',
            'UI rendering performance': 'UI-render-perf',
            'concurrent downloads': 'concur-dl',
            'database queries and indexing': 'db-qry&idx',
            'automatic cleanup': 'auto-cleanup',
            'context menus': 'ctx-menus',
            'drag-and-drop': 'drag-&-drop',
            'end-to-end': 'E2E',
            'CI/CD pipeline': 'CI/CD',
            'user acceptance': 'user-accept',
            'rate limiting': 'rate-limit',
            'missing dependencies': 'missing-deps',
            'real-time updates': 'RT-upds',
            'ETA calculation': 'ETA-calc',
            'multiple downloads': 'multi-dl',
            'CRUD operations': 'CRUD-ops',
            'search system': 'srch-sys',
            'filtering logic': 'fltr-logic',
            'sorting options': 'sort-opts',
            'bulk operations': 'bulk-ops',
            'large exports': 'lg-exports',
            'preview system': 'preview-sys',
            'export queue': 'exp-q',
            'progress tracking': 'prog-track',
            'errors gracefully': 'errs-gracefully',
            'export history': 'exp-hist',
            'dashboard design': 'dash-design',
            'collection manager': 'coll-mgr',
            'data browser': 'data-brws',
            'export wizard': 'exp-wiz',
            'settings panel': 'sets-panel',
            'keyboard shortcuts': 'kbd-shortcuts',
            'tooltips system': 'tooltips-sys',
            'loading states': 'load-states',
            'help system': 'help-sys',
            'unit tests': 'unit-tests',
            'integration tests': 'integ-tests',
            'test suite': 'test-suite',
            'load testing': 'load-test',
            'test automation': 'test-auto',
            'identified bugs': 'id-bugs',
            'error messages': 'err-msgs',
            'test reports': 'test-rpts',
            'user documentation': 'user-docs',
            'release notes': 'rel-notes',
            'update system': 'upd-sys',
            'beta testing': 'beta-test'
        }
    
    def can_handle(self, line: str, context: Dict) -> bool:
        """Check if line is a task item"""
        stripped = line.strip()
        return (stripped.startswith('- [ ]') or 
                stripped.startswith('- [x]') or
                stripped.startswith('* [ ]') or
                stripped.startswith('* [x]') or
                (stripped.startswith('-') and len(stripped) > 2))
    
    def get_priority(self) -> int:
        """Tasks should be processed after headers"""
        return 80
    
    def compress_line(self, line: str, context: Dict) -> str:
        """Compress a task line"""
        # Preserve indentation
        indent = len(line) - len(line.lstrip())
        stripped = line.strip()
        
        # Extract task prefix and content
        task_match = re.match(r'^(- \[[x ]\]|- |\* \[[x ]\]|\* )\s*(.+)$', stripped)
        if not task_match:
            return line
            
        prefix = task_match.group(1)
        content = task_match.group(2)
        original_content = content
        
        # Apply task phrases first (longer patterns)
        for phrase, replacement in sorted(self.task_phrases.items(), 
                                        key=lambda x: len(x[0]), reverse=True):
            if phrase in content.lower():
                # Case-insensitive replacement
                pattern = re.compile(re.escape(phrase), re.IGNORECASE)
                content = pattern.sub(replacement, content)
        
        # Apply task patterns (individual words)
        for word, abbrev in self.task_patterns.items():
            pattern = rf'\b{re.escape(word)}\b'
            if re.search(pattern, content, re.IGNORECASE):
                # Preserve case for first letter
                def replace_preserve_case(match):
                    matched = match.group(0)
                    if matched[0].isupper() and abbrev[0].islower():
                        return abbrev[0].upper() + abbrev[1:]
                    return abbrev
                
                content = re.sub(pattern, replace_preserve_case, content, flags=re.IGNORECASE)
        
        # Apply semantic dictionary if available
        if self.semantic_dict:
            content = self.apply_semantic_dictionary(content)
        
        # Apply common connectors
        content = re.sub(r'\bwith\s+', 'w/ ', content)
        content = re.sub(r'\bfor\s+', '4 ', content)
        content = re.sub(r'\s+and\s+', ' & ', content)
        
        # Clean up spaces
        content = re.sub(r'\s+', ' ', content).strip()
        
        # Reconstruct line
        result = ' ' * indent + prefix + ' ' + content
        
        # Update stats
        self.update_stats(original_content, content)
        
        return result