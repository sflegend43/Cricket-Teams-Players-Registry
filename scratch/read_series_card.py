with open('series.js', 'r', encoding='utf-8') as f:
    text = f.read()

start = text.find('function renderCard(')
if start == -1:
    start = text.find('renderSeries')
print(text[start:start+1200])
