from urllib.request import urlopen,Request
from urllib.parse import quote
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor,as_completed
import json
P=Path(__file__).parent
root="https://www.ogm.gov.tr/tr/e-kutuphane-sitesi/Ormancilikistatistikleri/"
jobs=[]
for y in range(2014,2026):
  prefix="2.14" if y>=2024 else "2.12" if y==2023 else "12.4"
  jobs.append((f'il_{y}.xlsx',root+quote(f'{prefix} İllere göre orman yangınlarının dağılımı,{y}.xlsx')+'?download=1&web=0'))
  prefix="2.16" if y>=2024 else "2.14" if y==2023 else "12.6"
  if y==2017: filename='12.6 Yangınların çıkış sebeplerine göre bölge müdürlüklerine sayısal dağ....xlsx'
  elif y>=2024: filename=f'{prefix} Yangınların çıkış sebeplerinin bölge müdürlüklerine sayısal dağılımı, {y}.xlsx'
  else:filename=f'{prefix} Yangınların çıkış sebeplerine göre bölge müdürlüklerine sayısal dağılımı, {y}.xlsx'
  jobs.append((f'neden_obm_{y}.xlsx',root+quote(filename)+'?download=1&web=0'))
jobs += [('ulusal_1988_2025.xls',root+quote('2.11 Orman yangınları, 1988-2025.xls')+'?download=1&web=0'),('neden_alan_2025.xlsx',root+quote('2.15 Yangınların çıkış sebeplerinin bölge müdürlüklerine alansal dağılımı, 2025.xlsx')+'?download=1&web=0'),('ogm.png','https://www.ogm.gov.tr/_catalogs/masterpage/OGM/assets/images/logo-image.png'),('bakanlik.png','https://www.ogm.gov.tr/_catalogs/masterpage/OGM/assets/images/logo-image-bakanlik.png')]
def fetch(job):
  name,url=job
  out=P/('logos' if name.endswith('.png') else 'ham_veri')/name;out.parent.mkdir(exist_ok=True)
  try:
    with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=35) as r: data=r.read()
    assert data.startswith(b'PK') if name.endswith('xlsx') else data.startswith(b'\xd0\xcf') if name.endswith('xls') else data.startswith(b'\x89PNG'),data[:80]
    out.write_bytes(data);return name,len(data),'OK'
  except Exception as e:return name,0,str(e)
with ThreadPoolExecutor(max_workers=5) as ex:
 for fut in as_completed([ex.submit(fetch,j) for j in jobs]):print(fut.result(),flush=True)
(P/'kaynaklar.json').write_text(json.dumps(dict(jobs),ensure_ascii=False,indent=2))
