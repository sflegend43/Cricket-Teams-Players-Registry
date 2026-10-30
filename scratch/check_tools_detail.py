import json

with open(r'C:\Users\E-TIME\.gemini\antigravity\brain\84bc2c3c-00ef-458b-8619-f403108c12cb\.system_generated\logs\transcript_full.jsonl', 'r', encoding='utf-8') as f:
    for line in f:
        obj = json.loads(line)
        idx = obj.get('step_index')
        if idx in [300, 395, 498]:
            print(f'=== STEP {idx} PLANNER RESPONSE ===')
            for tc in obj.get('tool_calls', []):
                print(tc.get('name'), tc.get('args'))
