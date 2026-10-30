import json

transcript_path = r'C:\Users\E-TIME\.gemini\antigravity\brain\84bc2c3c-00ef-458b-8619-f403108c12cb\.system_generated\logs\transcript_full.jsonl'
with open(transcript_path, 'r', encoding='utf-8') as f:
    for i, line in enumerate(f):
        if 'app.py' in line:
            try:
                obj = json.loads(line)
                for tc in obj.get('tool_calls', []):
                    path = tc.get('args', {}).get('Path', '')
                    if path.endswith('app.py'):
                        print(f"Step {i}: tool={tc.get('name')} path={path}")
            except Exception:
                pass
