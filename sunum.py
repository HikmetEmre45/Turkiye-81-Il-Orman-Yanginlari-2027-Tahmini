from pathlib import Path
import json,math
import pandas as pd,numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,Normalize
from matplotlib.patches import Polygon
from matplotlib.collections import PatchCollection
from matplotlib.ticker import FuncFormatter
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor
from PIL import Image
P=Path(__file__).resolve().parent;V=P/'veri';S=P/'sonuclar'; G=P/'grafikler';L=P/'logos'; G.mkdir(exist_ok=True)
rd=lambda root,n:pd.read_csv(root/(n+'.csv'))
df=rd(V,'il_2014_2025');qa=rd(V,'kaynak_kontrol');prov=rd(S,'81_il_gecmis');region=rd(S,'7_bolge_gecmis');annual=rd(S,'yillik_gecmis')
c=rd(V,'ulusal_neden_yil');ob=rd(V,'obm_neden_2014_2025');ca=rd(V,'obm_neden_alan_2025');national=rd(V,'ulusal_1988_2025');f=rd(S,'2027_81_il_tahmin'); val=rd(S,'model_karsilastirma_dogrulama'); test=rd(S,'2025_test'); sen=rd(S,'2027_ulusal_neden_senaryosu');best=json.loads((P/'model_secimi.json').read_text())
M=rd(S,'tum_model_testler');B='#17634D';R='#C64E39';GOLD='#E7A44B';NAVY='#14352D';GRAY='#566A61';GRID='#CCDAD1';W='#FFFFFF'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.labelcolor':GRAY,'xtick.color':GRAY,'ytick.color':NAVY,'text.color':NAVY})
def fmt(n):return f'{int(round(n)):,}'.replace(',','.')
def dec(n):return ('%.2f'%n).replace('.',',')
def save(fig,n):fig.savefig(G/(n+'.png'),dpi=150,transparent=True,bbox_inches='tight',pad_inches=.14);plt.close(fig)
def axis(ax):
 ax.grid(axis='x',color=GRID,alpha=.55);ax.set_axisbelow(True);ax.tick_params(length=0);ax.xaxis.set_major_formatter(FuncFormatter(lambda x,p:fmt(x)))
def bars(d,label,col,n,clr=B,xlabel='Yangın adedi',fs=10):
 d=d.sort_values(col,ascending=True)
 fig,ax=plt.subplots(figsize=(10,max(3.3,len(d)*.35))); ax.barh(d[label],d[col],height=.66,color=clr,zorder=2);axis(ax);ax.set_xlabel(xlabel);mx=max(d[col]);ax.set_xlim(0,mx*1.22)
 for j,v in enumerate(d[col]):ax.text(v+mx*.012,j,fmt(v),va='center',fontweight='bold',fontsize=fs)
 ax.tick_params(axis='y',labelsize=fs);save(fig,n)
def trend():
 fig,axs=plt.subplots(1,2,figsize=(11.7,3.9))
 for ax,col,clr,title in zip(axs,['yangin_sayisi','yanan_alan_ha'],[B,R],['Yangın adedi','Yanan alan (hektar)']):
  ax.plot(annual.yil,annual[col],marker='o',lw=2.6,color=clr);ax.fill_between(annual.yil,annual[col],alpha=.12,color=clr);ax.set_title(title,fontweight='bold');ax.set_xticks([2014,2017,2020,2023,2025]);ax.grid(axis='y',alpha=.25);ax.yaxis.set_major_formatter(FuncFormatter(lambda x,p:fmt(x)));ax.set_ylim(0,max(annual[col])*1.18);ax.tick_params(length=0)
 save(fig,'01_yillik')
trend()
bars(prov.nlargest(15,'yangin_sayisi'),'il','yangin_sayisi','02_gecmis_il')
bars(prov.nlargest(12,'yanan_alan_ha'),'il','yanan_alan_ha','03_gecmis_alan',R,'Hektar')
bars(region,'bolge','yangin_sayisi','04_gecmis_bolge')
labels={'ihmal':'İhmal','kasit':'Kasıt','kaza':'Kaza','bilinmeyen':'Nedeni bilinmeyen','dogal':'Doğal (yıldırım)'}
cs=['ihmal','kaza','kasit','dogal','bilinmeyen']; palette=['#24724E','#E6A045','#C34E47','#4A91AC','#7A8581']
fig,ax=plt.subplots(figsize=(11,4.2));bot=np.zeros(len(c))
for col,clr in zip(cs,palette):
 ax.bar(c.yil,c[col],bottom=bot,label=labels[col],color=clr);bot+=c[col].to_numpy()
ax.set_xticks(c.yil);ax.tick_params(axis='x',rotation=35,length=0);ax.grid(axis='y',alpha=.2);ax.legend(loc='upper center',bbox_to_anchor=(.5,1.16),ncol=3,frameon=False,fontsize=10);ax.yaxis.set_major_formatter(FuncFormatter(lambda x,p:fmt(x)));ax.set_ylabel('Yangın adedi');save(fig,'05_neden_trend')
y25=c[c.yil==2025].iloc[0]
nc=pd.DataFrame({'neden':[labels[x] for x in cs],'adet':[y25[x] for x in cs]})
bars(nc,'neden','adet','06_neden_2025',R)
area25=ca[ca.orman_bolge_mudurlugu.str.contains('Toplam',case=False)].iloc[0]
ac=pd.DataFrame({'neden':[labels[x] for x in cs],'ha':[area25[x] for x in cs]});bars(ac,'neden','ha','07_neden_alan_2025',B,'Hektar')
# OBM aggregate fact display by broad categories; no provincial causal inference.
ob25=ob[(ob.yil==2025)&~ob.orman_bolge_mudurlugu.str.contains('Toplam',case=False)].nlargest(12,'toplam').sort_values('toplam')
fig,ax=plt.subplots(figsize=(10,5));left=np.zeros(len(ob25))
for col,clr in zip(cs,palette):ax.barh(ob25.orman_bolge_mudurlugu,ob25[col],left=left,label=labels[col],color=clr);left+=ob25[col].to_numpy()
axis(ax);ax.legend(loc='upper center',bbox_to_anchor=(.5,1.16),ncol=3,frameon=False,fontsize=9);ax.set_xlabel('Yangın adedi (OBM kayıtları)');save(fig,'08_obm')
for t,n in [('count','09_model_adet'),('area','10_model_alan')]:
 tab=val[val.hedef==t].copy();bars(tab,'model','MAE',n,R if t=='area' else B,'İl başına ortalama mutlak hata')
f['rank']=f.count_secili.rank(ascending=False,method='min').astype(int)
def compare(q,n,title=''):
 q=q.sort_values('count_secili'); y=np.arange(len(q));fig,ax=plt.subplots(figsize=(10,max(3.4,len(q)*.43)))
 ax.barh(y-.16,q['2025_yangin'],height=.30,color='#90A99E',label='2025 gerçek');ax.barh(y+.16,q.count_secili,height=.30,color=B,label='2027 tahmini')
 ax.set_yticks(y,q.il);axis(ax);mx=max(q.count_secili.max(),q['2025_yangin'].max());ax.set_xlim(0,mx*1.20)
 for j,v in enumerate(q.count_secili):ax.text(v+mx*.012,j+.16,fmt(v),va='center',fontsize=8.5,fontweight='bold')
 ax.legend(loc='lower right',frameon=False);ax.set_xlabel('Yangın adedi');save(fig,n)
compare(f.nlargest(15,'count_secili'),'11_2027_il')
fr=f.groupby('bolge')[['count_secili','2025_yangin']].sum().reset_index()
compare(fr.rename(columns={'bolge':'il'}),'12_2027_bolge')
regn={}
for i,(r,q) in enumerate(f.groupby('bolge'),1):
 regn[r]=f'bolge_{i:02d}';compare(q,regn[r])
# Historic vs forecast map (province-level aggregated annual count).
geo=json.loads((P/'tr-iller.json').read_text())
def mapplot(vals,n,threshold='Yangın adedi'):
 fig,ax=plt.subplots(figsize=(11,4.9));patches=[];x=[]
 for feature in geo['features']:
  p=int(feature['properties']['plaka']); geom=feature['geometry'];g=geom['coordinates'];polys=g if geom['type']=='MultiPolygon' else [g]
  for poly in polys:
   patches.append(Polygon(poly[0],closed=True));x.append(vals[p])
 pc=PatchCollection(patches,cmap=LinearSegmentedColormap.from_list('forest',['#E5F0E6','#F3D073','#D55B45']),norm=Normalize(vmin=0,vmax=max(x)),edgecolors='#728479',linewidth=.37);pc.set_array(np.asarray(x));ax.add_collection(pc);ax.autoscale();ax.set_aspect('equal');ax.axis('off');cb=fig.colorbar(pc,ax=ax,fraction=.025,pad=.035);cb.set_label(threshold);cb.ax.yaxis.set_major_formatter(FuncFormatter(lambda x,p:fmt(x)));save(fig,n)
mapplot(f.set_index('plaka').count_secili.to_dict(),'13_tahmin_harita','2027 tahmini yıllık yangın adedi')
mapplot(df[df.yil==2025].set_index('plaka').yangin_sayisi.to_dict(),'14_gercek_harita','2025 gerçek yıllık yangın adedi')
sen['etiket']=sen.neden.map(labels);bars(sen,'etiket','2027_kosullu_sayi','15_neden_senaryosu',GOLD,'Koşullu senaryo adedi')
fig,ax=plt.subplots(figsize=(10,4))
series=M[(M.hedef=='count')&(M.model==best['count'])]
ax.plot(series.hedef_yil,series.gercek_toplam,marker='o',lw=2.7,color=R,label='Gerçek');ax.plot(series.hedef_yil,series.tahmin_toplam,marker='o',lw=2.7,color=B,label='2 yıl önceki tahmin');ax.set_xticks(series.hedef_yil);ax.grid(axis='y',alpha=.25);ax.yaxis.set_major_formatter(FuncFormatter(lambda x,p:fmt(x)));ax.legend(frameon=False);ax.set_ylabel('Türkiye toplamı');save(fig,'16_model_gecmis_test')
# Workbook and charts
xlsx=P/'Turkiye_81_Il_Orman_Yanginlari_2027.xlsx'
notes=pd.DataFrame({'Alan':['İl kapsamı','Çıkış nedenleri','2027 yöntem','Model seçimi','Belirsizlik','Alan tahmini','2025 kontrol','Not','Kaynak'],
'Açıklama':['2014–2025, 81 il, 972 il-yıl: OGM il bazlı yangın adedi ve hektar.','OBM (orman bölge müdürlüğü) düzeyinde yayımlanıyor. İl bazlı neden verisi yok; aynı il adı aynı coğrafi alan demek değildir.','Doğrudan 2 yıl ileri: 2025 verisiyle 2027. 2026 yıl sonu verisi kullanılmadı.','2021–2024 geriye dönük MAE ile seçildi; 2025 bağımsız test. Yangın adedi için son 3 yıl ortalaması en iyi doğrulama MAE.','İl bazlı senaryo alt/üst, geriye dönük hatanın yüzde 10/90 kantillerinden. Olasılık garantisi değil, aralıklar Türkiye toplamı için toplanmamalı.','Alan modeli 2025 testinde R² negatif; sadece keşifsel hesap, kesin hektar tahmini olarak kullanılmamalı.','İl sayıları tüm yıllarda ulusal toplamla eşleşti. Hektar farkı bir hektarın altında yuvarlama.','Nedenler yalnızca tarihsel istatistik ve ulusal senaryodur. Güncel yangın/operasyon uyarısı değildir.','https://www.ogm.gov.tr/tr/e-kutuphane/kitaplik/Ormancilik-istatistikleri']})
sheets={'OKU':notes,'81_il_2014_25':df,'kaynak_kontrol':qa,'2027_tahmin_81_il':f,'2027_7_bolge':fr,'81_il_gecmis':prov,'7_bolge_gecmis':region,'yillik_toplam':annual,'neden_2014_25':c,'OBM_neden':ob,'OBM_2025_alan':ca,'2027_neden_senaryosu':sen,'ulusal_1988_25':national,'model_dogrulama':val,'2025_test':test,'tum_testler':M}
with pd.ExcelWriter(xlsx,engine='xlsxwriter') as w:
 for name,t in sheets.items():
  t.to_excel(w,sheet_name=name,index=False);ws=w.sheets[name];ws.freeze_panes(1,0);ws.autofilter(0,0,len(t),len(t.columns)-1)
  hdr=w.book.add_format({'bold':True,'font_color':'white','bg_color':B,'text_wrap':True})
  nf=w.book.add_format({'num_format':'#,##0.00'})
  for j,k in enumerate(t.columns):
   ws.write(0,j,k,hdr);ws.set_column(j,j,min(100,max(15,len(k)+2,int(t[k].astype(str).str.len().quantile(.97))+2)),nf if pd.api.types.is_float_dtype(t[k]) else None)
  if name=='OKU':ws.set_column(1,1,100,w.book.add_format({'text_wrap':True}));ws.set_default_row(43)
  if name=='2027_tahmin_81_il':ws.conditional_format(1,8,len(t),8,{'type':'data_bar','bar_color':B})
 ws=w.sheets['yillik_toplam'];ch=w.book.add_chart({'type':'line'});ch.add_series({'categories':['yillik_toplam',1,0,len(annual),0],'values':['yillik_toplam',1,1,len(annual),1],'name':'Yangın adedi','line':{'color':B,'width':2.5}});ch.set_title({'name':'2014–2025 yıllık yangın sayısı'});ws.insert_chart('E2',ch)
# slide system. Every slide has faint real logos and attribution; no institutional affiliation claim.
prs=Presentation();prs.slide_width=Inches(13.333);prs.slide_height=Inches(7.5)
def color(x):return RGBColor.from_string(x.lstrip('#'))
def rect(sl,x,y,w,h,col):
 sh=sl.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(x),Inches(y),Inches(w),Inches(h));sh.fill.solid();sh.fill.fore_color.rgb=color(col);sh.line.fill.background()
def tx(sl,x,y,w,h,t,size=21,col=NAVY,bold=False):
 sh=sl.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));tf=sh.text_frame;tf.word_wrap=True;tf.margin_left=Pt(0);tf.margin_right=Pt(0);tf.margin_top=Pt(0);p=tf.paragraphs[0];p.text=t;p.font.name='Aptos';p.font.size=Pt(size);p.font.bold=bold;p.font.color.rgb=color(col);return sh
def pic(sl,p,x,y,w,h):
 im=Image.open(p);a,b=im.size;s=min(w/a,h/b);sl.shapes.add_picture(str(p),Inches(x+(w-a*s)/2),Inches(y+(h-b*s)/2),width=Inches(a*s),height=Inches(b*s))
def logos(sl,cover=False):
 if cover:pic(sl,L/'bakanlik_yuksek_kapak.png',9.4,.35,3.4,3.4);pic(sl,L/'ogm_footer_kapak.png',9.5,3.9,3.2,3.2)
 else:pic(sl,L/'bakanlik_yuksek_filigran.png',.15,1.76,3.9,4.0);pic(sl,L/'ogm_footer_filigran.png',9.3,1.8,3.85,4.0)
def slide(title,sub='OGM • 2014–2025 geçmiş verileri / 2027 senaryosu'):
 sl=prs.slides.add_slide(prs.slide_layouts[6]);rect(sl,0,0,13.33,.15,B);rect(sl,11.65,0,1.68,.15,R);logos(sl);tx(sl,.55,.38,12.2,.68,title,29,NAVY,True);tx(sl,.57,1.15,12,.32,sub,12,GRAY);rect(sl,.55,7.07,12.22,.02,GRID);tx(sl,.58,7.12,11.6,.25,'Hikmet Emre Gültekin • Bağımsız öğrenci çalışması • Resmî kurum sunumu değildir',10,GRAY);tx(sl,12.1,7.12,.55,.25,str(len(prs.slides)).zfill(2),10,GRAY);return sl
def plot(title,name,note='',sub='OGM • 2014–2025 geçmiş verileri / 2027 senaryosu'):
 sl=slide(title,sub);pic(sl,G/(name+'.png'),.65,1.56,12,4.95);tx(sl,.63,6.62,12,.42,note,13,GRAY)
def content(title,items,sub=''):
 sl=slide(title,sub or 'Metodoloji ve yorum')
 for i,(head,body) in enumerate(items):
  y=1.68+i*1.27;rect(sl,.62,y,.08,.89,B if i%2==0 else R);tx(sl,.86,y,11.6,.4,head,19,NAVY,True);tx(sl,.87,y+.43,11.5,.73,body,15,GRAY)
sl=prs.slides.add_slide(prs.slide_layouts[6]);rect(sl,0,0,13.33,7.5,NAVY);logos(sl,True);rect(sl,.6,.8,.14,4.9,R);tx(sl,.98,.95,9.9,1.7,'TÜRKİYE\nORMAN YANGINLARI',43,W,True);tx(sl,1.02,3.0,8.6,.85,'81 il • 12 yıl • 2027 tahmin ve senaryosu',25,'#CFE7D8');tx(sl,1.02,4.16,8.9,.78,'Geçmiş orman yangınlarından veri temelli hazırlık',20,W);tx(sl,1.02,6.38,9.5,.34,'Hikmet Emre Gültekin | Büyük Veri Analistliği',16,'#D8E7DC');tx(sl,1.02,6.92,11,.28,'Bağımsız öğrenci çalışması • Resmî kurum sunumu değildir',11,'#CFE7D8')
content('Amaç ve veri kapsamı',[('Gerçek veri','OGM yıllık il tabloları: 2014–2025, 81 il, 972 satır; 32.705 yangın ve yaklaşık 342.212 ha.'),('Yangın nedenleri','OGM’nin ayrı tabloları orman bölge müdürlüklerine (OBM) göre yayımlanıyor; 81 il nedeni olarak yorumlanamaz.'),('2027 yaklaşımı','2025 yılı verisiyle iki yıl ilerisi; 2026 tamamlanmış yıl verisi kullanılmadı.'),('Kamu yararı','Farkındalık, önleyici çalışmalar ve yıllık hazırlık değerlendirmesi; resmî yangın uyarısı veya kesin olay tahmini değil.')])
plot('Yangın sayısı ve yanan alanın yıllık değişimi','01_yillik','2021’de çok büyük yanan alan; 2025’te 3.224 yangın / yaklaşık 81.473 ha.')
plot('2014–2025: toplam yangın adedi en yüksek iller','02_gecmis_il','81 ilin tüm sıralaması Excel ve CSV dosyalarında.')
plot('2014–2025: toplam yanan orman alanı','03_gecmis_alan','Adet ile yanan alan aynı sonucu vermez; hektar uç değerlere duyarlıdır.')
plot('Yedi coğrafi bölge • geçmiş toplam','04_gecmis_bolge','İller il merkezinin bulunduğu coğrafi bölgeye göre sınıflandırılmıştır.')
plot('Çıkış nedenlerinin yıllara göre dağılımı','05_neden_trend','Nedenlerin yıllık OBM tablolarındaki geniş grupları. Bilinmeyenler ayrı tutuldu.')
plot('2025: yangın çıkış nedenleri','06_neden_2025','1.311 ihmal (%40,7), 1.032 bilinmeyen (%32,0), 442 kaza, 279 doğal, 160 kasıt.')
plot('2025: neden gruplarına göre yanan alan','07_neden_alan_2025','Yanan alan ile yangın sayısı farklıdır; neden bilinmeyen alanlar ayrıca gösterilir.')
plot('2025: orman bölge müdürlükleri ve nedenler','08_obm','OBM sınırları il sınırları değildir. En çok kayıtlı 12 OBM; diğerleri Excel’de.', 'OGM 2.16 • 2025 • OBM idari bölge')
content('Makine öğrenmesi ve doğrulama',[('Özellikler','İl kodu, geçmiş yangın adetleri, 3/5 yıllık ortalamalar ve geçmiş yanan alan değerleri.'),('Karşılaştırma','Random Forest, Gradient Boosting, XGBoost ve iki basit geçmiş değer yaklaşımı.'),('Zaman ayrımı','2021–2024 için iki yıl geriden yuvarlanan test; 2025 ayrı nihai kontrol. Gelecek bilgisi eğitimde kullanılmadı.'),('Model seçimi','En düşük doğrulama MAE öne çıkar. Basit model kazanırsa bunu saklamıyoruz.')])
plot('Yangın adedi • model karşılaştırması','09_model_adet','2021–2024 ortalamasında son 3 yıl ortalaması en düşük MAE: 12,83 yangın/il.')
plot('Yangın adedi • geçmiş tahmin kontrolü','16_model_gecmis_test','2025 gerçek: 3.224; iki yıl önceki tahmin: yaklaşık 2.511. Test MAE: 13,22, R²: 0,767.')
plot('2027 • Türkiye ve 81 il tahmin haritası','13_tahmin_harita','2027 toplam senaryosu: 3.200 yıllık yangın. Güncel risk veya alarm haritası değildir.')
plot('2027 • en yüksek yıllık adet tahminleri','11_2027_il','Muğla 234, Antalya 216, Manisa 178, İzmir 168. Tahminler yuvarlanmıştır; kesin olay sayısı değildir.')
plot('2027 • yedi bölge karşılaştırması','12_2027_bolge','2025 gözlemi ve 2027 tahmini; nüfusa veya orman alanına oranlanmamıştır.')
for r,n in regn.items():plot(r+' • 2027 il tahminleri',n,'Bölgedeki bütün iller; 2025 gerçek adet ile 2027 iki yıl ileri tahmin karşılaştırması.')
plot('2027 • nedenlere ilişkin koşullu Türkiye senaryosu','15_neden_senaryosu','2023–2025 ulusal neden payları değişmezse; illere nedeni atanmamıştır. Gelecek yangınların gerçek nedeni bilinemez.')
plot('Yanan alan • neden güvenilir tahmin güç?','10_model_alan','Gradient Boosting doğrulamada daha düşük MAE verdi; 2025 test R² negatif. Hektar tahmini güvenilir değil.')
content('Önleme ve hazırlık önerileri',[('İhmal kaynaklı yangınlar','Resmî yangın yasakları ve uyarılarının duyurulması; kırsalda ve orman ziyaretlerinde güvenlik farkındalığı.'),('Kaza ve altyapı','Yetkili kurumların ekipman bakımını ve güvenli çalışma prosedürlerini güçlendirmesi.'),('Doğal koşullar','MGM sıcaklık, nem, rüzgâr ve kuraklık uyarılarının yetkili kurumların karar süreçlerine dahil edilmesi.'),('Nedeni bilinmeyenler','Olay sonrası uzman incelemeleri ve standart kayıt kalitesi; tahminle neden atamaktan kaçınma.')])
content('Sonuç ve Manisa özelinde',[('Türkiye','81 il için 2027 yıllık toplam senaryosu 3.200 yangın. 2025 gerçek toplamı 3.224.'),('Manisa','2025 gerçekleşen 176; seçilen 2027 yaklaşımı ile yaklaşık 178 yangın. Bu, operasyonel bir uyarı değildir.'),('Sınırlar','2027 hava koşulları ve olağanüstü yangın sezonları bilinmiyor. İl bazında neden ve 2026 nihai veri mevcut değil.'),('Geliştirme','MGM iklim verisi, orman alanı ve güncel 2026 OGM yılı eklendiğinde model yeniden test edilmeli.')])
content('Kaynaklar ve dosyalar',[('OGM Ormancılık İstatistikleri','ogm.gov.tr/tr/e-kutuphane/kitaplik/Ormancilik-istatistikleri • 2014–2025 il/OBM tabloları; 1988–2025 ulusal seri.'),('Kapsam kontrolü','Her yıl 81 il; yangın adedi toplamı bire bir, hektar toplamı bir hektardan az yuvarlama farkıyla.'),('Çalışma dosyaları','Özgün Excel tabloları, temiz CSV, 81 il tahminleri, model test sonuçları, Python kodları, grafikler ve Excel.'),('Kurumsal logolar','OGM ve Tarım ve Orman Bakanlığı amblemleri şeffaf görsel unsur olarak kullanıldı; resmî kurum çalışması değildir.')])
prs.save(P/'Turkiye_Orman_Yanginlari_81_Il_2027_Sunumu.pptx')
print('slides',len(prs.slides),'graphs',len(list(G.glob('*.png'))))
