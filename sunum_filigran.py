import numpy as np
from PIL import Image
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE_TYPE
from io import BytesIO
P=Path(__file__).resolve().parent;L=P/'logos'
src=P/'Turkiye_81_Il_Adli_Istatistikler_Sunumu.pptx'
prs=Presentation(src)
# Replace white plot paper with transparency, maintaining labels and antialiasing.
def transparent_plot(blob):
  im=Image.open(BytesIO(blob)).convert('RGB')
  ar=np.asarray(im,dtype=np.float32)/255
  mn=ar.min(axis=2)
  # Solve RGB = alpha*ink + (1-alpha)*white; keep saturated detail.
  alpha=1-mn
  ink=np.clip((ar-mn[:,:,None])/np.maximum(alpha[:,:,None],1e-8),0,1)
  out=np.dstack((ink,alpha))
  stream=BytesIO();Image.fromarray(np.round(out*255).astype(np.uint8),'RGBA').save(stream,format='PNG');stream.seek(0)
  return stream
def insert_watermark(sl,file,x,y,w,h,where):
  im=Image.open(file);scale=min(w/im.width,h/im.height)
  ww,hh=im.width*scale,im.height*scale
  sh=sl.shapes.add_picture(str(file),Inches(x+(w-ww)/2),Inches(y+(h-hh)/2),width=Inches(ww),height=Inches(hh))
  el=sh._element;tree=sl.shapes._spTree;tree.remove(el);tree.insert(where,el)
def note(sl,x,y,w,h,text,size,color):
  sh=sl.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h))
  tf=sh.text_frame;tf.word_wrap=True;tf.margin_left=Pt(0);tf.margin_right=Pt(0)
  p=tf.paragraphs[0];p.text=text;p.font.name='Aptos';p.font.size=Pt(size);p.font.color.rgb=RGBColor.from_string(color)
for i,sl in enumerate(prs.slides):
  if i==0:
    insert_watermark(sl,L/'adalet_kapak.png',8.35,.6,4.35,4.35,3)
    insert_watermark(sl,L/'cte_kapak.png',9.1,3.85,3.6,3.3,4)
    note(sl,1.04,7.06,11.1,.28,'Bağımsız öğrenci çalışması • Resmî kurum sunumu değildir',11,'CAD9E8')
  else:
    for sh in list(sl.shapes):
      if sh.shape_type==MSO_SHAPE_TYPE.PICTURE:
        # Swap old image relationship directly; preserve original shape and positioning.
        imgpart,rid=sl.part.get_or_add_image_part(transparent_plot(sh.image.blob))
        from pptx.oxml.ns import qn
        sh._element.blipFill.blip.set(qn('r:embed'),rid)
    insert_watermark(sl,L/'adalet_filigran.png',.3,1.7,4.1,4.1,2)
    insert_watermark(sl,L/'cte_filigran.png',9.1,1.8,3.9,4.2,3)
    for sh in sl.shapes:
      if sh.has_text_frame and 'Bağımsız öğrenci çalışması' in sh.text:
        for p in sh.text_frame.paragraphs:
          for run in p.runs:
            if 'Bağımsız öğrenci çalışması' in run.text:
              run.text=run.text+' • Resmî kurum sunumu değildir'
out=P/'Turkiye_81_Il_Adli_Istatistikler_Logolu_Sunum.pptx'
prs.save(out)
check=Presentation(out);assert len(check.slides)==18
for idx,s in enumerate(check.slides):
  pics=[x for x in s.shapes if x.shape_type==MSO_SHAPE_TYPE.PICTURE]
  assert len(pics)>=2,idx
  assert all(x.image.blob for x in pics)
print(out,out.stat().st_size)
