"""Semantic analyzer for intelligent context compression"""
import json
from pathlib import Path
from typing import Dict

class SemanticAnalyzer:
    """Analyzes project content using language dictionary"""
    
    def __init__(self):
        self.language_dict = {}
        self.project_root = Path(__file__).parent.parent.parent
        
    def load_language_dictionary(self) -> Dict[str, str]:
        """Load the project-specific language dictionary"""
        dict_path = self.project_root / "screep_language.json"
        
        if dict_path.exists():
            with open(dict_path, 'r') as f:
                data = json.load(f)
                
            # Flatten all categories into one dictionary
            compression_dict = {}
            
            # Process all categories in the JSON file
            for category, mappings in data.items():
                if isinstance(mappings, dict) and category not in ['project_name', 'description', 'version', 'optimization_focus']:
                    for original, compressed in mappings.items():
                        compression_dict[original] = compressed
                        # Also add lowercase version if not already present
                        if original.lower() not in compression_dict:
                            compression_dict[original.lower()] = compressed.lower() if compressed else compressed
            
            return compression_dict
        else:
            # Fallback to basic dictionary if file not found
            return self._get_basic_dictionary()
    
    def get_project_specific_dict(self, project_root: Path) -> Dict[str, str]:
        """Get project-specific compression dictionary from JSON file"""
        return self.load_language_dictionary()
    
    def _get_basic_dictionary(self) -> Dict[str, str]:
        """Fallback basic dictionary"""
        return {
            'authentication': 'auth',
            'management': 'mgmt',
            'configuration': 'cfg',
            'implementation': 'impl',
            'system': 'sys',
            'database': 'db',
            'application': 'app',
            'with': 'w/',
            'for': '4',
            'and': '&'
        }