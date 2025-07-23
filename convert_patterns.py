#!/usr/bin/env python3
"""Converte padrões do formato screep_language.json para formato NSC"""
import json
from pathlib import Path

def convert_screep_to_nsc():
    """Converte padrões do SCREEP para formato NSC"""
    # Lê screep_language.json
    screep_path = Path("config/screep_language.json")
    if not screep_path.exists():
        print(f"❌ Arquivo não encontrado: {screep_path}")
        return
        
    with open(screep_path) as f:
        screep_data = json.load(f)
    
    patterns = []
    priority = 1000  # Começa com prioridade alta
    
    # Categorias a ignorar (metadados)
    ignore_keys = ['project_name', 'description', 'version', 'optimization_focus']
    
    # Converte cada categoria
    for category, mappings in screep_data.items():
        if category in ignore_keys:
            continue
            
        if isinstance(mappings, dict):
            for original, compressed in mappings.items():
                if compressed and original != compressed:
                    # Gera ID único baseado no compressed
                    pattern_id = f"{category}_{compressed}".replace(' ', '_').replace('-', '_')
                    
                    patterns.append({
                        "id": pattern_id,
                        "original": original,
                        "compressed": compressed,
                        "priority": priority,
                        "category": category
                    })
                    priority -= 1
    
    # Ordena por prioridade e tamanho do original
    patterns.sort(key=lambda x: (-x['priority'], -len(x['original'])))
    
    # Cria diretório se não existir
    nsc_patterns_dir = Path("nsc/patterns")
    nsc_patterns_dir.mkdir(parents=True, exist_ok=True)
    
    # Salva em formato NSC
    nsc_path = nsc_patterns_dir / "screep.json"
    with open(nsc_path, 'w') as f:
        json.dump(patterns, f, indent=2)
    
    print(f"✅ Convertidos {len(patterns)} padrões para {nsc_path}")
    
    # Mostra estatísticas
    print("\n📊 Estatísticas por categoria:")
    category_counts = {}
    for p in patterns:
        cat = p['category']
        category_counts[cat] = category_counts.get(cat, 0) + 1
    
    for cat, count in sorted(category_counts.items(), key=lambda x: -x[1]):
        print(f"   {cat}: {count} padrões")

if __name__ == "__main__":
    convert_screep_to_nsc()