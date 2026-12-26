import bpy,bmesh,math,json,sys,numpy as np
from mathutils import Vector
def clean():bpy.ops.wm.read_factory_settings(use_empty=True)
def obj(name,bm,mat):
    me=bpy.data.meshes.new(name);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);o['m']=mat;return o
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
class Car:
    def __init__(s,W,L,belt,tum,roof,rnd=.10,crown=.035):s.W,s.L,s.belt,s.tum,s.roof,s.rnd,s.crown=W,L,belt,tum,roof,rnd,crown
    def f(s,y,z):  # полуширина кузова в долях
        a=1-s.rnd*sm(s.L*.62,s.L*1.02,abs(z))**1.6;a*=1-s.tum*max(0,(y-s.belt)/(s.roof-s.belt))**1.15 if y>s.belt else 1-.035*((s.belt-y)/s.belt)**2;return a
    def deform(s,bm):
        for v in bm.verts:
            x,z,y=v.co.x,v.co.y,v.co.z;u=x/s.W;v.co.x=x*s.f(y,z);v.co.z=y-s.crown*u*u*sm(s.belt*.8,s.belt*1.1,y)
            v.co.y=z-(1 if z>0 else -1)*.10*u*u*sm(s.L*.8,s.L,abs(z))
    def cuts(s,bm,nz,ny,y1):
        for i in range(1,nz):bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,-s.L+2*s.L*i/nz,0),plane_no=(0,1,0))
        for i in range(1,ny):bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,y1*i/ny),plane_no=(0,0,1))
        for q in(-.62,-.25,.25,.62):bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(q*s.W,0,0),plane_no=(1,0,0))
    def body(s,prof,wh,R,nz,ny,bev):
        # профиль (z,y) с вырезами арок
        bm=bmesh.new();out=[]
        for z,y in prof:out.append((z,y))
        lo=[];yb=min(y for z,y in prof)
        pts=out[:]  # обход: снизу сзади -> сзади вверх -> крыша -> перед -> низ спереди
        for zc in sorted(wh,reverse=True):
            h=max(-1,min(1,(yb-R[1])/R[0]));a0=math.asin(h)
            for i in range(13):
                a=a0+(math.pi-2*a0)*i/12;pts.append((zc+math.cos(a)*R[0],R[1]+math.sin(a)*R[0]))
        vs=[bm.verts.new((-s.W,z,y)) for z,y in pts];f=bm.faces.new(vs);r=bmesh.ops.extrude_face_region(bm,geom=[f]);
        for v in r['geom']:
            if isinstance(v,bmesh.types.BMVert):v.co.x=s.W
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
        ed=[e for e in bm.edges if abs(abs(e.verts[0].co.x)-s.W)<1e-5 and abs(e.verts[0].co.x-e.verts[1].co.x)<1e-5 and max(e.verts[0].co.z,e.verts[1].co.z)>yb+.02 and not any(math.hypot(e.verts[0].co.y-zc,e.verts[0].co.z-R[1])<R[0]+.01 for zc in wh)]
        bmesh.ops.bevel(bm,geom=ed,offset=bev,segments=2,profile=.6,affect='EDGES',clamp_overlap=True)
        s.cuts(bm,nz,ny,s.roof);s.deform(bm);return obj('body',bm,'paint')
    def slab(s,poly,mat,out=.02,both=True,nz=0):
        for e in((-1,1) if both else (1,)):
            bm=bmesh.new();a=[bm.verts.new((e*(s.W+out),z,y)) for z,y in poly];f=bm.faces.new(a);r=bmesh.ops.extrude_face_region(bm,geom=[f])
            for v in r['geom']:
                if isinstance(v,bmesh.types.BMVert):v.co.x=e*(s.W-.03)
            if nz:
                zs=[z for z,y in poly]
                for i in range(1,nz):bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,min(zs)+(max(zs)-min(zs))*i/nz,0),plane_no=(0,1,0))
            for v in bm.verts:
                o=v.co.x-e*s.W;v.co.x=e*s.W;x=v.co.x*s.f(v.co.z,v.co.y);v.co.x=x+o;v.co.z-=s.crown*sm(s.belt*.8,s.belt*1.1,v.co.z);v.co.y-=(1 if v.co.y>0 else -1)*.10*sm(s.L*.8,s.L,abs(v.co.y))
            obj('slab',bm,mat)
    def across(s,p0,p1,k,mat,out=.034,n=8,m=4,k1=None):  # панель поперёк кузова между точками профиля
        bm=bmesh.new();d=Vector((p1[0]-p0[0],p1[1]-p0[1]));nn=Vector((d.y,-d.x)).normalized();nn=nn if nn.dot(Vector((p0[0]*.2,1)))>0 or abs(p0[0])>s.L*.9 and nn.x*p0[0]>0 else -nn;G=[]
        for j in range(m+1):
            t=j/m;z=p0[0]+d.x*t;y=p0[1]+d.y*t;kk=k+((k1 if k1 is not None else k)-k)*t
            for i in range(n+1):
                u=(i/n*2-1)*kk;x=u*s.W*s.f(y,z);yy=y-s.crown*u*u*sm(s.belt*.8,s.belt*1.1,y)+nn.y*out;zz=z+nn.x*out-(1 if z>0 else -1)*.10*u*u*sm(s.L*.8,s.L,abs(z));G.append(bm.verts.new((x,zz,yy)))
        for j in range(m):
            for i in range(n):a=j*(n+1)+i;bm.faces.new((G[a],G[a+1],G[a+n+2],G[a+n+1]))
        o=obj('ac',bm,mat);
        me=o.data;c=sum((p.normal for p in me.polygons),Vector());
        if c.y*nn.x+c.z*nn.y<0:me.flip_normals()
def boxo(c,sz,mat,bev=.01,rot=None):
    bm=bmesh.new();bmesh.ops.create_cube(bm,size=1);bmesh.ops.scale(bm,vec=(sz[0],sz[2],sz[1]),verts=bm.verts)
    if bev:bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bev,segments=1,affect='EDGES')
    if rot:
        from mathutils import Matrix;bmesh.ops.rotate(bm,verts=bm.verts,matrix=Matrix.Rotation(rot,3,'X'))
    bmesh.ops.translate(bm,vec=(c[0],c[2],c[1]),verts=bm.verts);return obj('b',bm,mat)
def wheel(x,z,r,w,spk,seg=20):
    e=1 if x>0 else -1;bm=bmesh.new();prof=[(-.5,.62),(-.5,.9),(-.38,1),(.38,1),(.5,.9),(.5,.66)];R=[]
    for i in range(seg):
        a=i/seg*2*math.pi;R.append([bm.verts.new((x+e*u*w,z+math.cos(a)*q*r,r+math.sin(a)*q*r)) for u,q in prof])
    for i in range(seg):
        A,B=R[i],R[(i+1)%seg]
        for k in range(len(prof)-1):bm.faces.new((A[k],A[k+1],B[k+1],B[k]))
    obj('tire',bm,'tire')
    bm=bmesh.new();R=[]
    for i in range(seg):
        a=i/seg*2*math.pi;R.append([bm.verts.new((x+e*u*w,z+math.cos(a)*q*r,r+math.sin(a)*q*r)) for u,q in[(.5,.67),(.46,.6),(.2,.58)]])
    for i in range(seg):
        A,B=R[i],R[(i+1)%seg]
        for k in range(2):bm.faces.new((A[k],A[k+1],B[k+1],B[k]))
    obj('rim',bm,'rim');bm=bmesh.new();bm.faces.new([bm.verts.new((x+e*.2*w,z+math.cos(i/seg*6.2832)*.58*r,r+math.sin(i/seg*6.2832)*.58*r)) for i in range(seg)]);obj('disc',bm,'dark')
    for i in range(spk):
        a=i/spk*2*math.pi;bm=bmesh.new();c,s_=math.cos(a),math.sin(a);h=.075*r*(10/spk)**.5
        vs=[(rr*c-t*s_,rr*s_+t*c,u) for rr,t,u in[(.08*r,-h,.42),(.62*r,-h*.75,.46),(.62*r,h*.75,.46),(.08*r,h,.42)]];F=[bm.verts.new((x+e*u*w,z+p,r+q)) for p,q,u in vs];Bk=[bm.verts.new((x+e*(u-.16)*w,z+p,r+q)) for p,q,u in vs];bm.faces.new(F);
        for k in range(4):bm.faces.new((F[k],F[(k+1)%4],Bk[(k+1)%4],Bk[k]))
        obj('sp',bm,'rim')
    bm=bmesh.new();bmesh.ops.create_cone(bm,cap_ends=True,segments=10,radius1=.13*r,radius2=.1*r,depth=.1*w)
    from mathutils import Matrix;bmesh.ops.rotate(bm,verts=bm.verts,matrix=Matrix.Rotation(math.pi/2,3,'Y'));bmesh.ops.translate(bm,vec=(x+e*.46*w,z,r),verts=bm.verts);obj('cap',bm,'rim')
def bake():
    sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=48;sc.cycles.device='CPU';w=bpy.data.worlds.new('w');sc.world=w;w.light_settings.distance=1.6
    bpy.ops.mesh.primitive_plane_add(size=30);bpy.context.object.name='ground';mt=bpy.data.materials.new('m')
    for o in sc.objects:
        if o.name.startswith('ground'):continue
        o.data.materials.clear();o.data.materials.append(mt)
        if not o.data.color_attributes:o.data.color_attributes.new('ao','FLOAT_COLOR','CORNER')
    L=[o for o in sc.objects if not o.name.startswith('ground')]
    groups={}
    for o in L:groups.setdefault(o['m'],[]).append(o)
    res=[]
    for k,g in groups.items():
        bpy.ops.object.select_all(action='DESELECT')
        for o in g:o.select_set(True)
        bpy.context.view_layer.objects.active=g[0];
        if len(g)>1:bpy.ops.object.join()
        o=bpy.context.view_layer.objects.active;o['m']=k
        for p in o.data.polygons:p.use_smooth=True
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38 if k=='paint' else 34));res.append(o)
    out={}
    sc.render.bake.target='VERTEX_COLORS'
    for o in res:
        bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;o.data.color_attributes.active_color_index=0;bpy.ops.object.bake(type='AO')
        dg=bpy.context.evaluated_depsgraph_get();me=o.evaluated_get(dg).to_mesh();me.calc_loop_triangles();P=[];N=[];A=[];ca=o.data.color_attributes[0].data
        for t in me.loop_triangles:
            for li in t.loops:
                v=me.vertices[me.loops[li].vertex_index].co;n=me.corner_normals[li].vector;P+=[round(v.x,4),round(v.z,4),round(v.y,4)];N+=[round(n.x,3),round(n.z,3),round(n.y,3)];A.append(round(ca[li].color[0],3))
        # система координат зеркалится: меняем обход
        for a in(P,N):
            for i in range(0,len(a),9):a[i+3:i+6],a[i+6:i+9]=a[i+6:i+9],a[i+3:i+6]
        for i in range(0,len(A),3):A[i+1],A[i+2]=A[i+2],A[i+1]
        out[o['m']]=dict(p=P,n=N,a=A);print(o['m'],len(A)//3,end='; ')
    print();return out
def van():
    clean();c=Car(1.0,2.8,1.12,.10,2.5,.09,.05);R=(.46,.40)
    pf=[(-2.74,.36),(-2.8,.62),(-2.8,1.1),(-2.76,2.2),(-2.62,2.45),(-1.2,2.52),(.7,2.5),(1.2,2.38),(2.02,1.42),(2.12,1.33),(2.62,1.16),(2.76,.98),(2.8,.62),(2.74,.36)]
    c.body(pf,(-1.75,1.85),R,16,7,.07)
    c.slab([(.62,1.42),(.62,2.12),(1.1,2.14),(1.82,1.42)],'glass',nz=3);c.across((2.0,1.47),(1.27,2.32),.9,'glass',k1=.86)
    for z in(-1.05,.5,1.95):c.slab([(z,.5),(z,2.3 if z<1 else 1.35),(z+.018,2.3 if z<1 else 1.35),(z+.018,.5)],'dark',.004)
    c.slab([(-1.05,1.33),(-1.05,1.36),(1.95,1.36),(1.95,1.33)],'dark',.004,nz=4);c.slab([(-2.6,.62),(-2.6,.8),(-2.25,.8),(-2.25,.62)],'dark');c.slab([(-1.25,.58),(-1.25,.78),(1.35,.78),(1.35,.58)],'dark',.014,nz=4)
    for z in(-.9,.68):c.slab([(z,1.2),(z,1.25),(z+.2,1.25),(z+.2,1.2)],'dark',.02)
    for e in(-1,1):
        boxo((e*1.13,1.55,1.62),(.12,.36,.2),'dark',.03);boxo((e*1.04,1.45,1.62),(.12,.05,.06),'dark',0)
        boxo((e*.7,.93,2.70),(.42,.24,.12),'lamp',.03,-.2);boxo((e*.86,1.25,-2.74),(.13,.62,.08),'red',.02);boxo((e*.46,1.85,-2.79),(.7,.6,.02),'glass',.01)
    boxo((0,.88,2.77),(.92,.2,.06),'dark',.02);boxo((0,.9,2.805),(.7,.03,.02),'rim',0);boxo((0,.55,2.74),(1.75,.3,.16),'dark',.05);boxo((0,.52,-2.76),(1.8,.24,.14),'dark',.04);boxo((0,.62,-2.84),(.52,.11,.02),'plate',0);boxo((0,.56,2.83),(.52,.11,.02),'plate',0);boxo((0,1.5,-2.8),(.02,1.7,.02),'dark',0);boxo((0,.42,0),(1.7,.16,5),'dark',0)
    for e in(-1,1):
        for z in(-1.75,1.85):wheel(e*.86,z,.37,.24,8)
    return bake()
def sedan():
    clean();c=Car(.9,2.25,.86,.2,1.45,.13,.04);R=(.4,.335)
    pf=[(-2.18,.3),(-2.24,.5),(-2.22,.82),(-2.1,.97),(-1.5,1.0),(-.92,1.36),(-.5,1.45),(.15,1.44),(.62,1.3),(1.22,.97),(1.95,.84),(2.16,.68),(2.22,.46),(2.16,.27)]
    c.body(pf,(-1.38,1.38),R,14,5,.055);c.slab([(-1.32,1.0),(-.86,1.29),(-.48,1.36),(-.3,1.36),(-.3,.97)],'glass',nz=2);c.slab([(-.24,.97),(-.24,1.36),(.13,1.355),(.55,1.23),(.98,.97)],'glass',nz=2)
    c.across((1.14,1.0),(.66,1.27),.86,'glass',k1=.8);c.across((-1.42,1.035),(-.97,1.32),.82,'glass',k1=.76)
    for z in(-1.0,-.27,.92):c.slab([(z,.42),(z,.94),(z+.014,.94),(z+.014,.42)],'dark',.004)
    c.slab([(-1.0,.3),(-1.0,.4),(1.0,.4),(1.0,.3)],'dark',.006,nz=3)
    for z in(-.5,.28):c.slab([(z,.82),(z,.85),(z+.17,.85),(z+.17,.82)],'rim',.014)
    for e in(-1,1):
        boxo((e*.95,1.0,.8),(.16,.12,.16),'paint2',.03);boxo((e*.62,.68,2.06),(.38,.12,.14),'lamp',.03);boxo((e*.62,.82,-2.13),(.36,.13,.12),'red',.03)
    boxo((0,.62,2.17),(.62,.13,.05),'dark',.02);boxo((0,.36,2.15),(1.3,.12,.08),'dark',.02);boxo((0,.62,-2.23),(.5,.11,.02),'plate',0);boxo((0,.47,2.22),(.5,.11,.02),'plate',0);boxo((0,.36,-2.17),(1.3,.14,.08),'dark',.02);boxo((0,.3,0),(1.45,.1,3.9),'dark',0)
    for e in(-1,1):
        for z in(-1.38,1.38):wheel(e*.77,z,.33,.21,10,16)
    return bake()
def suv():
    clean();c=Car(.95,2.25,1.02,.15,1.72,.11,.04);R=(.45,.38)
    pf=[(-2.2,.4),(-2.25,.62),(-2.23,1.06),(-2.02,1.58),(-1.8,1.7),(-.6,1.75),(.2,1.7),(.6,1.6),(1.12,1.14),(1.9,1.03),(2.16,.88),(2.24,.6),(2.18,.36)]
    c.body(pf,(-1.38,1.4),R,14,5,.065);c.slab([(-1.95,1.16),(-1.82,1.5),(-1.6,1.6),(-1.15,1.61),(-1.15,1.13)],'glass');c.slab([(-1.08,1.13),(-1.08,1.61),(-.24,1.62),(-.24,1.11)],'glass',nz=2);c.slab([(-.17,1.11),(-.17,1.61),(.17,1.58),(.5,1.48),(.9,1.12)],'glass',nz=2)
    c.across((1.04,1.18),(.63,1.54),.86,'glass',k1=.82);c.across((-2.2,1.16),(-2.05,1.53),.8,'glass',k1=.76)
    for z in(-1.12,-.2,.95):c.slab([(z,.5),(z,1.09),(z+.014,1.09),(z+.014,.5)],'dark',.004)
    c.slab([(-.98,.42),(-.98,.56),(1.0,.56),(1.0,.42)],'dark',.014,nz=3)
    for z in(-.45,.3):c.slab([(z,.97),(z,1.0),(z+.18,1.0),(z+.18,.97)],'rim',.014)
    for e in(-1,1):
        boxo((e*1.0,1.17,.78),(.17,.16,.16),'paint2',.03);boxo((e*.66,.87,2.09),(.38,.14,.14),'lamp',.03);boxo((e*.8,1.05,-2.18),(.18,.34,.1),'red',.03);boxo((e*.72,1.78,-.6),(.04,.04,1.9),'rim',0)
    boxo((0,.82,2.2),(.72,.2,.05),'dark',.02);boxo((0,.82,2.235),(.6,.025,.02),'rim',0);boxo((0,.5,2.18),(1.45,.18,.1),'dark',.03);boxo((0,.5,-2.2),(1.5,.2,.1),'dark',.03);boxo((0,.78,-2.26),(.5,.11,.02),'plate',0);boxo((0,.63,2.26),(.5,.11,.02),'plate',0);boxo((0,.4,0),(1.55,.1,3.9),'dark',0)
    for e in(-1,1):
        for z in(-1.38,1.4):wheel(e*.82,z,.375,.23,7,16)
    return bake()

def coupe():
    clean();c=Car(1.0,2.38,1.06,.17,1.63,.12,.045);R=(.47,.40)
    pf=[(-2.32,.44),(-2.38,.66),(-2.36,1.10),(-2.22,1.20),(-1.95,1.24),(-1.25,1.53),(-.6,1.66),(-.05,1.67),(.35,1.62),(.70,1.50),(1.22,1.16),(2.0,1.05),(2.28,.90),(2.36,.62),(2.30,.38)]
    c.body(pf,(-1.42,1.47),R,16,5,.07);c.slab([(-1.62,1.19),(-1.18,1.40),(-.62,1.55),(-.40,1.57),(-.40,1.16)],'glass',nz=3);c.slab([(-.33,1.155),(-.33,1.575),(.02,1.58),(.30,1.545),(.60,1.43),(.98,1.15)],'glass',nz=2)
    c.across((1.14,1.20),(.73,1.47),.86,'glass',k1=.81);c.across((-1.92,1.262),(-1.30,1.505),.80,'glass',k1=.74)
    for z in(-1.28,-.365,1.02):c.slab([(z,.52),(z,1.13),(z+.014,1.13),(z+.014,.52)],'dark',.004)
    c.slab([(-1.0,.44),(-1.0,.57),(1.02,.57),(1.02,.44)],'dark',.016,nz=3);c.slab([(-1.2,.70),(-1.2,.715),(.95,.76),(.95,.745)],'dark',.006,nz=3)
    for z in(-.62,.18):c.slab([(z,1.0),(z,1.025),(z+.2,1.025),(z+.2,1.0)],'dark',.014)
    for e in(-1,1):
        boxo((e*1.05,1.2,.86),(.17,.15,.17),'paint2',.04);boxo((e*.70,.92,2.20),(.40,.11,.16),'lamp',.03);boxo((e*.60,.99,-2.33),(.62,.075,.08),'red',.02);boxo((e*.62,.52,2.29),(.34,.2,.08),'dark',.03);boxo((e*.55,.42,-2.33),(.2,.07,.06),'rim',.02)
    boxo((0,.84,2.31),(.80,.27,.06),'dark',.05);boxo((0,.84,2.345),(.70,.02,.02),'rim',0);boxo((0,.50,2.32),(.7,.14,.06),'dark',.03);boxo((0,.55,-2.35),(1.55,.24,.08),'dark',.04);boxo((0,.80,-2.385),(.5,.11,.02),'plate',0);boxo((0,.62,2.375),(.5,.11,.02),'plate',0);boxo((0,1.26,-2.02),(1.45,.03,.26),'paint2',.01);boxo((0,.42,0),(1.6,.1,4),'dark',0)
    for e in(-1,1):
        for z in(-1.42,1.47):wheel(e*.85,z,.39,.25,10,20)
    return bake()
def boxy():
    clean();c=Car(.96,2.28,1.18,.055,1.96,.045,.02);R=(.48,.42)
    pf=[(-2.18,.52),(-2.24,.62),(-2.24,1.90),(-2.16,1.96),(.45,1.97),(.62,1.92),(.92,1.27),(2.16,1.19),(2.24,1.10),(2.24,.62),(2.18,.50)]
    c.body(pf,(-1.40,1.45),R,14,6,.045)
    c.slab([(-2.02,1.26),(-2.02,1.80),(-1.24,1.80),(-1.24,1.26)],'glass',nz=2);c.slab([(-1.14,1.26),(-1.14,1.80),(-.36,1.80),(-.36,1.26)],'glass',nz=2);c.slab([(-.27,1.26),(-.27,1.80),(.44,1.80),(.70,1.26)],'glass',nz=2)
    c.across((.905,1.31),(.64,1.87),.88,'glass',k1=.86);c.across((-2.25,1.30),(-2.245,1.80),.70,'glass')
    for z in(-1.2,-.32,.80):c.slab([(z,.62),(z,1.2),(z+.018,1.2),(z+.018,.62)],'dark',.004)
    c.slab([(-2.2,.96),(-2.2,1.03),(2.12,1.03),(2.12,.96)],'dark',.016,nz=6);c.slab([(-.86,.44),(-.86,.54),(.92,.54),(.92,.44)],'rim',.05,nz=2)
    for z in(-.55,.36):c.slab([(z,1.10),(z,1.14),(z+.16,1.14),(z+.16,1.10)],'dark',.03)
    for e in(-1,1):
        boxo((e*1.06,1.34,.62),(.2,.24,.12),'paint2',.03);boxo((e*.66,1.0,2.26),(.27,.27,.07),'dark',.02);boxo((e*.66,1.0,2.295),(.22,.22,.04),'lamp',.06);boxo((e*.70,1.245,1.92),(.13,.07,.2),'lamp',.02);boxo((e*.78,.72,-2.27),(.26,.13,.05),'red',.01)
    boxo((0,1.0,2.265),(.86,.30,.05),'dark',.02)
    for y in(.93,1.0,1.07):boxo((0,y,2.30),(.80,.018,.02),'rim',0)
    boxo((0,.62,2.28),(1.86,.24,.14),'paint2',.03);boxo((0,.62,-2.28),(1.80,.2,.12),'paint2',.03);boxo((0,1.22,-2.38),(.70,.70,.17),'paint2',.08);boxo((0,1.22,-2.475),(.40,.40,.02),'rim',.05);boxo((-.55,.63,-2.35),(.5,.11,.02),'plate',0);boxo((0,.62,2.36),(.5,.11,.02),'plate',0);boxo((0,.50,0),(1.5,.14,4),'dark',0)
    for e in(-1,1):
        for z in(-1.40,1.45):wheel(e*.82,z,.41,.26,7,20)
    return bake()
def truck():
    clean();c=Car(1.0,1.62,1.20,.09,2.14,.09,.04);R=(.44,.40);pf=[(-1.50,.50),(-1.56,.62),(-1.56,2.02),(-1.46,2.14),(-.10,2.17),(.10,2.10),(.78,1.34),(1.42,1.16),(1.56,1.02),(1.60,.64),(1.55,.44)]
    c.body(pf,(.92,),R,12,6,.05);c.slab([(-1.30,1.42),(-1.30,1.98),(-.62,1.98),(-.62,1.42)],'glass',nz=2);c.slab([(-.50,1.40),(-.50,1.98),(.06,1.98),(.62,1.40)],'glass',nz=2);c.across((.735,1.40),(.13,2.04),.89,'glass',k1=.86)
    for z in(-1.42,-.56,.62):c.slab([(z,.62),(z,1.34),(z+.016,1.34),(z+.016,.62)],'dark',.004)
    for z in(-.80,.30):c.slab([(z,1.22),(z,1.26),(z+.18,1.26),(z+.18,1.22)],'dark',.016)
    c.slab([(-1.5,.55),(-1.5,.72),(.42,.72),(.42,.55)],'dark',.012,nz=3)
    for e in(-1,1):
        boxo((e*1.16,1.62,.42),(.12,.42,.2),'dark',.03);boxo((e*1.05,1.45,.42),(.14,.05,.06),'dark',0);boxo((e*.70,.95,1.50),(.42,.26,.14),'lamp',.04)
    boxo((0,.94,1.57),(.86,.24,.08),'dark',.03);boxo((0,.94,1.615),(.78,.03,.02),'rim',0);boxo((0,.60,1.55),(1.86,.30,.16),'dark',.05);boxo((0,.60,1.645),(.5,.11,.02),'plate',0)
    for o in bpy.context.scene.objects:
        for v in o.data.vertices:v.co.y+=1.72
    # кузов: борта и тент на дугах
    boxo((0,.72,-1.62),(1.86,.16,3.5),'dark',.01);boxo((0,.92,-1.62),(2.14,.08,3.56),'dark',.01)
    for e in(-1,1):boxo((e*1.05,1.14,-1.62),(.05,.40,3.52),'paint',.01)
    boxo((0,1.14,-3.38),(2.10,.40,.05),'paint',.01)
    bm=bmesh.new();n=22;m=12;G=[]
    for j in range(n+1):
        z=-3.40+3.54*j/n;s=.035*math.sin(j/n*math.pi*5)**2
        for i in range(m+1):
            a=i/m;P=[(-1.075,1.30),(-1.075,2.55),(-.95,2.74),(-.5,2.80),(0,2.82),(.5,2.80),(.95,2.74),(1.075,2.55),(1.075,1.30)];t=a*8;k=min(7,int(t));f=t-k;x=P[k][0]*(1-f)+P[k+1][0]*f;y=P[k][1]*(1-f)+P[k+1][1]*f;G.append(bm.verts.new((x*(1-s*.5),z,y-s*(1 if y>2.3 else .2))))
    for j in range(n):
        for i in range(m):a=j*(m+1)+i;bm.faces.new((G[a],G[a+1],G[a+m+2],G[a+m+1]))
    for j in(0,n):bm.faces.new([G[j*(m+1)+i] for i in range(m+1)])
    obj('tent',bm,'tent')
    for q in range(9):boxo((-.96+q*.24,1.31,-3.425),(.015,.09,.02),'rim',0)
    for e in(-1,1):
        boxo((e*.88,.74,-3.42),(.30,.12,.05),'red',.01);boxo((e*.98,.50,-.55),(.06,.32,1.15),'dark',.02)
        for z in(-2.15,):wheel(e*.86,z,.38,.30,6)
        wheel(e*.88,2.64,.38,.24,6)
    boxo((0,.60,-3.40),(.5,.11,.02),'plate',0);boxo((0,.52,-.4),(.9,.14,5.4),'dark',0)
    return bake()
def sport():
    clean();c=Car(1.0,2.24,.80,.27,1.20,.15,.05);R=(.42,.355)
    pf=[(-2.12,.36),(-2.24,.58),(-2.26,.80),(-2.20,.93),(-2.02,.955),(-1.55,.965),(-.95,1.12),(-.45,1.205),(-.02,1.215),(.30,1.16),(1.00,.84),(1.62,.74),(2.06,.60),(2.22,.44),(2.20,.26),(2.10,.20)]
    c.body(pf,(-1.34,1.36),R,20,6,.055)
    c.slab([(-1.22,.93),(-.78,1.075),(-.42,1.135),(-.02,1.14),(.26,1.09),(.80,.845),(.70,.82),(-1.0,.875)],'glass',nz=4)
    c.across((.93,.885),(.33,1.135),.84,'glass',k1=.76);c.across((-1.50,.985),(-.92,1.135),.70,'glass',k1=.70)
    for i in range(3):c.across((-1.46+i*.17,1.012+i*.044),(-1.40+i*.17,1.027+i*.044),.60,'dark',out=.05)
    for z in(-.62,.66):c.slab([(z,.34),(z,.86),(z+.012,.86),(z+.012,.34)],'dark',.004)
    c.slab([(-.98,.20),(-.98,.30),(1.0,.27),(1.0,.17)],'dark',.035,nz=4)
    c.slab([(-1.02,.50),(-.66,.76),(-.60,.76),(-.72,.46)],'dark',.008);c.slab([(-.62,.40),(.95,.33),(.95,.355),(-.62,.43)],'dark',.010,nz=4)
    c.slab([(.88,.44),(1.02,.62),(1.0,.44)],'dark',.006)
    for e in(-1,1):
        boxo((e*1.00,.98,.62),(.20,.10,.15),'dark',.03);boxo((e*.90,.93,.62),(.16,.03,.05),'dark',0)
        for q in range(3):boxo((e*.62,.655,1.97-q*.07+.0),(.30,.022,.10),'lamp',.006,-.32)
        boxo((e*.62,.62,2.0),(.42,.09,.16),'dark',.02,-.3)
        for q in range(4):boxo((e*(.66+q*.012),.86-q*.052,-2.215-q*.006),(.46-q*.03,.022,.07),'red',.006)
        boxo((e*.64,.785,-2.19),(.60,.25,.08),'dark',.03);boxo((e*.62,.34,2.10),(.44,.17,.14),'dark',.03);boxo((e*.50,.47,-2.23),(.24,.10,.10),'rim',.025);boxo((e*.50,.47,-2.285),(.17,.05,.02),'dark',.0)
        boxo((e*.90,1.06,-1.98),(.035,.17,.20),'dark',.01)
        for q in(.16,.40,.64):boxo((e*q,.30,-2.12),(.025,.20,.30),'dark',0)
    boxo((0,.80,-2.235),(.60,.022,.03),'red',.0);boxo((0,.62,-2.235),(.52,.11,.02),'plate',0);boxo((0,.62,-2.20),(.80,.20,.06),'dark',.02)
    boxo((0,1.15,-2.02),(1.86,.028,.30),'dark',.01,.08);boxo((0,.36,-2.10),(1.66,.20,.18),'dark',.04);boxo((0,.30,2.14),(.86,.14,.10),'dark',.03);boxo((0,.175,2.10),(1.72,.03,.36),'dark',.01);boxo((0,.45,2.222),(.46,.09,.015),'plate',0);boxo((0,.24,0),(1.6,.08,3.9),'dark',0)
    for e in(-1,1):
        wheel(e*.84,-1.34,.365,.29,10,22);wheel(e*.84,1.36,.365,.29,10,22)
    return bake()
def quad():
    clean()
    def shell(P,w,mat,t=.03):
        bm=bmesh.new();G=[]
        for z,y in P:
            for i in range(7):
                u=i/6*2-1;G.append(bm.verts.new((u*w,z,y-.05*u*u)))
        for j in range(len(P)-1):
            for i in range(6):a=j*7+i;bm.faces.new((G[a],G[a+1],G[a+8],G[a+7]))
        r=bmesh.ops.solidify(bm,geom=bm.faces[:],thickness=t);return obj('sh',bm,mat)
    shell([(-1.0,.62),(-.9,.74),(-.6,.80),(-.3,.70)],.54,'paint');shell([(.28,.66),(.42,.80),(.72,.80),(.98,.64)],.54,'paint')
    boxo((0,.68,.52),(.36,.34,.62),'paint',.09,-.25);boxo((0,.80,-.22),(.30,.16,.92),'dark',.07);boxo((0,.45,0),(.34,.34,1.0),'dark',.05);boxo((0,.30,0),(.86,.05,.62),'dark',.02)
    boxo((0,1.04,.44),(.05,.36,.05),'dark',.01,-.35);boxo((0,1.17,.36),(.84,.045,.045),'dark',.015);boxo((0,1.10,.45),(.24,.12,.10),'dark',.03)
    for e in(-1,1):
        boxo((e*.40,1.175,.33),(.15,.055,.055),'rim',.02);boxo((e*.26,.73,.97),(.18,.10,.08),'lamp',.03);boxo((e*.30,.71,-1.0),(.17,.07,.05),'red',.02);boxo((e*.30,.42,.78),(.52,.05,.05),'rim',.01);boxo((e*.30,.42,-.76),(.52,.05,.05),'rim',.01)
    for z,L in((.70,.46),(-.74,.52)):
        for q in(-.36,-.12,.12,.36):boxo((q,.90,z),(.025,.025,L),'dark',0)
        for d in(-L/2,L/2):boxo((0,.90,z+d),(.80,.028,.028),'dark',0)
    boxo((0,.55,1.05),(.62,.05,.05),'rim',.015);boxo((0,.36,1.02),(.50,.05,.05),'rim',.015)
    for e in(-1,1):
        wheel(e*.52,.78,.31,.25,6,16);wheel(e*.52,-.76,.31,.28,6,16)
    return bake()
if __name__=='__main__':
    import os
    R=json.load(open('cars.json'));only=sys.argv[1:]
    for k,f in dict(van=van,sedan=sedan,suv=suv,coupe=coupe,boxy=boxy,truck=truck,sport=sport,quad=quad).items():
        if k in only or (not only and k not in R):R[k]=f()
    json.dump(R,open('cars.json','w'),separators=(',',':'));print(os.path.getsize('cars.json')//1024,'KB')
