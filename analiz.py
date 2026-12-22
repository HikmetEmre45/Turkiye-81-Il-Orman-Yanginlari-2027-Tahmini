from pathlib import Path
import re,json,math
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor,GradientBoostingRegressor
from sklearn.metrics import mean_absolute_error,mean_squared_error,r2_score
from xgboost import XGBRegressor
P=Path(__file__).resolve().parent; R=P/'ham_veri'; V=P/'veri'; S=P/'sonuclar'; V.mkdir(exist_ok=True);S.mkdir(exist_ok=True)
# OGM province tables are two horizontal four-column blocks. Plate codes based on official province names.
province_names="Adana|Adıyaman|Afyonkarahisar|Ağrı|Amasya|Ankara|Antalya|Artvin|Aydın|Balıkesir|Bilecik|Bingöl|Bitlis|Bolu|Burdur|Bursa|Çanakkale|Çankırı|Çorum|Denizli|Diyarbakır|Edirne|Elazığ|Erzincan|Erzurum|Eskişehir|Gaziantep|Giresun|Gümüşhane|Hakkari|Hatay|Isparta|Mersin|İstanbul|İzmir|Kars|Kastamonu|Kayseri|Kırklareli|Kırşehir|Kocaeli|Konya|Kütahya|Malatya|Manisa|Kahramanmaraş|Mardin|Muğla|Muş|Nevşehir|Niğde|Ordu|Rize|Sakarya|Samsun|Siirt|Sinop|Sivas|Tekirdağ|Tokat|Trabzon|Tunceli|Şanlıurfa|Uşak|Van|Yozgat|Zonguldak|Aksaray|Bayburt|Karaman|Kırıkkale|Batman|Şırnak|Bartın|Ardahan|Iğdır|Yalova|Karabük|Kilis|Osmaniye|Düzce".split('|')
def norm(x):return ''.join(c for c in str(x).strip().casefold().replace('ı','i').replace('i̇','i') if c.isalnum())
pcode={norm(n):i for i,n in enumerate(province_names,1)}
pcode.update({'icel':33,'afyon':3,'kmaras':46,'kahramanmaras':46,'sanliurfa':63,'urfa':63})
regions={'Marmara':[22,39,59,34,41,54,77,16,11,10,17],'Ege':[35,45,9,48,20,64,43,3],'Akdeniz':[7,32,15,33,1,80,46,31],'İç Anadolu':[6,26,42,70,71,40,50,68,51,38,66,58,18],'Karadeniz':[14,81,67,74,78,37,57,55,5,19,60,52,28,29,61,53,8,69],'Doğu Anadolu':[24,25,36,75,76,4,62,12,49,13,65,30,23,44],'Güneydoğu Anadolu':[27,79,2,63,21,47,72,56,73]}
reg={p:r for r,ps in regions.items() for p in ps}
def num(x,zero=False):
    if isinstance(x,str) and x.strip() in ['-','_','–','—','*']:return 0.0 if zero else np.nan
    if pd.isna(x):return np.nan
    return float(x.replace(' ','').replace('\xa0','').replace(',','.')) if isinstance(x,str) else float(x)
d=[];checks=[]
for f in sorted(R.glob('il_*.xlsx')):
    year=int(f.stem.split('_')[-1]); t=pd.read_excel(f,header=None)
    ss=[]
    for _,r in t.iterrows():
      for j in [0,5]:
       if re.fullmatch(r'TR[A-Z0-9]{3}',str(r[j]).strip()):
         code=str(r[j]).strip(); pl=pcode[norm(r[j+1])];n=num(r[j+2],True);ha=num(r[j+3],True)
         assert not pd.isna(n) and not pd.isna(ha)
         ss.append((year,pl,province_names[pl-1],reg[pl],code,int(n),ha,str(r[j+2]),str(r[j+3])))
    assert len(ss)==81 and len(set(a[1] for a in ss))==81
    total=int(t.iloc[3,2]);totalha=float(t.iloc[3,3]);cnt=sum(a[5] for a in ss);area=sum(a[6] for a in ss)
    assert cnt==total
    assert abs(area-totalha)<1.0
    checks.append((year,total,cnt,totalha,area,round(area-totalha,3),len(ss)));d+=ss
df=pd.DataFrame(d,columns=['yil','plaka','il','bolge','ibbs3','yangin_sayisi','yanan_alan_ha','kaynak_adet','kaynak_ha'])
assert len(df)==972 and set(df.yil)==set(range(2014,2026))
df=df.sort_values(['yil','plaka'])
qa=pd.DataFrame(checks,columns=['yil','ogm_ulusal_adet','il_toplami_adet','ogm_ulusal_ha','il_toplami_ha','fark_ha','il_adedi'])
# Regions in historical cause tables are OGM administrative directorates; not provinces.
def causes(r,zero=True):
    def s(cols):return sum(num(r[i],zero) if not pd.isna(r[i]) else 0 for i in cols)
    return [s(range(1,8)),s(range(9,13)),s(range(14,17)),s([18]),s([19]),num(r[20],zero)]
C=[]
for f in sorted(R.glob('neden_obm_*.xlsx')):
    y=int(f.stem.split('_')[-1]);a=pd.read_excel(f,header=None)
    for _,r in a.iloc[4:].iterrows():
        if pd.isna(r[20]) or pd.isna(r[0]):continue
        try: v=causes(r)
        except (ValueError,TypeError):continue
        ad=str(r[0]).strip()
        if not isinstance(r[20],(int,float,np.number)) and str(r[20]).strip() not in ['-','_','*']:continue
        if not all(np.isfinite(v)):continue
        assert abs(sum(v[:-1])-v[-1])<.01,(f,ad,v)
        C.append((y,ad,*map(int,v)))
c=pd.DataFrame(C,columns=['yil','orman_bolge_mudurlugu','ihmal','kasit','kaza','bilinmeyen','dogal','toplam'])
cntcols=['ihmal','kasit','kaza','bilinmeyen','dogal']
ct=c[c.orman_bolge_mudurlugu.str.contains('Toplam',case=False)].copy();assert len(ct)==12
assert (ct.set_index('yil').toplam==qa.set_index('yil').ogm_ulusal_adet).all()
# 2025 area by grouped cause; administrative, not province.
AA=[]
for _,r in pd.read_excel(R/'neden_alan_2025.xlsx',header=None).iloc[5:].iterrows():
    if pd.isna(r[0]) or pd.isna(r[20]):continue
    try:v=causes(r)
    except:continue
    if all(np.isfinite(v)):AA.append((2025,str(r[0]).strip(),*v))
ca=pd.DataFrame(AA,columns=c.columns)
# Latest national long-term series; in 2022/2024 some category counts revised relative to originally published OBM tables.
N=[]
for _,r in pd.read_excel(R/'ulusal_1988_2025.xls',header=None).iterrows():
    if not isinstance(r[0],(int,float,np.number)) or pd.isna(r[0]) or not 1988<=r[0]<=2025:continue
    N.append((int(r[0]),num(r[3]),num(r[1]),num(r[5]),num(r[6]),num(r[8]),num(r[9]),num(r[11]),num(r[12]),num(r[14]),num(r[15])))
national=pd.DataFrame(N,columns=['yil','yangin_sayisi','yanan_alan_ha','kasit_adet','kasit_ha','ihmal_kaza_adet','ihmal_kaza_ha','dogal_adet','dogal_ha','bilinmeyen_adet','bilinmeyen_ha'])
assert len(national)==38
# Model: DIRECT 2-year forecast. No 2026 actuals; train only targets already known at each origin.
# 2021–2024 model-selection rolling origins, 2025 untouched final comparison.
features=['plaka','fire_t','fire_lag1','fire_lag2','fire_mean3','fire_mean5','area_t_log','area_mean3_log','area_mean5_log','year']
A=[]
for pl,g in df.groupby('plaka'):
    g=g.set_index('yil')
    for origin in range(2016,2026):
        hist=g.loc[:origin]; fs=hist.yangin_sayisi; aa=hist.yanan_alan_ha
        target=origin+2
        A.append({'plaka':pl,'il':g.iloc[0].il,'bolge':g.iloc[0].bolge,'origin':origin,'target':target,'year':origin,
            'fire_t':fs.iloc[-1],'fire_lag1':fs.iloc[-2],'fire_lag2':fs.iloc[-3],'fire_mean3':fs.tail(3).mean(),'fire_mean5':fs.tail(5).mean(),
            'area_t_log':np.log1p(aa.iloc[-1]),'area_mean3_log':np.log1p(aa.tail(3)).mean(),'area_mean5_log':np.log1p(aa.tail(5)).mean(),
            'area_mean5':aa.tail(5).mean(),'area_median5':aa.tail(5).median(),
            'count':g.loc[target,'yangin_sayisi'] if target in g.index else np.nan,'area':g.loc[target,'yanan_alan_ha'] if target in g.index else np.nan})
a=pd.DataFrame(A)
models=['Son yıl','Son 3 yıl ort.','Random Forest','Gradient Boosting','XGBoost']
def estimator(name):
    if name=='Random Forest':return RandomForestRegressor(n_estimators=250,max_depth=7,min_samples_leaf=4,random_state=42,n_jobs=2)
    if name=='Gradient Boosting':return GradientBoostingRegressor(n_estimators=100,max_depth=2,learning_rate=.05,min_samples_leaf=4,random_state=42,loss='huber')
    if name=='XGBoost':return XGBRegressor(n_estimators=160,max_depth=3,learning_rate=.045,subsample=.9,colsample_bytree=.9,random_state=42,n_jobs=2,objective='reg:squarederror')
def predict(name,train,test,target):
    if name=='Son yıl':return test.fire_t.to_numpy() if target=='count' else np.expm1(test.area_t_log.to_numpy())
    if name=='Son 3 yıl ort.':return test.fire_mean3.to_numpy() if target=='count' else test.area_mean5.to_numpy()
    model=estimator(name)
    if target=='area':
      # Area is extremely skewed; fit log1p for a typical conditional scenario, not an expected total.
      model.fit(train[features],np.log1p(train[target]));return np.maximum(0,np.expm1(model.predict(test[features])))
    model.fit(train[features],train[target]);return np.maximum(0,model.predict(test[features]))
M=[]; PP=[]
for yy in range(2021,2026):
    origin=yy-2;train=a[(a.target<=origin)&a['count'].notna()];test=a[a.target==yy]
    for model in models:
        for target in ['count','area']:
            if target=='area' and model=='Son 3 yıl ort.':name='Son 5 yıl ort.'
            else:name=model
            pred=predict(model,train,test,target);act=test[target].to_numpy()
            M.append((yy,origin,target,name,mean_absolute_error(act,pred),np.sqrt(mean_squared_error(act,pred)),r2_score(act,pred),sum(act),sum(pred)))
            for pl,v,p in zip(test.plaka,act,pred):PP.append((yy,origin,pl,target,name,v,p))
m=pd.DataFrame(M,columns=['hedef_yil','tahmin_orijini','hedef','model','MAE','RMSE','R2','gercek_toplam','tahmin_toplam'])
pp=pd.DataFrame(PP,columns=['hedef_yil','tahmin_orijini','plaka','hedef','model','gercek','tahmin'])
val=m[m.hedef_yil<=2024].groupby(['hedef','model'])[['MAE','RMSE','R2']].mean().reset_index()
best={k:g.sort_values('MAE').iloc[0].model for k,g in val.groupby('hedef')};print('best',best)
test=m[m.hedef_yil==2025].copy()
future=a[a.target==2027].copy();train=a[a.target<=2025].copy()
F=future[['plaka','il','bolge']].reset_index(drop=True)
for target in ['count','area']:
    for model in models:
        name='Son 5 yıl ort.' if target=='area' and model=='Son 3 yıl ort.' else model
        F[f'{target}_{name}']=predict(model,train,future,target)
    F[f'{target}_secili']=F[f'{target}_{best[target]}']
    err=pp[(pp.hedef==target)&(pp.model==best[target])].copy()
    err['residual']=err.gercek-err.tahmin
    low,hi=np.quantile(err.residual,[.1,.9])
    F[f'{target}_senaryo_alt']=np.maximum(0,F[f'{target}_secili']+low)
    F[f'{target}_senaryo_ust']=np.maximum(F[f'{target}_secili'],F[f'{target}_secili']+hi)
    print(target,best[target],val[(val.hedef==target)&(val.model==best[target])].to_string(index=False),test[(test.hedef==target)&(test.model==best[target])].to_string(index=False), 'total 2027',F[f'{target}_secili'].sum())
F=F.merge(df[df.yil==2025][['plaka','yangin_sayisi','yanan_alan_ha']].rename(columns={'yangin_sayisi':'2025_yangin','yanan_alan_ha':'2025_ha'}),on='plaka')
F=F.sort_values('count_secili',ascending=False)
# historical summary
prov=df.groupby(['plaka','il','bolge'])[['yangin_sayisi','yanan_alan_ha']].sum().reset_index()
region=df.groupby('bolge')[['yangin_sayisi','yanan_alan_ha']].sum().reset_index()
annual=df.groupby('yil')[['yangin_sayisi','yanan_alan_ha']].sum().reset_index()
# Produce public national cause scenario by applying historical 2023–2025 proportions; no province allocations.
causes3=ct[ct.yil>=2023][cntcols].sum()
scenario=pd.DataFrame({'neden':causes3.index,'2023_2025_adet':causes3.values,'tarihsel_pay':causes3.values/causes3.sum()})
scenario['2027_kosullu_sayi']=scenario.tarihsel_pay*F.count_secili.sum()
for name,data,where in [('il_2014_2025',df,V),('kaynak_kontrol',qa,V),('obm_neden_2014_2025',c,V),('ulusal_neden_yil',ct,V),('obm_neden_alan_2025',ca,V),('ulusal_1988_2025',national,V),('81_il_gecmis',prov,S),('7_bolge_gecmis',region,S),('yillik_gecmis',annual,S),('model_karsilastirma_dogrulama',val,S),('2025_test',test,S),('tum_model_testler',m,S),('geriye_donuk_tahmin_hatalari',pp,S),('2027_81_il_tahmin',F,S),('2027_ulusal_neden_senaryosu',scenario,S)]:data.to_csv(where/(name+'.csv'),index=False,encoding='utf-8-sig')
(P/'model_secimi.json').write_text(json.dumps(best,ensure_ascii=False,indent=2))
print('coverage',len(df),df.plaka.nunique(),df.yil.nunique(),'count',df.yangin_sayisi.sum(),'ha',df.yanan_alan_ha.sum())
print(F[['il','count_secili','area_secili','2025_yangin','2025_ha']].head(10).to_string(index=False));print(scenario)
