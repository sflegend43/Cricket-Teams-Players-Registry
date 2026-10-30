with open('signup.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
print("Script tags in signup.html:")
print(re.findall(r'<script.*?</script>', text, re.DOTALL))

print("\n=== auth.js signup handler ===")
with open('auth.js', 'r', encoding='utf-8') as f:
    atext = f.read()
start = atext.find('signupForm.addEventListener')
print(atext[start:start+700])

print("\n=== signup.js ===")
with open('signup.js', 'r', encoding='utf-8') as f:
    print(f.read()[:800])
