import pandas as pd
import xml.etree.ElementTree as ET
import sys
import json
import os

def parse_tab(tab_path):
    try:
        df = pd.read_csv(tab_path, sep='|', on_bad_lines='skip', engine='python')
    except Exception:
        df = pd.read_csv(tab_path, sep='\t', on_bad_lines='skip', engine='python')
        
    total_time = df[df['Event Name'] == 'performance']['Elapsed Time'].sum()
    
    # Extraction et filtrage des commandes utilisateur
    user_commands = df['Command Name'].dropna().value_counts()
    interactive_commands = [
        cmd for cmd in user_commands.index 
        if not cmd.startswith('tabui:') and ':get-' not in cmd
    ]
    
    main_action = interactive_commands[0] if len(interactive_commands) > 0 else "Action non identifiée"
    
    action_labels = {
        "tabdoc:categorical-filter": "Filter change (Dropdown / List)",
        "tabdoc:change-membership-from-existing-model": "Selection change in a filter",
        "tabdoc:set-zone-hidden-or-visible": "Show / Hide a zone or container",
        "tabdoc:select-grid-cells": "Mark selection / Click on a chart",
        "tabdoc:group-toggle-expanded": "Expand / Collapse a hierarchy"
    }
    
    user_action_readable = action_labels.get(main_action, main_action)
    
    events_summary = df.groupby('Event Name')['Elapsed Time'].agg(['sum', 'count', 'max']).to_dict(orient='index')
    top_worksheets = df.groupby('Worksheet')['Elapsed Time'].sum().sort_values(ascending=False).head(10).to_dict()
    query_time = df[df['Event Name'] == 'ExecuteQueries']['Elapsed Time'].sum()
    domain_time = df[df['Event Name'].str.contains('sort|domain|qf', case=False, na=False)]['Elapsed Time'].sum()
    compute_model_time = df[df['Event Name'] == 'compute-model-task.execute']['Elapsed Time'].sum()

    return {
        "user_action_tested": user_action_readable,
        "raw_command_tested": main_action,
        "user_commands_summary": user_commands.to_dict(),
        "total_elapsed_seconds": round(total_time, 2),
        "queries_total_seconds": round(query_time, 2),
        "sorting_and_domain_seconds": round(domain_time, 2),
        "compute_model_task_seconds": round(compute_model_time, 2),
        "top_worksheets_seconds": {k: round(v, 2) for k, v in top_worksheets.items()},
        "events_summary": events_summary
    }

def parse_twb(twb_path):
    if not twb_path or not os.path.exists(twb_path):
        return {"status": "twb_not_found_or_not_provided"}
    
    try:
        tree = ET.parse(twb_path)
        root = tree.getroot()
        
        calculations = []
        
        # Parcourir chaque balise <column>
        for col in root.iter('column'):
            caption = col.get('caption')
            tech_name = col.get('name', '')
            field_name = caption if caption else tech_name
            
            calc = col.find('calculation')
            if calc is not None:
                formula = calc.get('formula')
                if formula:
                    f_clean = formula.replace('\r\n', ' ').replace('\n', ' ').strip()
                    f_upper = f_clean.upper()
                    
                    keywords = ['FIXED', 'INCLUDE', 'EXCLUDE', 'STR(', 'RANK(', 'INDEX(', 'ATTR(', 'LOOKUP']
                    matched = [kw for kw in keywords if kw in f_upper]
                    
                    if matched:
                        calculations.append({
                            "field_name": field_name,          # Nom métier exact dans Tableau
                            "technical_id": tech_name,        # ID technique [Calculation_...]
                            "keywords_detected": matched,
                            "full_formula": f_clean           # Formule COMPLÈTE
                        })
                    
        # Filtres de contexte
        raw_context_filters = []
        for flt in root.iter('filter'):
            if flt.get('context') == 'true' or flt.get('is-context') == 'true':
                column_name = flt.get('column', flt.get('field', 'Inconnu'))
                clean_name = column_name.split('.')[-1].replace('[', '').replace(']', '').replace('none:', '').replace(':nk', '')
                raw_context_filters.append(clean_name)
                
        unique_context_filters = list(set(raw_context_filters))
        
        # Structure des sources
        datasources = []
        for ds in root.iter('datasource'):
            name = ds.get('formatted-name', ds.get('name', ''))
            has_relations = len(list(ds.iter('relation')))
            if has_relations > 1:
                datasources.append({"datasource": name, "relations_count": has_relations})

        return {
            "status": "success",
            "unique_context_filters_count": len(unique_context_filters),
            "total_context_instances_across_sheets": len(raw_context_filters),
            "unique_context_filters": unique_context_filters,
            "heavy_calculations_count": len(calculations),
            "heavy_calculations_found": calculations[:30],
            "datasources_structure": datasources
        }
        
    except Exception as e:
        return {"status": "error_parsing_twb", "details": str(e)}

if __name__ == "__main__":
    tab_file = sys.argv[1] if len(sys.argv) > 1 else "logs/perf_gantt.tab"
    twb_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    result = {
        "performance_logs": parse_tab(tab_file),
        "workbook_metadata": parse_twb(twb_file)
    }
    
    # Création automatique du dossier logs s'il n'existe pas
    os.makedirs("logs", exist_ok=True)
    
    with open("logs/report.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)
        
    print("✅ Analyse terminée : logs/report.json généré avec succès.")