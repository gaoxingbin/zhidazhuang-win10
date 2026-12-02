"""Real-data plots with visible zero, initial-capital and 50% reference lines."""
from display_rounding import whole
from decimal import Decimal
import click_readout
def draw(canvas,points,title,initial=None,rate=False,comparison=None,reference_label='初始资金'):
    canvas.delete('all');width=max(240,canvas.winfo_width());height=max(180,canvas.winfo_height())
    references=[(0,'0轴','#293241',(),2)]
    if initial is not None:references.append((float(initial),reference_label+'：'+whole(initial)+'元','#b51d36',(8,4),2))
    if rate:references=[(50,'50%回归参考','#b51d36',(7,4),2)]
    if not points:
        click_readout.attach(canvas,[]);canvas.create_text(width/2,height/2,text='暂无有效记录');return
    all_points=points+list(comparison or [])
    xs=[p[0] for p in all_points];ys=[float(p[1]) for p in all_points]
    xmin,xmax=min(xs),max(xs);values=ys+[r[0] for r in references]
    low,high=min(values),max(values);span=max(1,high-low);low-=span*.08;high+=span*.14
    left,right,top,bottom=85,width-25,35,height-45
    def y(v):return top+(high-v)/(high-low)*(bottom-top)
    for value,label,color,dash,line_width in references:
        kind='initial' if label.startswith(reference_label) else 'rate_reference' if rate else 'zero'
        canvas.create_line(left,y(value),right,y(value),fill=color,dash=dash,width=line_width,tags=('baseline',kind))
        canvas.create_text(left+5,y(value)-9,text=label+('：0' if value==0 else ''),anchor='w',fill=color,font=('Microsoft YaHei',10,'bold'),tags=('baseline_label',kind))
    for number,(items,color,label) in enumerate([(points,'#1367b2','本局盈亏')]+([(comparison,'#c35713','历史累计盈亏')] if comparison is not None else [])):
        coords=[]
        for x,value in items:coords.extend((left+(x-xmin)/max(1,xmax-xmin)*(right-left),y(float(value))))
        if number==0:main_coords=coords
        if len(coords)>2:canvas.create_line(*coords,fill=color,width=2,tags=('series','series_'+str(number)))
        elif coords:canvas.create_oval(coords[0]-3,coords[1]-3,coords[0]+3,coords[1]+3,fill=color,tags=('series','series_'+str(number)))
        if comparison is not None:
            x=left+number*150;canvas.create_line(x,15,x+20,15,fill=color,width=2)
            canvas.create_text(x+24,15,text=label,anchor='w',fill=color,font=('Microsoft YaHei',9,'bold'))
    canvas.create_text(8,top,text=whole(high),anchor='w');canvas.create_text(8,bottom,text=whole(low),anchor='w')
    canvas.create_text(left,height-18,text=str(xmin));canvas.create_text(right,height-18,text=str(xmax));canvas.create_text(width/2,15,text=title,font=('Microsoft YaHei',11,'bold'))
    # B220: click a point to read 口号, value and win/loss (+ win, - loss).
    integral=all(Decimal(str(v))==Decimal(str(v)).to_integral_value() for _,v in points)
    places=0 if integral and initial is None and not rate else 2
    others={x:v for x,v in (comparison or [])}
    unit='局' if title.startswith('最近30局') else '口'
    readout=[]
    for (x,value),index in zip(points,range(0,len(main_coords),2)):
        lines=['第'+str(x)+unit]
        if rate:
            lines.append(title+'：'+format(Decimal(str(value)),'.2f')+'%')
        elif initial is not None:
            lines.append('总资金：'+click_readout.money(value))
            lines.append(click_readout.outcome(Decimal(str(value))-Decimal(str(initial))))
        else:
            lines.append(title+'：'+click_readout.signed(value,places))
        if x in others:lines.append('历史累计盈亏：'+click_readout.signed(others[x]))
        readout.append((main_coords[index],main_coords[index+1],lines))
    click_readout.attach(canvas,readout,(left,top,right,bottom))
