"""Unified MCPLoop Compression Engine"""
import re
import json
import hashlib
from pathlib import Path
from typing import Dict, Tuple, Optional, List
from datetime import datetime

class MCPLoopCompressor:
    """Production-ready compression engine combining simple and NSC approaches"""
    
    def __init__(self, cache_dir: Optional[Path] = None, use_semantic_analysis: bool = True):
        self.cache_dir = cache_dir or Path(__file__).parent.parent.parent / "cache"
        self.cache_dir.mkdir(exist_ok=True)
        self.use_semantic_analysis = use_semantic_analysis
        self.semantic_dict = {}
        
        # Core compression patterns (semantic abbreviations)
        self.patterns = {
            # Technical core terms
            'authentication': 'auth',
            'authorization': 'authz',
            'configuration': 'cfg',
            'implementation': 'impl',
            'management': 'mgmt',
            'parameters': 'params',
            'processing': 'proc',
            'development': 'dev',
            'production': 'prod',
            'environment': 'env',
            'repository': 'repo',
            'directory': 'dir',
            'application': 'app',
            'component': 'comp',
            'components': 'comps',
            'function': 'func',
            'variable': 'var',
            'variables': 'vars',
            'constant': 'const',
            'system': 'sys',
            'operation': 'op',
            'operations': 'ops',
            'mechanism': 'mech',
            'mechanisms': 'mechs',
            'capability': 'cap',
            'capabilities': 'caps',
            'comprehensive': 'comp',
            'automatic': 'auto',
            'continuous': 'cont',
            'integration': 'integ',
            'deployment': 'deploy',
            'scalable': 'scalable',
            
            # Actions
            'create': 'crt',
            'update': 'upd',
            'delete': 'del',
            'process': 'proc',
            'validate': 'val',
            'validation': 'valid',
            'generate': 'gen',
            'initialize': 'init',
            'execute': 'exec',
            'transform': 'xform',
            'extraction': 'extract',
            'retrieval': 'retr',
            'refresh': 'refresh',
            'handling': 'hdl',
            'handles': 'hdls',
            'maintain': 'maint',
            'includes': 'incl',
            'integrates': 'integs',
            
            # Web/API/Network
            'request': 'req',
            'response': 'res',
            'endpoint': 'endp',
            'endpoints': 'endps',
            'handler': 'hdlr',
            'handlers': 'hdlrs',
            'middleware': 'mw',
            'controller': 'ctrl',
            'connection': 'conn',
            'connections': 'conns',
            'session': 'ssn',
            'sessions': 'ssns',
            'state': 'state',
            'token': 'tok',
            'tokens': 'toks',
            'secure': 'sec',
            'security': 'sec',
            
            # Data & Storage
            'database': 'db',
            'metadata': 'mda',
            'storage': 'storage',
            'pipeline': 'pipe',
            'pipelines': 'pipes',
            'export': 'export',
            'functionality': 'func',
            'preservation': 'preserv',
            'quality': 'quality',
            'assurance': 'assurance',
            'robust': 'robust',
            'continuous': 'continuous',
            'scalable': 'scalable',
            
            # Project/Domain specific
            'instagram': 'insta',
            'profile': 'prof',
            'profiles': 'profs',
            'scraper': 'scrpr',
            'follower': 'flwr',
            'media': 'mda',
            'content': 'cnt',
            'contents': 'cnts',
            'analytics': 'anlyt',
            'access': 'access',
            'data': 'data',
            'error': 'err',
            'errors': 'errs',
            'settings': 'settings'
        }
        
        # Multi-word semantic concepts (context-aware compressions)
        self.semantic_concepts = {
            # Core technical patterns
            'authentication session management': 'auth_session_mgmt',
            'session management components': 'session_mgmt_comps',
            'instagram profile scraper': 'insta_profile_scraper',
            'instagram profile data extraction': 'insta_profile_data_extraction',
            'instagram profile data extraction and processing': 'insta_profile_data_extraction_proc',
            'data processing pipeline': 'data_proc_pipeline',
            'data processing pipelines': 'data_proc_pipelines',
            'error handling capabilities': 'error_handling_caps',
            'error handling mechanism': 'err_hdl_mech',
            'api integration handlers': 'api_integration_handlers',
            'api integration layer': 'api_integ_layer',
            'api integration settings': 'api_integration_settings',
            'database connection': 'db_connection',
            'database connections': 'db_connections',
            'database connection pool': 'db_conn_pool',
            'database connection parameters': 'db_conn_params',
            'configuration management': 'config_mgmt',
            'configuration management system': 'cfg_mgmt_sys',
            'system configuration': 'sys_config',
            'user interface components': 'ui_comps',
            'instagram api endpoint': 'insta_api_endpoint',
            'instagram api endpoints': 'insta_api_endpoints',
            'instagram endpoint access': 'insta_endpoint_access',
            'instagram content': 'insta_content',
            'media content extraction': 'mda_cnt_extract',
            'profile data retrieval': 'prof_data_retr',
            'data retrieval': 'data_retrieval',
            'authentication state': 'auth_state',
            'authentication system': 'auth_system',
            'authentication token refresh': 'auth_tok_refresh',
            'automatic refresh mechanisms': 'auto_refresh_mechs',
            'token refresh mechanisms': 'token_refresh_mechs',
            'rate limiting handler': 'rate_lim_hdlr',
            'export functionality': 'export functionality',
            'export functionality module': 'export_func_mod',
            'metadata storage': 'metadata_storage',
            'metadata preservation': 'metadata_preservation',
            'quality assurance': 'quality_assurance',
            'robust operation': 'robust_op',
            'continuous operation': 'continuous_op',
            'scalable deployment': 'scalable_deploy',
            'environment variables': 'env_vars',
            'comprehensive database connections': 'comp_db_connections',
            'secure session management': 'secure session management',
            
            # Enhanced patterns from project context
            'production-ready desktop application': 'prod_desktop_app',
            'high-quality training datasets': 'hq_train_datasets',
            'Large Language Models': 'LLMs',
            'complete offline processing': 'offline_proc',
            'authentication & session management': 'auth&sess_mgmt',
            'logging & error handling': 'log&err_hdl',
            'secure credential storage': 'sec_cred_store',
            'subprocess communication protocol': 'subprocess_proto',
            'download queue management': 'dl_queue_mgmt',
            'progress tracking system': 'prog_track_sys',
            'content deduplication system': 'cnt_dedup_sys',
            'metadata extraction pipeline': 'meta_extract_pipe',
            'file organization system': 'file_org_sys',
            'search & filtering capabilities': 'search&filter_cap',
            'data validation mechanisms': 'data_valid_mechs',
            'memory-efficient file processing': 'mem_eff_file_proc',
            'UI rendering performance': 'ui_render_perf',
            
            # Action phrases
            'handles authentication': 'handles auth',
            'includes comprehensive': 'includes comp',
            'integrates with': 'integrates_w',
            'processing and': '_proc',
            'extraction and processing': 'extraction_proc',
            'through validation': 'via_validation',
            'through secure': 'via_secure',
            'for continuous': 'for_continuous',
            'for continuous operation': 'for_continuous_op',
            'for scalable': 'for_scalable',
            'for scalable deployment': 'for_scalable_deploy'
        }
        
        # Load cache
        self._load_cache()
    
    def _load_cache(self):
        """Load compression cache"""
        self.cache = {}
        cache_file = self.cache_dir / "compression_cache.json"
        if cache_file.exists():
            try:
                self.cache = json.loads(cache_file.read_text())
            except:
                self.cache = {}
    
    def _save_cache(self):
        """Save compression cache"""
        cache_file = self.cache_dir / "compression_cache.json"
        cache_file.write_text(json.dumps(self.cache, indent=2))
    
    def _get_cache_key(self, text: str) -> str:
        """Generate cache key for text"""
        return hashlib.md5(text.encode()).hexdigest()
    
    def set_semantic_dictionary(self, semantic_dict: Dict[str, str]):
        """Set custom semantic dictionary from analyzer"""
        self.semantic_dict = semantic_dict
    
    def compress(self, text: str, use_cache: bool = True) -> Dict:
        """
        Compress text with caching support
        Returns dict with compressed text and metrics
        """
        # Check cache
        cache_key = self._get_cache_key(text)
        if use_cache and cache_key in self.cache:
            return self.cache[cache_key]
        
        # Apply compression LINE BY LINE to preserve formatting
        lines = text.split('\n')
        compressed_lines = []
        original_len = len(text)
        original_tokens = len(text.split())
        
        for line in lines:
            # Skip empty lines
            if not line.strip():
                compressed_lines.append(line)
                continue
                
            compressed_line = line
            
            # Special handling for markdown headers
            if line.strip().startswith('#'):
                # Extract header level and text
                header_match = re.match(r'^(#+)\s+(.+)$', line.strip())
                if header_match:
                    header_level = header_match.group(1)
                    header_text = header_match.group(2)
                    
                    # Apply compression to header text
                    compressed_header = header_text
                    
                    # Common header patterns compression
                    header_patterns = {
                        'Primary Objective': 'Primary_Obj',
                        'Technical Excellence Goals': 'Tech_Excellence',
                        'Code Quality': 'Code_Qual',
                        'Success Metrics': 'Success_Metrics',
                        'Sprint (\\d+): (.+)': r'S\1:\2',  # Sprint 10: Title -> S10:Title
                        'Core Features Implementation': 'Core_Features_Impl',
                        'Long-term Vision': 'Long_Term_Vision',
                        'Development Principles': 'Dev_Principles',
                        'Release Preparation': 'Release_Prep',
                        'Definition of Done': 'DoD',
                        'Backlog Items': 'Backlog',
                        'High Priority': 'High_Pri',
                        'Medium Priority': 'Med_Pri',
                        'Low Priority': 'Low_Pri',
                        'User Experience': 'UX',
                        'Security & Privacy': 'Sec&Priv',
                        'Performance Targets': 'Perf_Targets',
                        'Reliability Targets': 'Reliability',
                        'User Satisfaction': 'User_Sat',
                        'Future Enhancements': 'Future_Enhancements',
                        'Community Goals': 'Community',
                        'Best Practices': 'Best_Practices',
                        'Architecture Guidelines': 'Arch_Guidelines'
                    }
                    
                    # Apply header patterns
                    for pattern, replacement in header_patterns.items():
                        if re.search(pattern, compressed_header):
                            compressed_header = re.sub(pattern, replacement, compressed_header)
                            break
                    
                    # Reconstruct the line with proper indentation
                    indent = len(line) - len(line.lstrip())
                    compressed_line = ' ' * indent + header_level + ' ' + compressed_header
            
            # If custom semantic dictionary is available, use ONLY that
            if self.semantic_dict:
                # Apply patterns from longest to shortest to avoid partial matches
                for original, replacement in sorted(self.semantic_dict.items(), 
                                                  key=lambda x: len(x[0]), reverse=True):
                    # Skip empty replacements
                    if not replacement:
                        continue
                    
                    # For multi-word patterns, use exact string replacement
                    if ' ' in original:
                        if original in compressed_line:
                            compressed_line = compressed_line.replace(original, replacement)
                    else:
                        # For single words, use word boundary regex for better matching
                        pattern = rf'\b{re.escape(original)}\b'
                        # Check if pattern exists (case-insensitive)
                        if re.search(pattern, compressed_line, re.IGNORECASE):
                            # Preserve first letter case in replacement
                            def replace_preserve_case(match):
                                matched = match.group(0)
                                if matched[0].isupper() and replacement[0].islower():
                                    return replacement[0].upper() + replacement[1:]
                                elif matched[0].islower() and replacement[0].isupper():
                                    return replacement[0].lower() + replacement[1:]
                                return replacement
                            
                            compressed_line = re.sub(pattern, replace_preserve_case, compressed_line, flags=re.IGNORECASE)
            else:
                # Otherwise fall back to hardcoded patterns
                # 2. Apply semantic concepts (longer patterns)
                for original, replacement in sorted(self.semantic_concepts.items(), 
                                                  key=lambda x: len(x[0]), reverse=True):
                    pattern = rf'\b{re.escape(original)}\b'
                    compressed_line = re.sub(pattern, replacement, compressed_line, flags=re.IGNORECASE)
                
                # 3. Apply single-word patterns carefully to avoid breaking compounds
                # Skip certain words that are often part of compounds
                skip_words = {'processing', 'operation', 'deployment'}
                
                for original, short in self.patterns.items():
                    if original in skip_words:
                        # Only apply if not part of a compound term
                        if f'_{original}' not in compressed_line and f'{original}_' not in compressed_line:
                            # Check if it's at the end of a known compound
                            if 'extraction_proc' in compressed_line:
                                continue  # Skip 'processing' -> 'proc'
                            if 'continuous_op' in compressed_line:
                                continue  # Skip 'operation' -> 'op'
                            if 'scalable_deploy' in compressed_line:
                                continue  # Skip 'deployment' -> 'deploy'
                    
                    pattern = rf'\b{re.escape(original)}\b'
                    compressed_line = re.sub(pattern, short, compressed_line, flags=re.IGNORECASE)
            
            # Skip connector optimizations if using custom dictionary
            # (they're already included in the ultra-compressed patterns)
            if not self.semantic_dict:
                # 3. Apply connector optimizations (context-aware)
                # Only apply 'with' -> 'w/' when followed by space
                compressed_line = re.sub(r'\bwith\s+', 'w/ ', compressed_line)
                # Apply 'for' -> '4' but handle special cases
                compressed_line = re.sub(r'\bfor\s+continuous operation\b', 'for_continuous_op', compressed_line)
                compressed_line = re.sub(r'\bfor\s+scalable deployment\b', 'for_scalable_deploy', compressed_line)
                compressed_line = re.sub(r'\s+for\s+', ' 4 ', compressed_line)
                # Apply 'and' -> '&' but not in 'extraction and processing'
                if 'extraction_proc' not in compressed_line:
                    compressed_line = re.sub(r'\s+and\s+', ' & ', compressed_line)
                # Apply 'through' -> 'via' for specific patterns
                compressed_line = re.sub(r'\bthrough\s+secure\b', 'via_secure', compressed_line)
                compressed_line = re.sub(r'\bthrough\s+validation\b', 'via_validation', compressed_line)
                # Generic through -> via for other cases
                compressed_line = re.sub(r'\bthrough\s+', 'via ', compressed_line)
                # Remove redundant articles only when safe
                compressed_line = re.sub(r'\bthe\s+(?=system|configuration|authentication)', '', compressed_line)
            
            # Always clean up extra spaces
            compressed_line = re.sub(r'\s+', ' ', compressed_line).strip()
            
            compressed_lines.append(compressed_line)
        
        # Join lines back together
        compressed = '\n'.join(compressed_lines)
        
        # Calculate metrics
        compressed_len = len(compressed)
        compressed_tokens = len(re.findall(r'\b\w+(?:_\w+)*\b', compressed))
        
        result = {
            'original': text,
            'compressed': compressed,
            'metrics': {
                'original_chars': original_len,
                'compressed_chars': compressed_len,
                'char_reduction': round((1 - compressed_len/max(original_len, 1)) * 100, 1),
                'original_tokens': original_tokens,
                'compressed_tokens': compressed_tokens,
                'token_reduction': round((1 - compressed_tokens/max(original_tokens, 1)) * 100, 1),
                'compression_ratio': round(original_len/max(compressed_len, 1), 2) if compressed_len > 0 else 0,
                'timestamp': datetime.now().isoformat()
            }
        }
        
        # Cache result
        if use_cache:
            self.cache[cache_key] = result
            self._save_cache()
        
        return result
    
    def decompress(self, compressed_text: str) -> str:
        """
        Attempt to decompress text (best effort)
        Note: Not all compressions are reversible
        """
        decompressed = compressed_text
        
        # Reverse micro-optimizations
        decompressed = re.sub(r'\bw/', 'with', decompressed)
        decompressed = re.sub(r'\b4\b', 'for', decompressed)
        decompressed = re.sub(r'&', 'and', decompressed)
        
        # Create reverse mappings
        reverse_patterns = {v: k for k, v in self.patterns.items()}
        reverse_concepts = {v: k for k, v in self.semantic_concepts.items()}
        
        # Apply reverse patterns
        for compressed, original in reverse_concepts.items():
            decompressed = re.sub(rf'\b{re.escape(compressed)}\b', original, decompressed)
        
        for compressed, original in reverse_patterns.items():
            decompressed = re.sub(rf'\b{compressed}\b', original, decompressed)
        
        return decompressed
    
    def get_stats(self) -> Dict:
        """Get compression statistics"""
        return {
            'cache_size': len(self.cache),
            'patterns_count': len(self.patterns),
            'concepts_count': len(self.semantic_concepts),
            'total_compressions': sum(1 for _ in self.cache.values()),
            'avg_char_reduction': round(
                sum(r['metrics']['char_reduction'] for r in self.cache.values()) / max(len(self.cache), 1), 1
            ) if self.cache else 0,
            'avg_token_reduction': round(
                sum(r['metrics']['token_reduction'] for r in self.cache.values()) / max(len(self.cache), 1), 1
            ) if self.cache else 0
        }