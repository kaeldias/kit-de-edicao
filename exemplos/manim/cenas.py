from manim import *

BG = '#101827'
GOLD = '#E8BD68'
LIGHT = '#E9EDF3'
BLUE = '#6EC5D9'
MUTED = '#AAB8CA'

def txt(s, size=27, color=LIGHT):
    return Text(s, font='Arial', font_size=size, color=color)

def heading(title, subtitle):
    a = txt(title, 39, GOLD).to_edge(UP, buff=.5)
    b = txt(subtitle, 19, MUTED).next_to(a, DOWN, buff=.14)
    return VGroup(a, b)

class Cronologia(Scene):
    def construct(self):
        self.camera.background_color = BG
        h = heading('Uma esperança em movimento', 'Daniel e Apocalipse • esquema temático')
        line = Line(LEFT*5.4, RIGHT*5.4, color=BLUE, stroke_width=4).shift(DOWN*.2)
        labels = [('Reinos', 'Dn 2 e 7'), ('Conflito', 'Dn 7 e 8'), ('Esperança', 'Ap 14'), ('Restauração', 'Ap 21–22')]
        nodes = VGroup()
        for i,(name,ref) in enumerate(labels):
            x = -4.8 + i*3.2
            dot = Dot([x,-.2,0], radius=.1, color=GOLD)
            top = txt(name,25).next_to(dot, UP, buff=.3)
            bottom = txt(ref,19,MUTED).next_to(dot, DOWN, buff=.3)
            nodes.add(VGroup(dot,top,bottom))
        self.play(FadeIn(h), Create(line)); self.play(LaggedStart(*[FadeIn(n, shift=UP*.2) for n in nodes], lag_ratio=.3)); self.wait(2)

class RotaMissionaria(Scene):
    def construct(self):
        self.camera.background_color = BG
        h=heading('Uma viagem, muitas conversas', 'Atos 13 • rota esquemática, não cartográfica')
        points=[(-5,0,'Antioquia'),(-2.7,-1.1,'Chipre'),(.1,.1,'Perge'),(2.6,1.1,'Antioquia\nda Pisídia'),(5,-.5,'Icônio')]
        groups=VGroup(); arrows=VGroup()
        for x,y,name in points:
            d=Dot([x,y,0],radius=.09,color=GOLD); label=txt(name,19).next_to(d,DOWN,buff=.18); groups.add(VGroup(d,label))
        for p,q in zip(points,points[1:]):
            arrows.add(Arrow([p[0],p[1],0],[q[0],q[1],0],buff=.15,color=BLUE,stroke_width=3,max_tip_length_to_length_ratio=.1))
        self.play(FadeIn(h)); self.play(LaggedStart(*[Create(a) for a in arrows],lag_ratio=.3), LaggedStart(*[FadeIn(g) for g in groups],lag_ratio=.25)); self.wait(2)

class Genealogia(Scene):
    def construct(self):
        self.camera.background_color=BG
        h=heading('Uma família na história', 'Rute 4:18–22 • recorte da genealogia')
        names=['Boaz','Obede','Jessé','Davi']; boxes=VGroup()
        for i,n in enumerate(names):
            box=RoundedRectangle(width=2.2,height=.85,corner_radius=.15,color=BLUE,fill_color='#1B3042',fill_opacity=1)
            label=txt(n,28).move_to(box); boxes.add(VGroup(box,label).move_to([(-4.5+i*3),0,0]))
        links=VGroup(*[Arrow(boxes[i].get_right(),boxes[i+1].get_left(),buff=.12,color=GOLD,stroke_width=3) for i in range(3)])
        self.play(FadeIn(h)); self.play(LaggedStart(*[FadeIn(b,shift=UP*.2) for b in boxes],lag_ratio=.25),Create(links)); self.wait(2)

class Santuario(Scene):
    def construct(self):
        self.camera.background_color=BG
        h=heading('O santuário em três espaços', 'Êxodo 25–27 • representação simplificada')
        names=['Pátio','Lugar Santo','Santíssimo']; widths=[4,3.2,2.8]; x=[-3.8,-.2,2.8]
        parts=VGroup()
        for n,w,px in zip(names,widths,x):
            r=Rectangle(width=w,height=2.5,color=BLUE,fill_color='#21364A',fill_opacity=.7).move_to([px,-.2,0])
            parts.add(VGroup(r,txt(n,23).move_to(r)))
        self.play(FadeIn(h)); self.play(LaggedStart(*[FadeIn(p) for p in parts],lag_ratio=.35)); self.wait(2)

class ExplicacaoTeologica(Scene):
    def construct(self):
        self.camera.background_color=BG
        h=heading('Graça que transforma', 'Efésios 2:8–10 • uma síntese visual')
        terms=['Deus oferece\na salvação','Recebemos\npela fé','Caminhamos\nem boas obras']
        blocks=VGroup()
        for i,t in enumerate(terms):
            r=RoundedRectangle(width=3.5,height=1.5,corner_radius=.2,color=BLUE,fill_color='#21364A',fill_opacity=1)
            blocks.add(VGroup(r,txt(t,23).move_to(r)).move_to([(i-1)*4.2,0,0]))
        links=VGroup(*[Arrow(blocks[i].get_right(),blocks[i+1].get_left(),buff=.12,color=GOLD) for i in range(2)])
        self.play(FadeIn(h)); self.play(LaggedStart(*[FadeIn(b,shift=UP*.2) for b in blocks],lag_ratio=.3),Create(links)); self.wait(2)

class GraficoAcademico(Scene):
    def construct(self):
        self.camera.background_color=BG
        h=heading('Participação ao longo do tempo', 'Dados fictícios • exemplo visual, não representa pesquisa')
        axes=Axes(x_range=[0,4,1], y_range=[0,100,25], x_length=8, y_length=3.6, axis_config={'color':MUTED,'include_numbers':False,'font_size':18}, tips=False).shift(DOWN*.7)
        vals=[35,52,61,78]; bars=VGroup()
        for i,v in enumerate(vals,1):
            bottom=axes.c2p(i,0); top=axes.c2p(i,v)
            bar=Rectangle(width=.7,height=top[1]-bottom[1],stroke_width=0,fill_color=BLUE,fill_opacity=.9).move_to((bottom+top)/2)
            bars.add(VGroup(bar,txt(str(v)+'%',19).next_to(bar,UP,buff=.1)))
        self.play(FadeIn(h),Create(axes)); self.play(LaggedStart(*[FadeIn(b,shift=UP*.25) for b in bars],lag_ratio=.2)); self.wait(2)
