"""NSC Wrapper - Interface Python para o NeuroSemantic Compiler TypeScript"""
import subprocess
import json
import tempfile
from pathlib import Path
from typing import Dict, Optional
import sys
import os

class NSCWrapper:
    """Wrapper para integrar o NSC TypeScript com o MCPLoop Python"""
    
    def __init__(self):
        self.base_path = Path(__file__).parent.parent.parent
        self.nsc_path = self.base_path / "nsc"
        self.nsc_cli = self.nsc_path / "dist" / "cli.js"
        
        # Atributo de compatibilidade com UnifiedCompressor
        self.compression_dict = {}
        self._load_patterns()
        
        # Verifica se o NSC está compilado
        if not self.nsc_cli.exists():
            print(f"⚠️  NSC não encontrado em {self.nsc_cli}")
            print("   Compilando NSC...")
            self._compile_nsc()
    
    def _compile_nsc(self):
        """Compila o NSC se necessário"""
        try:
            # Muda para o diretório do NSC
            original_dir = os.getcwd()
            os.chdir(self.nsc_path)
            
            # Instala dependências se necessário
            if not (self.nsc_path / "node_modules").exists():
                subprocess.run(["npm", "install"], check=True)
            
            # Compila o TypeScript
            subprocess.run(["npm", "run", "build"], check=True)
            
            os.chdir(original_dir)
            print("✅ NSC compilado com sucesso!")
        except Exception as e:
            print(f"❌ Erro ao compilar NSC: {e}")
            raise
    
    def compress(self, text: str, use_cache: bool = True) -> Dict:
        """
        Comprime texto usando NSC
        
        Args:
            text: Texto para comprimir
            use_cache: Ignorado (mantido para compatibilidade)
            
        Returns:
            Dict com compressed, original e metrics
        """
        if not text:
            return {
                'compressed': '',
                'original': '',
                'metrics': self._empty_metrics()
            }
        
        # Cria arquivo temporário para o texto
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write(text)
            input_file = f.name
        
        try:
            # Chama NSC via node
            cmd = ['node', str(self.nsc_cli), 'compile', '-i', input_file, '--stats']
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=False
            )
            
            if result.returncode != 0:
                print(f"❌ Erro ao executar NSC: {result.stderr}")
                return {
                    'compressed': text,
                    'original': text,
                    'metrics': self._empty_metrics()
                }
            
            compressed = result.stdout.strip()
            
            # Parse das estatísticas do stderr
            metrics = self._parse_stats(result.stderr, text, compressed)
            
            return {
                'compressed': compressed,
                'original': text,
                'metrics': metrics
            }
            
        except Exception as e:
            print(f"❌ Erro ao comprimir: {e}")
            return {
                'compressed': text,
                'original': text,
                'metrics': self._empty_metrics()
            }
        finally:
            # Remove arquivo temporário
            try:
                Path(input_file).unlink()
            except:
                pass
    
    def _parse_stats(self, stderr: str, original: str, compressed: str) -> Dict:
        """Parse das estatísticas do NSC"""
        metrics = {
            'original_chars': len(original),
            'compressed_chars': len(compressed),
            'char_reduction': 0.0,
            'original_tokens': 0,
            'compressed_tokens': 0,
            'token_reduction': 0.0,
            'compression_ratio': 1.0
        }
        
        # Parse do stderr para extrair métricas
        for line in stderr.strip().split('\n'):
            if 'Original tokens:' in line:
                try:
                    metrics['original_tokens'] = int(line.split(':')[1].strip())
                except:
                    pass
            elif 'Compressed tokens:' in line:
                try:
                    metrics['compressed_tokens'] = int(line.split(':')[1].strip())
                except:
                    pass
            elif 'Reduction:' in line:
                try:
                    metrics['token_reduction'] = float(line.split(':')[1].strip().rstrip('%'))
                except:
                    pass
        
        # Calcula métricas de caracteres
        if metrics['original_chars'] > 0:
            metrics['char_reduction'] = round(
                (1 - metrics['compressed_chars'] / metrics['original_chars']) * 100, 1
            )
            metrics['compression_ratio'] = round(
                metrics['original_chars'] / max(metrics['compressed_chars'], 1), 2
            )
        
        return metrics
    
    def _empty_metrics(self) -> Dict:
        """Retorna métricas vazias"""
        return {
            'original_chars': 0,
            'compressed_chars': 0,
            'char_reduction': 0.0,
            'original_tokens': 0,
            'compressed_tokens': 0,
            'token_reduction': 0.0,
            'compression_ratio': 1.0
        }
    
    def get_stats(self) -> Dict:
        """Retorna estatísticas do compressor"""
        # Por enquanto, retorna estatísticas básicas
        return {
            'version': '0.1.0',
            'type': 'NSC TypeScript',
            'patterns_loaded': 500,  # Aproximado
            'compression_available': True
        }
    
    def reload_dictionary(self):
        """Recarrega os padrões de compressão"""
        # NSC carrega padrões automaticamente no constructor
        # Este método existe apenas para compatibilidade
        self._load_patterns()
    
    def _load_patterns(self):
        """Carrega padrões para o atributo compression_dict"""
        try:
            # Carrega padrões do arquivo screep_safe.json
            patterns_path = self.nsc_path / "patterns" / "screep_safe.json"
            if patterns_path.exists():
                with open(patterns_path) as f:
                    patterns = json.load(f)
                    # Converte para formato de dicionário
                    self.compression_dict = {
                        p['original']: p['compressed'] for p in patterns
                    }
            else:
                # Fallback para screep.json
                patterns_path = self.nsc_path / "patterns" / "screep.json"
                if patterns_path.exists():
                    with open(patterns_path) as f:
                        patterns = json.load(f)
                        self.compression_dict = {
                            p['original']: p['compressed'] for p in patterns
                        }
        except Exception as e:
            print(f"⚠️  Erro ao carregar padrões: {e}")
            self.compression_dict = {}