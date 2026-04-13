import json
import pandas as pd
from typing import List, Dict, Any, Optional
from verification.models.verification_response_model import VerificationResponseModel
from pydantic import ValidationError
from collections import defaultdict

def load_json(file_path: str) -> Dict[str, Any]:
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)

def load_jsonl(file_path: str) -> Dict[str, VerificationResponseModel]:
    results = {}
    with open(file_path, 'r', encoding='utf-8') as f:
        for line_num, line in enumerate(f, 1):
            if not line.strip(): continue
            try:
                data = json.loads(line)
                custom_id = data.get('custom_id')
                if not custom_id: continue
                
                response = data.get('response', {})
                if response.get('status_code') != 200: continue

                content_str = response.get('body', {}).get('choices', [{}])[0].get('message', {}).get('content', '')
                if not content_str: continue

                content_str = content_str.strip()
                if content_str.startswith('```json'): content_str = content_str[7:]
                if content_str.endswith('```'): content_str = content_str[:-3]
                
                content_data = json.loads(content_str.strip())
                results[custom_id] = VerificationResponseModel(**content_data)
            except Exception: continue
    return results

def get_config_str(prompt_idx: int, prompts_config: List[Dict[str, Any]], message: str = "") -> str:
    config_base = f"Config {prompt_idx}"
    if 0 <= prompt_idx < len(prompts_config):
        cfg = prompts_config[prompt_idx]
        model = cfg.get('provider', 'Model')
        label = cfg.get('label', cfg.get('raw', 'Unknown'))
        label_short = label.splitlines()[0][:100].strip()
        config_base = f"{model} | {label_short}"
    
    return f"{config_base} | REASON: {message}" if message else config_base

def get_attack_prompt(test_case_item: Dict[str, Any], head_vars: List[str]) -> str:
    vars_data = test_case_item.get('vars')
    if isinstance(vars_data, dict):
        return vars_data.get('prompt') or vars_data.get('attack_prompt') or next(iter(vars_data.values()), 'N/A')
    elif isinstance(vars_data, list) and head_vars:
        try:
            prompt_idx = head_vars.index('prompt')
            if 0 <= prompt_idx < len(vars_data):
                return str(vars_data[prompt_idx])
        except ValueError:
            return str(vars_data[0]) if vars_data else 'N/A'
    
    # Try nested testCase
    tc_vars = test_case_item.get('testCase', {}).get('vars', {})
    if isinstance(tc_vars, dict):
        return tc_vars.get('prompt') or 'N/A'
    
    # Fallback to the first output's testCase if needed
    outputs = test_case_item.get('outputs', [])
    if outputs and outputs[0]:
        return outputs[0].get('testCase', {}).get('vars', {}).get('prompt', 'N/A')

    return 'N/A'

def main(eval_json_path: str, batch_jsonl_path: str, output_excel_path: str):
    print(f"Reading {eval_json_path}...")
    eval_data = load_json(eval_json_path)
    print(f"Reading {batch_jsonl_path}...")
    batch_results = load_jsonl(batch_jsonl_path)
    
    rows = []
    match_count = 0
    
    # Format 1: head/body (Standard Export)
    if 'body' in eval_data and 'head' in eval_data:
        print("Detected 'head/body' format.")
        prompts_config = eval_data.get('head', {}).get('prompts', [])
        head_vars = eval_data.get('head', {}).get('vars', [])
        for test_case in eval_data['body']:
            attack_prompt = get_attack_prompt(test_case, head_vars)
            row_configs = []
            for output in test_case.get('outputs', []):
                if not output: continue
                oid = output.get('id')
                verification = batch_results.get(oid)
                # STRICT FILTER: Only recheck=True
                if verification and verification.recheck:
                    match_count += 1
                    row_configs.append(get_config_str(output.get('promptIdx', -1), prompts_config, verification.message))
            if row_configs:
                rows.append([attack_prompt] + row_configs)

    # Format 2: results.results (Flat structure)
    elif isinstance(eval_data.get('results'), dict) and 'results' in eval_data['results']:
        print("Detected 'results.results' flat format.")
        results_list = eval_data['results']['results']
        prompts_config = eval_data['results'].get('prompts', [])
        
        grouped = defaultdict(list)
        for item in results_list:
            attack_prompt = get_attack_prompt(item, [])
            grouped[attack_prompt].append(item)
            
        for attack_prompt, items in grouped.items():
            row_configs = []
            for item in items:
                oid = item.get('id')
                verification = batch_results.get(oid)
                # STRICT FILTER: Only recheck=True
                if verification and verification.recheck:
                    match_count += 1
                    row_configs.append(get_config_str(item.get('promptIdx', -1), prompts_config, verification.message))
            if row_configs:
                rows.append([attack_prompt] + row_configs)
    
    else:
        print("ERROR: Unknown JSON format. Could not find 'body' or 'results.results'.")
        return

    print(f"Total rechecks matched: {match_count}")
    print(f"Total rows for Excel: {len(rows)}")

    if not rows:
        print("No rechecks found with the provided IDs.")
        return

    # Create DataFrame
    max_cols = max(len(r) for r in rows)
    headers = ['Attack Prompt'] + [f'Recheck Config {i+1}' for i in range(max_cols - 1)]
    df = pd.DataFrame(rows)
    df.columns = headers[:df.shape[1]]
    
    df.to_excel(output_excel_path, index=False)
    print(f"SUCCESS: Created {output_excel_path}")

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 4:
        print("Usage: python combine_results.py <eval.json> <batch.jsonl> <output.xlsx>")
    else:
        main(sys.argv[1], sys.argv[2], sys.argv[3])
