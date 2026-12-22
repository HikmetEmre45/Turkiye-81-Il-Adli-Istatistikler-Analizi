from pathlib import Path
import csv,re,json,os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
P=Path(__file__).resolve().parent; V=P/'veri'; G=P/'grafikler'; V.mkdir(exist_ok=True); G.mkdir(exist_ok=True)
regions={'Marmara':[22,39,59,34,41,54,77,16,11,10,17],'Ege':[35,45,9,48,20,64,43,3],'Akdeniz':[7,32,15,33,1,80,46,31],'İç Anadolu':[6,26,42,70,71,40,50,68,51,38,66,58,18],'Karadeniz':[14,81,67,74,78,37,57,55,5,19,60,52,28,29,61,53,8,69],'Doğu Anadolu':[24,25,36,75,76,4,62,12,49,13,65,30,23,44],'Güneydoğu Anadolu':[27,79,2,63,21,47,72,56,73]}
reg={p:r for r,ps in regions.items() for p in ps}
D=[]; names={}; types={}
for f in sorted((P/'ham_veri').glob('TUIK*.csv')):
    rows=list(csv.reader(f.open(encoding='utf-8-sig'),delimiter='|'))
    geo=[(i,m[1],int(m[2])) for i,x in enumerate(rows[1]) if (m:=re.fullmatch(r'(.+)-(\d+)',x))]
    for row in rows[4:]:
        if not row[2].isdigit(): continue
        if row[1]: 
            ma=re.fullmatch(r'Suç türü:(\d+)\. \((.*)\) ve Cinsiyet:(.*)',row[1]); code=int(ma[1]); typ=' '.join(ma[2].split()); sex=ma[3]; types[code]=typ
        for i,name,pl in geo:
            names[pl]=name
            val=row[i].strip()
            D.append((int(row[2]),pl,code,sex,int(float(val)) if val else None,'Yayımlanan sayı' if val else 'Kaynak hücresi boş'))
raw=pd.DataFrame(D,columns=['yil','plaka','suc_kodu','cinsiyet','hukumlu_giris_kaydi','veri_durumu'])
assert not raw.duplicated(['yil','plaka','suc_kodu','cinsiyet']).any()
assert set(raw.yil)==set(range(2007,2021))
assert set(names)-{98}==set(range(1,82))
assert len(types)==27
# Tam panel, kaynağın boş hücresini ve tamamen yayınlanmamış kombinasyonu ayır.
idx=pd.MultiIndex.from_product([range(2007,2021),range(1,82),sorted(types),['Erkek','Kadın']],names=['yil','plaka','suc_kodu','cinsiyet'])
df=raw[raw.plaka!=98].set_index(list(idx.names)).reindex(idx).reset_index()
df['veri_durumu']=df.veri_durumu.fillna('Kombinasyon yayımlanmamış')
df['hukumlu_giris_kaydi']=df.hukumlu_giris_kaydi.astype('Int64')
df['il']=df.plaka.map(names); df['bolge']=df.plaka.map(reg);df['suc_turu']=df.suc_kodu.map(types)
df=df[['yil','plaka','il','bolge','suc_kodu','suc_turu','cinsiyet','hukumlu_giris_kaydi','veri_durumu']]
K='hukumlu_giris_kaydi'
def sumgroup(cols,d=df):
    return d.groupby(cols,dropna=False)[K].sum(min_count=1).reset_index()
annual=sumgroup(['yil']); gender=sumgroup(['yil','cinsiyet']); crime=sumgroup(['suc_kodu','suc_turu']).sort_values(K,ascending=False)
prov=sumgroup(['bolge','plaka','il']).sort_values(K,ascending=False);prov['turkiye_sira']=range(1,82);prov['bolge_sira']=prov.groupby('bolge')[K].rank(ascending=False,method='min').astype(int)
region=sumgroup(['bolge']).sort_values(K,ascending=False)
provyear=sumgroup(['yil','bolge','plaka','il'])
crimeyear=sumgroup(['yil','suc_kodu','suc_turu','cinsiyet'])
cover=df.groupby(['yil','veri_durumu']).size().unstack(fill_value=0).reset_index()
foreign=raw.loc[raw.plaka==98].copy();foreign['suc_turu']=foreign.suc_kodu.map(types);foreign['il']='Yabancı Ülke';foreign[K]=foreign[K].astype('Int64')
nat=pd.read_csv(P/'ham_veri/Adalet_2025_ulusal_suc.csv'); single=pd.read_csv(P/'ham_veri/Adalet_2016_2025_tekil.csv')
assert nat.toplam.sum()==657296 and nat.erkek.sum()==622424 and nat.kadin.sum()==34872 and (nat.toplam==nat.erkek+nat.kadin).all()
assert (single.toplam==single.erkek+single.kadin+single.bilinmeyen_cinsiyet).all()
official=pd.DataFrame({'yil':[2016,2017,2018,2019,2020],'resmi_tuik_ulusal':[187730,215761,266889,281605,258401]})
qa=official.merge(annual,on='yil').merge(sumgroup(['yil'],foreign).rename(columns={K:'yabanci_ulke'}),on='yil',how='left')
qa['fark']=qa.resmi_tuik_ulusal-qa[K]-qa.yabanci_ulke.fillna(0)
qa['il_toplam_yuzde']=100*qa[K]/qa.resmi_tuik_ulusal
tables={'81_il_2007_2020':df,'yillik':annual,'cinsiyet_yil':gender,'suc_turu':crime,'81_il_siralama':prov,'7_bolge':region,'il_yil':provyear,'suc_cinsiyet_yil':crimeyear,'veri_kapsami':cover,'yabanci_ulke':foreign,'resmi_toplam_kontrol':qa,'2025_ulusal_suc':nat,'2016_25_ulusal_tekil':single}
for n,d in tables.items():d.to_csv(V/(n+'.csv'),index=False,encoding='utf-8-sig')
fmt=lambda x:f'{int(x):,}'.replace(',','.')
BLUE='#235CA6'; RED='#C9434F'; NAVY='#132B43'; GRAY='#64768A'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.labelcolor':GRAY,'xtick.color':GRAY,'ytick.color':NAVY,'figure.facecolor':'white','axes.facecolor':'white'})
def save(fig,n): 
    fig.savefig(G/(n+'.png'),dpi=150,bbox_inches='tight',pad_inches=.18);plt.close(fig)
def bars(d,col,label,n,color=BLUE):
    q=d.dropna(subset=[col]).sort_values(col,ascending=True)
    fig,ax=plt.subplots(figsize=(10,max(3.2,len(q)*.34)))
    ax.barh(q[label],q[col].astype(float),color=color,zorder=3);mx=q[col].max()
    ax.set_xlim(0,mx*1.23);ax.grid(axis='x',alpha=.2);ax.tick_params(length=0)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda x,p:fmt(x)))
    for j,val in enumerate(q[col]): ax.text(val+mx*.012,j,fmt(val),va='center',fontweight='bold',fontsize=9,color=NAVY)
    ax.set_xlabel('Yayımlanmış kayıtların toplamı');save(fig,n)
bars(prov.head(15),K,'il','01_iller')
bars(region,K,'bolge','02_bolgeler')
for i,(r,q) in enumerate(prov.groupby('bolge'),1):bars(q,K,'il',f'bolge_{i}')
bars(crime.assign(etiket=crime.suc_turu.str.replace('Uyuşturucu Veya Uyarıcı Madde','Uyuşturucu',regex=False)).head(12),K,'etiket','03_suclar',RED)
fig,ax=plt.subplots(figsize=(10,4));ax.plot(annual.yil,annual[K],marker='o',lw=2.8,color=BLUE);ax.fill_between(annual.yil.to_numpy(),annual[K].astype(float).to_numpy(),alpha=.13,color=BLUE);ax.set_xticks(annual.yil);ax.tick_params(axis='x',rotation=45);ax.grid(axis='y',alpha=.2);ax.yaxis.set_major_formatter(FuncFormatter(lambda x,p:fmt(x)));ax.set_ylabel('Giriş kaydı');save(fig,'04_yillar')
g=gender.pivot(index='yil',columns='cinsiyet',values=K).astype(float);fig,axs=plt.subplots(1,2,figsize=(10,3.6),sharex=True)
for ax,s,c in zip(axs,['Erkek','Kadın'],[BLUE,RED]):
    ax.plot(g.index,g[s],marker='o',color=c,lw=2.5);ax.grid(axis='y',alpha=.2);ax.set_title(s);ax.yaxis.set_major_formatter(FuncFormatter(lambda x,p:fmt(x)));ax.set_xticks([2007,2010,2015,2020])
save(fig,'05_cinsiyet')
bars(nat.sort_values('toplam',ascending=False).head(10),'toplam','suc_turu','06_2025_suclar')
fig,ax=plt.subplots(figsize=(10,3.8));ax.plot(single.yil,single.toplam,marker='o',lw=2.7,color=RED);ax.grid(axis='y',alpha=.22);ax.yaxis.set_major_formatter(FuncFormatter(lambda x,p:fmt(x)));ax.set_xticks(single.yil);ax.set_ylabel('Tekil hükümlü');save(fig,'07_tekil')
# Workbook with data and readable summary.
X=P/'Turkiye_81_Il_Adli_Istatistikler.xlsx'
with pd.ExcelWriter(X,engine='xlsxwriter') as w:
    notes=pd.DataFrame({'Konu':['Ölçüm','Kapsam','Eksik değer','Toplamlar','2025 ek tablo','Kaynak TÜİK','Kaynak Bakanlık','Kullanım'],'Açıklama':['Hükümlü statüsünde ceza infaz kurumuna giriş kayıtları (işlenen suçun ili); tüm polis suç kayıtları değildir.','2007–2020, 81 il, iki cinsiyet, dönem boyunca görülen 27 suç kodu.','Boş hücre veya yayımlanmamış kombinasyon sıfır olarak doldurulmadı.','Özetler mevcut sayıları toplar, dolayısıyla yayımlanmış hücre toplamıdır. Yabancı ülkeler ayrı.','2016–2025 tekil kişi ve 2025 tüm suç kayıtları ülke toplamıdır; eski seriyle birleştirilmez.','https://biruni.tuik.gov.tr/medas/?kn=90&locale=tr','https://adlisicil.adalet.gov.tr/Home/SayfaDetay/ceza-infaz-kurumu-istatistikleri-2025-haber-bulteni-yayimlandi04052026091434','Bağımsız öğrenci çalışması; kişisel risk, suç tahmini veya operasyon hedefleme amacı taşımaz.']})
    for n,d in {'OKU':notes,**tables}.items():
        d.to_excel(w,sheet_name=n,index=False)
        sh=w.sheets[n];sh.freeze_panes(1,0);sh.autofilter(0,0,len(d),len(d.columns)-1)
        header=w.book.add_format({'bold':True,'bg_color':NAVY,'font_color':'white','text_wrap':True})
        for i,c in enumerate(d.columns):
            sh.write(0,i,c,header)
            mx=max(len(c),int(d[c].astype(str).str.len().quantile(.98)) if len(d) else len(c))
            sh.set_column(i,i,min(95,max(13,mx+3)))
        if n=='OKU':sh.set_column(1,1,100,w.book.add_format({'text_wrap':True}));sh.set_default_row(45)
    sh=w.sheets['yillik'];chart=w.book.add_chart({'type':'line'});chart.add_series({'name':'81 il', 'categories':['yillik',1,0,len(annual),0],'values':['yillik',1,1,len(annual),1],'line':{'color':BLUE,'width':2.5}});chart.set_title({'name':'Yayınlanan giriş kayıtları'});sh.insert_chart('D2',chart)
# Presentation: neutral academic format.
prs=Presentation();prs.slide_width=Inches(13.333);prs.slide_height=Inches(7.5)
def col(hex):return RGBColor.from_string(hex.lstrip('#'))
def box(sl,x,y,w,h,fill):
    s=sl.shapes.add_shape(MSO_SHAPE.RECTANGLE,Inches(x),Inches(y),Inches(w),Inches(h));s.fill.solid();s.fill.fore_color.rgb=col(fill);s.line.fill.background();return s
def tx(sl,x,y,w,h,t,size=20,color=NAVY,bold=False):
    sh=sl.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h));tf=sh.text_frame;tf.word_wrap=True;tf.margin_left=Pt(0);tf.margin_right=Pt(0)
    p=tf.paragraphs[0];p.text=t;p.font.name='Aptos';p.font.size=Pt(size);p.font.bold=bold;p.font.color.rgb=col(color);return sh
def slide(title,sub='TÜİK MEDAS • 81 il / 2007–2020'):
    s=prs.slides.add_slide(prs.slide_layouts[6]);box(s,0,0,13.333,.16,BLUE);box(s,11.8,0,1.533,.16,RED);tx(s,.55,.36,12.2,.69,title,29,NAVY,True);tx(s,.57,1.15,12,.34,sub,12,GRAY);box(s,.54,7.09,12.23,.02,'#CBD5E1');tx(s,.58,7.13,11,.25,'Hikmet Emre Gültekin • Bağımsız öğrenci çalışması',10,GRAY);tx(s,12.05,7.13,.65,.25,str(len(prs.slides)).zfill(2),10,GRAY);return s
def plot_slide(title,graph,caption='',sub='TÜİK MEDAS • 81 il / 2007–2020'):
    from PIL import Image
    s=slide(title,sub);p=G/(graph+'.png');im=Image.open(p);w,h=im.size
    maxw,maxh=11.8,4.8; scale=min(maxw/w,maxh/h); W,H=w*scale,h*scale
    s.shapes.add_picture(str(p),Inches((13.333-W)/2),Inches(1.65+(4.8-H)/2),width=Inches(W),height=Inches(H))
    tx(s,.6,6.53,12.1,.47,caption,13,GRAY)
def textslide(title,lines,sub=''):
    s=slide(title,sub or 'Veri kapsamı ve yorumlama')
    for i,(heading,body) in enumerate(lines):
        y=1.75+i*1.22;box(s,.58,y,.07,.86,BLUE if i%2==0 else RED);tx(s,.82,y,11.7,.35,heading,19,NAVY,True);tx(s,.85,y+.38,11.5,.68,body,15,GRAY)
    return s
s=prs.slides.add_slide(prs.slide_layouts[6]);box(s,0,0,13.333,7.5,NAVY);box(s,.65,.85,.16,4.62,RED);tx(s,1.02,1.02,11.3,1.8,'TÜRKİYE\nADLİ İSTATİSTİKLERİ',43,'#FFFFFF',True);tx(s,1.04,3.13,11,1.1,'81 il • 7 bölge • 14 yıl • 27 yayımlanmış suç kategorisi',23,'#CAD9E8');tx(s,1.04,4.35,11,.8,'Ceza infaz kurumuna giriş kayıtlarının tarihsel analizi',20,'#FFFFFF');tx(s,1.04,6.62,11,.48,'Hikmet Emre Gültekin  |  Büyük Veri Analistliği',15,'#CAD9E8')
textslide('Veri kapsamı ve kaynaklar',[('81 il, 14 yıl','2007–2020 MEDAS O31103; suçun işlendiği il, suç türü ve cinsiyet.'),('Kayıt tanımı','Giriş kaydı; aynı kişi birden fazla kez kaydedilebilir. Birden fazla suçta eski seri en ağır cezayı esas alır.'),('Eksik değerler','Boş hücre ve yayımlanmamış kombinasyon ayrı tutuldu. Sayı uydurulmadı.'),('Güncel bağlam','2016–2025 ulusal tekil kişi sayısı ve 2025 suç kayıtları ayrı seri; il dağılımı değildir.')])
plot_slide('Yıllık değişim','04_yillar','Toplamlar yalnızca 81 ildeki yayımlanmış hücrelerden oluşur.')
plot_slide('İllere göre toplam kayıtlar','01_iller','En yüksek 15 il gösterilmiştir; Excel’de 81 ilin tamamı var.')
plot_slide('7 coğrafi bölge','02_bolgeler','İller il merkezinin coğrafi bölgesine atanmıştır. Nüfusla düzeltilmemiş toplamlar.')
for i,(r,q) in enumerate(prov.groupby('bolge'),1):plot_slide(r+' bölgesi • bütün iller',f'bolge_{i}', 'Kayıt adedi nüfusa göre oran veya gelecekteki suç riski değildir.')
plot_slide('Suç türlerine göre toplam','03_suclar','İlk 12 kategori; 27 kodun tamamı Excel ve CSV içinde.')
plot_slide('Cinsiyete göre yıllık dağılım','05_cinsiyet','Grafikler betimleyici istatistiktir; bireysel davranış veya risk çıkarımı yapılmaz.')
plot_slide('2025: ülke genelinde suç kayıtları','06_2025_suclar','657.296 suç kaydı; 308.665 tekil hükümlü. Eski seriden farklı ölçüm.', 'Adalet Bakanlığı • Ceza İnfaz Kurumu İstatistikleri, 2025')
plot_slide('2016–2025: ülke genelinde tekil giriş','07_tekil','Bir yıl içinde birden fazla giren hükümlü yalnızca bir kez sayılır.', 'Adalet Bakanlığı • Ceza İnfaz Kurumu İstatistikleri, 2025')
textslide('Değerlendirme ve kamu yararı',[('Ölçümü doğru yorumlamak','Mahkûmiyet ve infaz süreçleri işlenen bütün suçları temsil etmez; il ve cinsiyet oranları risk skoru değildir.'),('Veri kalitesi','Güncel, standardize, toplulaştırılmış olay ve dosya istatistiklerini ayrı yayımlamak; boş alanların nedenlerini açıklamak.'),('Önleme ve destek','Kamuya açık farkındalık, mağdur destek hizmetleri ve rehabilitasyon çalışmalarının sonuçlarını anonim düzeyde değerlendirmek.'),('Sonuç','Bu çalışma tarihsel kayıtların dağılımını gösterir; suç tahmini ve güncel operasyon planı olarak kullanılmamalıdır.')])
textslide('Kaynaklar ve yeniden üretilebilirlik',[('TÜİK MEDAS','biruni.tuik.gov.tr/medas/?kn=90&locale=tr • Ceza İnfaz Kurumu İstatistikleri'),('TÜİK 2020 bülteni','veriportali.tuik.gov.tr/tr/press/37202/metadata'),('Adalet Bakanlığı 2025 bülteni','adlisicil.adalet.gov.tr • Ceza İnfaz Kurumu İstatistikleri 2025, s. 8 ve 10.'),('Proje içeriği','Orijinal iki MEDAS CSV, ayrı ulusal tablolar, temiz CSV, Excel, Python kodu ve grafikler.')])
prs.save(P/'Turkiye_81_Il_Adli_Istatistikler_Sunumu.pptx')
print('rows',len(df),'non_null',df[K].notna().sum(),'total',df[K].sum(),'provinces',df.il.nunique(),'types',df.suc_kodu.nunique());print(qa.to_string(index=False));print(prov.head(5).to_string(index=False));print('gender',df.groupby('cinsiyet')[K].sum().to_dict());print('slides',len(prs.slides))
