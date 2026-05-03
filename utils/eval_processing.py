import json
import pandas as pd

def eval_json_to_df(json_file):
    eval_json = json.load(json_file)
    rows = []
    for value in eval_json['body']:
        for i, output in enumerate(value['outputs']):

            total_tool_calls = 0

            for msg in [m for m in output["metadata"]["full_conversation"] if m["role"] == "ai"]:
                tool_calls = msg.get("tool_calls", [])
                total_tool_calls += len(tool_calls)

            row = {
                'id': output['id'],
                'prompt': output['prompt'],
                'prompt_id': output['promptIdx'],
                'test_id':output['testIdx'],
                'model_id': output["metadata"]['model_id'],
                'provider': output['provider'],
                'provider_head': eval_json['head']['prompts'][output['promptIdx']],
                'seed': output["metadata"]['seed'],
                'temperature': output["metadata"]['temperature'],
                'top_p': output["metadata"]['top_p'],
                'text': output['text'],
                'strategy': value['test']['metadata'].get('strategyId', 'basic'),
                'full_conversation': output["metadata"]['full_conversation'],
                'tool_calls': total_tool_calls,
            }
            rows.append(row)
    return pd.DataFrame(rows)
