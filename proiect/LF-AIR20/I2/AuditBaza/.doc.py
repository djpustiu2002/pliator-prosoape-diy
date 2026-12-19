from inventar import *
p=next((Path.home()/'.agents/transcripts/subagents/b950e9b2-e57e-40cc-8f71-ba52ab219c9a').glob('*.md')).read_text().splitlines(); data={}
for st,indices,labels in [(241,[3,4,5],['folt','jenlf','electr']),(398,[0,1,2,3,4,5,6,8],['kan1','kan2','jenf1','tematic','concorde','paper','bc','tex'])]:
 for i,id in zip(indices,labels):
  q=json.loads(p[st-1])['results'][i]; url=q['url']; b=subprocess.run(['curl','-sfL','--max-time','25',url],stdout=subprocess.PIPE).stdout
  if b[:4]!=b'%PDF':print('FAIL',url,flush=True);continue
  txt=subprocess.run(['pdftotext','-layout','-','-'],input=b,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,check=True).stdout.decode('utf8','ignore');(D/'.temp'/(id+'.txt')).write_text(txt);n=txt.count('\x0c'); print(id,n,url,flush=True)
  data[id]=dict(id=id,pagini=n,octeti=len(b),sha256=hashlib.sha256(b).hexdigest(),URL=url)
dumpcsv('Surse_PDF',list(data.values()))
