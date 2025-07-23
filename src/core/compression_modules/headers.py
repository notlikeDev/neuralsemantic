"""Header compression module for markdown headers"""
import re
from typing import Dict
from .base import CompressionModule


class HeaderCompressionModule(CompressionModule):
    """Handles compression of markdown headers"""
    
    def __init__(self, semantic_dict: Optional[Dict[str, str]] = None):
        super().__init__(semantic_dict)
        
        # Header-specific patterns
        self.header_patterns = {
            # Project structure headers
            'Primary Objective': 'Primary_Obj',
            'Technical Excellence Goals': 'Tech_Excellence',
            'Code Quality': 'Code_Qual',
            'Success Metrics': 'Success_Metrics',
            'Core Features Implementation': 'Core_Features_Impl',
            'Long-term Vision': 'Long_Term_Vision',
            'Long Term Vision': 'Long_Term_Vision',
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
            'Architecture Guidelines': 'Arch_Guidelines',
            
            # Sprint headers
            'Current Sprint': 'CurrSprint',
            'Sprint Duration': 'SprintDur',
            'Sprint Goal': 'SprintGoal',
            'Week (\\d+) Tasks': r'Wk\1_Tasks',
            'Backend Services': 'Backend_Svcs',
            'Frontend Foundation': 'Frontend_Found',
            'Security Implementation': 'Sec_Impl',
            'Session Management': 'Sess_Mgmt',
            'Python Environment': 'Py_Env',
            'Instaloader Integration': 'IL_Integ',
            'Download Engine': 'DL_Engine',
            'Progress Tracking': 'Prog_Track',
            'Storage System': 'Stor_Sys',
            'Database Operations': 'DB_Ops',
            'Export Formats': 'Exp_Fmts',
            'Export Management': 'Exp_Mgmt',
            'UI Components': 'UI_Comps',
            'Testing Implementation': 'Test_Impl',
            'Quality Assurance': 'QA',
            'Release Tasks': 'Rel_Tasks',
            'Code Standards': 'Code_Stds',
            'Feature Completion': 'Feat_Complete',
            'Release Criteria': 'Rel_Criteria',
            
            # Technical headers
            'Technical Architecture': 'Tech_Arch',
            'Application Features': 'App_Features',
            'Core Stack': 'Core_Stk',
            'Key Technologies': 'Key_Tech',
            'Database Schema': 'DB_Schema',
            'Primary Tables': 'Primary_Tables',
            'Data Protection': 'Data_Protection',
            'Network Security': 'Network_Sec',
            'Performance Optimizations': 'Perf_Opts',
            'Concurrent Operations': 'Concur_Ops',
            'Memory Management': 'Mem_Mgmt',
            'Storage Optimization': 'Stor_Opt',
            'User Interface': 'UI',
            'Design Principles': 'Design_Principles',
            'Core Components': 'Core_Comps',
            'Development Workflow': 'Dev_Workflow',
            'Build Requirements': 'Bld_Reqs',
            'Testing Strategy': 'Test_Strategy',
            
            # Phase headers
            'Phase (\\d+)': r'P\1',
            'Sprint (\\d+)': r'S\1',
            
            # Compound patterns
            'Authentication & Session Management': 'Auth&SessMgmt',
            'Authentication System': 'Auth_Sys',
            'Content Collection Engine': 'CntCollectEng',
            'Data Management': 'DataMgmt',
            'Export System': 'ExpSys',
            'Performance & Optimization': 'Perf&Opt',
            'Testing & QA': 'Testing&QA',
            'Multi-Platform Content Collection': 'Multi-Plat_Cnt_Collect',
            'Dataset Export Formats': 'Dataset_Exp_Fmts',
            'Advanced Data Management': 'Adv_Data_Mgmt',
            'Session & Authentication': 'Sess&Auth'
        }
    
    def can_handle(self, line: str, context: Dict) -> bool:
        """Check if line is a markdown header"""
        return line.strip().startswith('#')
    
    def get_priority(self) -> int:
        """Headers should be processed first"""
        return 100
    
    def compress_line(self, line: str, context: Dict) -> str:
        """Compress a header line"""
        stripped = line.strip()
        if not stripped.startswith('#'):
            return line
            
        # Extract header components
        match = re.match(r'^(#+)\s+(.+)$', stripped)
        if not match:
            return line
            
        header_level = match.group(1)
        header_text = match.group(2)
        original_text = header_text
        
        # Apply header patterns
        compressed_header = header_text
        pattern_applied = False
        
        for pattern, replacement in self.header_patterns.items():
            if '\\d' in pattern or '\\1' in replacement:
                # Regex pattern
                if re.search(pattern, compressed_header):
                    compressed_header = re.sub(pattern, replacement, compressed_header)
                    pattern_applied = True
                    break
            else:
                # Exact match
                if compressed_header == pattern:
                    compressed_header = replacement
                    pattern_applied = True
                    break
        
        # If no specific pattern matched, apply semantic dictionary
        if not pattern_applied and self.semantic_dict:
            compressed_header = self.apply_semantic_dictionary(compressed_header)
        
        # Reconstruct line with original indentation
        indent = len(line) - len(line.lstrip())
        result = ' ' * indent + header_level + ' ' + compressed_header
        
        # Update stats
        self.update_stats(original_text, compressed_header)
        
        return result