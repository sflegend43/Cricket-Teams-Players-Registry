with open('series.html', 'r', encoding='utf-8') as f:
    c = f.read()

import re
idx = c.find('squadViewModal')
if idx != -1:
    print(c[idx:idx+2500])
