import subprocess,re,json,sys
from collections import Counter
pdf=sys.argv[1]
txt=subprocess.run(['pdftotext','-layout',pdf,'-'],capture_output=True,text=True).stdout
txt=re.sub('[‎‏‪-‮⁦-⁩]','',txt)
pages=txt.split('\f')
marks={}
for i,p in enumerate(pages,1):
    for m in [x.replace('_', '-') for x in re.findall(r'XQ([A-Za-z0-9_]+?)Q', p)]:
        marks.setdefault(m,i)
fol=sorted((v,k) for k,v in marks.items() if not (k.startswith('ch') or k.startswith('part')))
spans={k:b-a for (a,k),(b,_) in zip(fol,fol[1:])}
print('marks',len(marks),'pages',len(pages)-1)
print({k:v for k,v in marks.items() if k.startswith(('ch','part'))})
print(Counter(spans.values()))
print('multi:',[k for k,s in spans.items() if s>1][:60])
json.dump(marks,open(sys.argv[2],'w'))
