#!/usr/bin/env python3
"""Filtra padrões do SCREEP para eliminar conflitos e melhorar reversibilidade"""
import json
from pathlib import Path

def filter_safe_patterns():
    """Filtra apenas padrões seguros sem conflitos"""
    screep_path = Path("nsc/patterns/screep.json")
    with open(screep_path) as f:
        all_patterns = json.load(f)
    
    # Padrões a evitar (causam conflitos)
    avoid_prefixes = ['w/', 'W', '2', '4', '&', '@', '#']
    avoid_compressed = set()
    
    # Identifica todos os valores comprimidos para detectar conflitos
    compressed_values = {}
    for p in all_patterns:
        comp = p['compressed']
        if comp in compressed_values:
            print(f"⚠️  Conflito: '{comp}' usado para '{p['original']}' e '{compressed_values[comp]}'")
            avoid_compressed.add(comp)
        compressed_values[comp] = p['original']
    
    # Filtra padrões seguros
    safe_patterns = []
    for p in all_patterns:
        # Pula se tem prefixo problemático
        if any(p['compressed'].startswith(prefix) for prefix in avoid_prefixes):
            continue
            
        # Pula se está em conflito
        if p['compressed'] in avoid_compressed:
            continue
            
        # Pula se é muito curto (pode causar falsos positivos)
        if len(p['compressed']) < 3 and len(p['original']) < 8:
            continue
            
        # Pula se original e compressed são muito similares
        if p['original'].lower() == p['compressed'].lower():
            continue
            
        safe_patterns.append(p)
    
    # Reordena por tamanho de economia
    safe_patterns.sort(key=lambda x: len(x['original']) - len(x['compressed']), reverse=True)
    
    # Pega os top 200 padrões mais efetivos
    top_patterns = safe_patterns[:200]
    
    # Salva padrões filtrados
    output_path = Path("nsc/patterns/screep_safe.json")
    with open(output_path, 'w') as f:
        json.dump(top_patterns, f, indent=2)
    
    print(f"✅ Filtrados {len(top_patterns)} padrões seguros de {len(all_patterns)} totais")
    print(f"📊 Top 10 economias:")
    for p in top_patterns[:10]:
        saving = len(p['original']) - len(p['compressed'])
        print(f"   '{p['original']}' → '{p['compressed']}' (economia: {saving} chars)")

if __name__ == "__main__":
    filter_safe_patterns()