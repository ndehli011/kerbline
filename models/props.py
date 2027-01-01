# Smaller items: rally lamps and mud flaps, board frames, signs, the showroom stand, a light city block for phones. Run: python3 models/props.py
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import kit; from kit import *
STEEL,DARK,RED,WHITE,STONE='#8b8f94','#22262e','#c8143f','#f2f2ee','#ffffff'
kit.SLOTS+=[STEEL,DARK,RED,WHITE,STONE]
OUT={}
def done(n,**k): print(n); OUT[n]=bake(**k)
# one rally lamp: a dished shell, ribbed glass in a bright ring, a stone guard and its foot
reset(); lathe([(-.1,.03),(-.095,.05),(-.06,.085),(-.02,.103),(.03,.11),(.045,.108)],(0,0,0),'z','black',28); lathe([(.03,.112),(.052,.112),(.056,.104),(.05,.096),(.03,.096)],(0,0,0),'z','alloy',28); lathe([(.03,.096),(.046,.09),(.054,.06),(.057,.02)],(0,0,0),'z','head',28)
for a in (-.05,0,.05): tube([(a,-math.sqrt(.0108-a*a),.062),(a,math.sqrt(.0108-a*a),.062)],.0035,'black',5,1,0)
for k in (1,-1): tube([(k*.118,.02,-.01),(k*.12,-.05,-.02),(k*.07,-.115,-.03)],.009,'alloy',6,.6)
box(.16,.014,.06,0,-.118,-.03,'alloy',.005); done('spot',reach=.2)
reset(); tube([(-.62,0,.02),(-.5,0,0),(.5,0,0),(.62,0,.02)],.016,'alloy',10)
for k in (1,-1): tube([(k*.36,0,0),(k*.38,-.06,-.12)],.011,'alloy',8,1,0)
done('lampbar',reach=.2)
reset(); P=[];F=[]
for j in range(9):
    for i in range(7): x=(i/6-.5)*.27; y=-j/8*.27; P.append((x*(1-.1*j/8),y,-.05*(j/8)**2+.012*math.cos(x*9)))
for j in range(8):
    for i in range(6): a=j*7+i; F.append((a,a+1,a+8,a+7))
o=obj(P,F,'stripe'); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.01; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='s')
box(.25,.03,.016,0,-.012,.016,'black',.006)
for x in (-.09,0,.09): lathe([(0,.008),(.006,.007)],(x,-.012,.024),'z','alloy',8)
done('flap',reach=.15)
# board frames: the picture goes inside
def frame(n,w,h,d=.1,ribs=0,legs=0,foot=0):
    reset(); t=.07
    for y in (h/2,-h/2): box(w+t*2,t,d,0,y+math.copysign(t/2,y),0,STEEL,.014)
    for x in (w/2,-w/2): box(t,h,d,x+math.copysign(t/2,x),0,0,STEEL,.014)
    for i in range(ribs): x=w*((i+1)/(ribs+1)-.5); box(.05,h,.03,x,0,0,DARK,.008)
    for x in ([-w*.36,w*.36] if legs else []):
        box(.06,legs,.06,x,-h/2-legs/2,0,STEEL,.012); box(.24,.05,.24,x,-h/2-legs+.02,0,DARK,.012); tube([(x,-h/2-.1,0),(x,-h/2-legs+.04,-foot)],.018,STEEL,6,1,0)
    done(n,reach=.3)
frame('adframe',8,2,.12,0); frame('cornerframe',4,1,.1,0); frame('brakeframe',1.15,1.15,.07,0,.95,.5)
# sign pole, one metre tall, pulled to length
reset(); lathe([(0,.1),(.02,.1),(.03,.05),(1,.045)],(0,0,0),'y',STEEL,14); done('pole',reach=.2)
# speed trap: a lattice post and a truss one metre wide, repeated to fit
reset()
for x in (-.15,.15):
    for z in (-.15,.15): box(.06,6.2,.06,x,3.1,z,DARK,.01)
for i in range(10):
    y=.35+i*.6
    for (a,b) in (((-.15,-.15),(.15,-.15)),((.15,-.15),(.15,.15)),((.15,.15),(-.15,.15)),((-.15,.15),(-.15,-.15))): tube([(a[0],y,a[1]),(b[0],y+.5 if i%2 else y-.1+.1,b[1])],.016,STEEL,5,1,0)
box(.7,.16,.7,0,.08,0,STONE,.03); box(.4,.3,.34,0,5.3,.32,RED,.04); lathe([(0,.07),(.1,.07),(.11,.05)],(0,5.3,-.3),'z',DARK,16); done('trappost')
reset()
for y in (-.4,.4):
    for z in (-.16,.16): box(1,.06,.06,0,y,z,DARK,0)
for z in (-.16,.16): tube([(-.5,-.4,z),(0,.4,z),(.5,-.4,z)],.018,STEEL,5,1,0)
done('trapbar')
# showroom stand: two steps with a groove for the light, a brushed top with rings
reset(); lathe([(0,3.95),(.03,3.95),(.045,3.93),(.05,3.66),(.06,3.64)],(0,0,0),'y','black',112); lathe([(.05,3.62),(.055,3.62),(.06,3.56),(.1,3.55)],(0,0,0),'y','stripe',112); lathe([(.095,3.56),(.12,3.56),(.136,3.545),(.14,3.52),(.14,3.1),(.1365,3.09),(.1365,3.07),(.14,3.06),(.14,1.7),(.1365,1.69),(.1365,1.67),(.14,1.66),(.14,.1)],(0,0,0),'y','alloy',112); done('podium',angle=30,reach=.2)
# a lighter tower for phones: setback, plant room and parapet in a hundred or so triangles, one unit in size
reset(); box(.96,.8,.96,0,.4,0,STONE,.02,seg=1); box(.78,.16,.78,0,.87,0,STONE,.015,seg=1); box(.3,.06,.24,.1,.97,.05,STONE,.0); box(1,.03,1,0,.785,0,STONE,0); box(1,.05,1,0,.025,0,STONE,0); done('citylow',reach=.3)
p=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','src','models-props.js'); open(p,'w').write('Object.assign(window.SCENERY,'+json.dumps(OUT,separators=(',',':'))+');\n'); print('saved',os.path.getsize(p))
