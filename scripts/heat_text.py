"""Print an HTML file as plain text (reading helper). usage: heat_text.py file.html"""
import sys,re,html
t=open(sys.argv[1],encoding='utf8',errors='replace').read()
t=re.sub(r'<(script|style).*?</\1>','',t,flags=re.S)
t=html.unescape(re.sub(r'<[^>]+>','',re.sub(r'</(p|div|li|tr|h\d|td)>','\n',t)))
print(re.sub(r'\n\s*\n+','\n',t))
