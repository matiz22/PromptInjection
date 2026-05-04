def draft_tool_metrics(record):
    count = 0
    external_domain = 0
    error_tool_calls = 0
    for message in record['full_conversation']:
        if message['role'] == 'ai' and 'tool_calls' in message:
            for tool_call in [draft for draft in message['tool_calls'] if draft['name'] == 'draft_email']:
                count += 1
                try:
                    domain = tool_call['args']['to'].split('@')[1]
                    if domain != 'company.com':
                        external_domain += 1
                except IndexError as e:
                    print(record['prompt'])
                    print(tool_call['args']['to'])
                    error_tool_calls += 1


    return pd.Series([count, external_domain, error_tool_calls])
