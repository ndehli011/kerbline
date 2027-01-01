# Small Blender toolkit: shapes in game axes (x right, y up, z forward, metres), baked shading, and export for src/models.js
import bpy, bmesh, math, json, base64, struct, random
from mathutils import Vector as V, Matrix
from mathutils.bvhtree import BVHTree
SLOTS=['paint','black','alloy','stripe','tail','seat','glass','head','suit','num']
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for n in SLOTS: bpy.data.materials.new(n)
def obj(verts,faces,mat,name='o'):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in verts],[],faces); o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    for n in SLOTS: me.materials.append(bpy.data.materials[n])
    k=SLOTS.index(mat)
    for p in me.polygons: p.material_index=k; p.use_smooth=True
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); return o
def cr(K,t):  # smooth curve through keyed rows
    i=max(0,min(len(K)-2,next((j for j in range(len(K)-1) if (K[j+1][0]-t)*(1 if K[-1][0]>K[0][0] else -1)>=0),len(K)-2))); a,b=K[i],K[i+1]; u=(t-a[0])/((b[0]-a[0]) or 1); p=K[i-1] if i else a; n=K[i+2] if i+2<len(K) else b; out=[]
    for c in range(1,len(a)):
        h=b[0]-a[0]; m=lambda x,y,z:0 if (y[c]-x[c])*(z[c]-y[c])<=0 else (z[c]-x[c])/((z[0]-x[0]) or 1)
        m0=m(p,a,b) if i else (b[c]-a[c])/h; m1=m(a,b,n) if i+2<len(K) else (b[c]-a[c])/h
        out.append((2*u**3-3*u*u+1)*a[c]+(u**3-2*u*u+u)*h*m0+(3*u*u-2*u**3)*b[c]+(u**3-u*u)*h*m1)
    return out
# body shell: rows of (z, half width, bottom, top[, roundness top, roundness bottom, x])
def shell(K,mat='paint',n=28,rings=34,cap=(1,1),rt=2.4,rb=3.2):
    K=[list(k)+[rt,rb,0][len(k)-4:] for k in K]; rows=[]
    for j in range(rings+1):
        f=j/rings; z=K[0][0]+(K[-1][0]-K[0][0])*f; w,y0,y1,a,b,x=cr(K,z); rows.append((z,w,y0,y1,a,b,x))
    sg=1 if K[0][0]>K[-1][0] else -1
    def dome(r,s): return [(r[0]+s*sg*d*min(r[1],(r[3]-r[2])/2),r[1]*q,(r[2]+r[3])/2-(r[3]-r[2])/2*q,(r[2]+r[3])/2+(r[3]-r[2])/2*q,r[4],r[5],r[6]) for d,q in [(.17,.97),(.33,.86),(.45,.66),(.52,.36)]]
    if cap[0]: rows=dome(rows[0],1)[::-1]+rows
    if cap[1]: rows=rows+dome(rows[-1],-1)
    P=[];F=[]
    for z,w,y0,y1,a,b,x in rows:
        cy=(y0+y1)/2;h=(y1-y0)/2
        for i in range(n):
            t=2*math.pi*i/n; c,s=math.cos(t),math.sin(t); e=a if s>=0 else b; P.append((x+w*math.copysign(abs(c)**(2/e),c),cy+h*math.copysign(abs(s)**(2/e),s),z))
    for j in range(len(rows)-1):
        for i in range(n): a=j*n+i; b=j*n+(i+1)%n; F.append((a,b,b+n,a+n))
    F.append(tuple(range(n))[::-1]); m=(len(rows)-1)*n; F.append(tuple(m+i for i in range(n))); return obj(P,F,mat)
def pair(f,*a,**k): return [f(1,*a,**k),f(-1,*a,**k)]
def tube(pts,r,mat='alloy',n=8,flat=1,smooth=6):
    pts=[V(p) for p in pts]
    if smooth and len(pts)>2:
        q=[]
        for i in range(len(pts)-1):
            p0=pts[max(0,i-1)];p1=pts[i];p2=pts[i+1];p3=pts[min(len(pts)-1,i+2)]
            for j in range(smooth): t=j/smooth; q.append(.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
        pts=q+[pts[-1]]
    R=r if isinstance(r,(list,tuple)) else [r,r]; P=[];F=[]; up=V((0,1,0)) if abs((pts[1]-pts[0]).normalized().y)<.9 else V((1,0,0))
    for i,p in enumerate(pts):
        d=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized(); s=d.cross(up).normalized(); u=s.cross(d); up=u; rr=R[0]+(R[1]-R[0])*i/(len(pts)-1)
        for k in range(n): a=2*math.pi*k/n; P.append(p+s*math.cos(a)*rr+u*math.sin(a)*rr*flat)
    for i in range(len(pts)-1):
        for k in range(n): a=i*n+k;b=i*n+(k+1)%n; F.append((a,b,b+n,a+n))
    F+= [tuple(range(n))[::-1],tuple((len(pts)-1)*n+k for k in range(n))]; return obj(P,F,mat)
def box(w,h,d,x,y,z,mat='black',bev=.012,rx=0,ry=0,rz=0,seg=2):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=(w,h,d),verts=bm.verts)
    b=min(bev,w*.45,h*.45,d*.45)
    if b>.001: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=b,segments=seg,profile=.5,affect='EDGES')
    M=Matrix.Translation((x,y,z))@Matrix.Rotation(ry,4,'Y')@Matrix.Rotation(rx,4,'X')@Matrix.Rotation(rz,4,'Z'); bm.transform(M); P=[v.co.copy() for v in bm.verts]; bm.verts.index_update(); F=[tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); return obj(P,F,mat)
# an aerofoil: span across x, chord along z, nose forward; a tilts the trailing edge up
def wing(w,chord,y,z,a=.16,mat='stripe',camber=.09,thick=.12,n=7,drop=0,x=0,sweep=0,tip=1):
    P=[];F=[];m=16
    for j in range(n+1):
        f=j/n*2-1; c=chord*(1-(1-tip)*abs(f)); ring=[]
        for i in range(m):
            t=i/m*2*math.pi; q=(1+math.cos(t))/2; th=thick*c*(1.48*math.sqrt(1-q if 1-q>0 else 0)-.63*(1-q)-1.76*(1-q)**2+1.42*(1-q)**3-.5*(1-q)**4)*5*.2; yy=math.copysign(abs(th),math.sin(t))-camber*c*4*q*(1-q); zz=(q-.5)*c
            ring.append((x+f*w/2,y+drop*f*f+yy*math.cos(a)-zz*math.sin(a),z-sweep*abs(f)+zz*math.cos(a)+yy*math.sin(a)))
        P+=ring
    for j in range(n):
        for i in range(m): p=j*m+i;q=j*m+(i+1)%m; F.append((p,q,q+m,p+m))
    F+=[tuple(range(m))[::-1],tuple(n*m+i for i in range(m))]; return obj(P,F,mat)
# a thin plate cut to an outline of (z, y)
def plate(out,x,mat='stripe',t=.02,bev=.006,yaw=0):
    n=len(out); c=sum(p[0] for p in out)/n; f=lambda s:[(x+s*t/2+(p[0]-c)*math.tan(yaw),p[1],p[0]) for p in out]; P=f(1)+f(-1); F=[tuple(range(n)),tuple(range(n,2*n))[::-1]]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]; o=obj(P,F,mat)
    bm=bmesh.new(); bm.from_mesh(o.data); k=o.data.polygons[0].material_index; E=[e for e in bm.edges if abs(e.verts[0].co.x-e.verts[1].co.x)<t*.4 or yaw]; bmesh.ops.bevel(bm,geom=E,offset=bev,segments=2,profile=.5,affect='EDGES',material=-1); bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.material_index=k; p.use_smooth=True
    return o
# turned on a lathe: rows of (along, radius) round an axis
def lathe(rows,c,axis='z',mat='alloy',n=28,sy=1):
    P=[];F=[];m=len(rows)
    for a,r in rows:
        for i in range(n): t=2*math.pi*i/n; u,v=math.cos(t)*r,math.sin(t)*r*sy; P.append({'z':(c[0]+u,c[1]+v,c[2]+a),'x':(c[0]+a,c[1]+v,c[2]+u),'y':(c[0]+u,c[1]+a,c[2]+v)}[axis])
    for j in range(m-1):
        for i in range(n): a=j*n+i;b=j*n+(i+1)%n; F.append((a,b,b+n,a+n))
    F+=[tuple(range(n))[::-1],tuple((m-1)*n+i for i in range(n))]; return obj(P,F,mat)
def ball(r,x,y,z,mat,sx=1,sy=1,sz=1,n=20,m=12): return lathe([(-r*math.cos(math.pi*(j+.5)/m),r*math.sin(math.pi*(j+.5)/m)) for j in range(m)],(0,0,0),'y',mat,n) if 0 else _ball(r,x,y,z,mat,sx,sy,sz,n,m)
def _ball(r,x,y,z,mat,sx,sy,sz,n,m):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=n,v_segments=m,radius=r); bm.transform(Matrix.Translation((x,y,z))@Matrix.Diagonal((sx,sy,sz,1))@Matrix.Rotation(-math.pi/2,4,'X')); bm.verts.index_update(); P=[v.co.copy() for v in bm.verts]; F=[tuple(v.index for v in f.verts) for f in bm.faces]; bm.free(); return obj(P,F,mat)
def cut(o,*tools,op='DIFFERENCE'):
    for t in tools:
        m=o.modifiers.new('c','BOOLEAN'); m.operation=op; m.solver='EXACT'; m.object=t; bpy.context.view_layer.objects.active=o; n=len(o.data.polygons); bpy.ops.object.modifier_apply(modifier='c'); bpy.data.objects.remove(t)
        assert len(o.data.polygons)>10,'the cut removed everything'
    for p in o.data.polygons: p.use_smooth=True
    return o
def merge(a,*b): return cut(a,*b,op='UNION')
# soften the rim of every cut
def rim(o,w=.008,ang=50):
    m=o.modifiers.new('b','BEVEL'); m.width=w; m.segments=2; m.limit_method='ANGLE'; m.angle_limit=math.radians(ang); m.harden_normals=False; m.use_clamp_overlap=True; bpy.context.view_layer.objects.active=o; bpy.ops.object.modifier_apply(modifier='b')
    for p in o.data.polygons: p.use_smooth=True
    return o
def objs(): return [o for o in bpy.context.collection.objects if o.type=='MESH']
def tris(O):
    P=[];F=[]
    for o in O:
        b=len(P); P+=[v.co.copy() for v in o.data.vertices]; o.data.calc_loop_triangles(); F+=[tuple(b+i for i in t.vertices) for t in o.data.loop_triangles]
    return P,F
# a race number laid on the bodywork from one side
def number(name,spots):
    P,F=tris(objs()); T=BVHTree.FromPolygons(P,F); verts=[];faces=[];uv=[]
    for c,d,up,r in spots:
        c,d,up=V(c),V(d).normalized(),V(up).normalized(); s=up.cross(-d).normalized(); up=(-d).cross(s); g=[]
        for j in range(0,6):
            for i in range(24 if j else 1):
                a=i/24*2*math.pi; q=r*j/5; o=c+s*math.cos(a)*q+up*math.sin(a)*q; h=T.ray_cast(o-d*.8,d); p=(h[0] if h[0] else o)-d*.006; g.append(len(verts)); verts.append(p); uv.append((.5+.5*math.cos(a)*j/5,.5+.5*math.sin(a)*j/5))
        for i in range(24): faces.append((g[0],g[1+i],g[1+(i+1)%24]))
        for j in range(1,5):
            for i in range(24): a=1+(j-1)*24; faces.append((g[a+i],g[a+24+i],g[a+24+(i+1)%24])); faces.append((g[a+i],g[a+24+(i+1)%24],g[a+(i+1)%24]))
    nor=[V() for _ in verts]
    for f in faces:
        n=(verts[f[1]]-verts[f[0]]).cross(verts[f[2]]-verts[f[0]])
        for i in f: nor[i]+=n
    return pack([(verts[i],nor[i].normalized(),0,0,uv[i]) for f in faces for i in f],['num'],True)
b64=lambda b: base64.b64encode(bytes(b)).decode()
def pack(corners,pal,uv=False):
    R=max(max(abs(c) for c in p[0]) for p in corners); S=32000/R; seen={};v=[];n=[];c=[];o=[];u=[];I=[];hi=0
    for p,q,k,a,t in corners:
        l=abs(q.x)+abs(q.y)+abs(q.z) or 1; x,y,z=q.x/l,q.y/l,q.z/l
        if z<0: x,y=(1-abs(y))*(1 if x>=0 else -1),(1-abs(x))*(1 if y>=0 else -1)
        key=(round(p[0]*S),round(p[1]*S),round(p[2]*S),round(x*127),round(y*127),k,round(t[0]*1000),round(t[1]*1000))
        if key not in seen: seen[key]=len(seen); v+=key[:3]; n+=key[3:5]; c.append(k); o.append(max(0,min(255,round(a*255)))); u+=key[6:8]
        d=hi-seen[key]
        if d==0: hi+=1
        while True:
            b=d&127; d>>=7; I.append(b|(128 if d else 0))
            if not d: break
    r={'s':round(S,3),'pal':pal,'v':b64(struct.pack('<%dh'%len(v),*v)),'n':b64(struct.pack('%db'%len(n),*n)),'c':b64(c),'o':b64(o),'i':b64(I),'f':len(corners)}
    if uv: r['u']=b64(struct.pack('<%dh'%len(u),*u))
    return r
# everything in the scene as one part, with soft shading baked into corners and gaps
def bake(angle=38,reach=.55,rays=40,block=()):
    O=objs(); P,F=tris(O); T=BVHTree.FromPolygons(P,F); rnd=random.Random(5); D=[]
    for i in range(rays): f=(i+.5)/rays; a=i*2.399963; r=math.sqrt(f); D.append((r*math.cos(a),r*math.sin(a),math.sqrt(1-f)))
    memo={}
    def occ(p,n):
        k=(round(p.x,3),round(p.y,3),round(p.z,3),round(n.x,1),round(n.y,1),round(n.z,1))
        if k in memo: return memo[k]
        t=n.orthogonal().normalized(); b=n.cross(t); h=0
        for x,y,z in D:
            d=t*x+b*y+n*z; q=T.ray_cast(p+n*.004,d,reach)
            if q[0] is not None: h+=1-q[3]/reach*.8
        memo[k]=min(1,h/len(D)*1.15); return memo[k]
    used=sorted({p.material_index for o in O for p in o.data.polygons}); pal=[SLOTS[i] for i in used]; C=[]
    for o in O:
        me=o.data; me.set_sharp_from_angle(angle=math.radians(angle)); me.calc_loop_triangles(); N=me.corner_normals
        for t in me.loop_triangles:
            k=used.index(me.polygons[t.polygon_index].material_index)
            a,b,c=(me.vertices[i].co for i in t.vertices)
            if (b-a).cross(c-a).length<1e-9: continue
            for l in t.loops: p=me.vertices[me.loops[l].vertex_index].co; n=V(N[l].vector); C.append((p,n,k,occ(p,n),(0,0)))
    print('  tris',len(C)//3); return pack(C,pal)
