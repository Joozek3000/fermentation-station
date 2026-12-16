# blender -b --factory-startup -P jars.py -- both <lineup|ferment name> <samples> <scale%>     1 unit = 1 m
import bpy, sys, math, random, os
from mathutils import Vector
D,SHOT,SAMP,PCT=sys.argv[sys.argv.index('--')+1:][:4]
HERE=os.path.dirname(os.path.abspath(__file__)); K=['kimchi','carrots','kombucha','kraut','pickles','kvas']
IN={'kimchi':('#8E1508','#E0602A'),'carrots':('#E8590C','#F8A33A'),'kombucha':('#B5690F','#D08A1E'),'kraut':('#B8AE62','#EDE7B4'),'pickles':('#3F5413','#8A9A35'),'kvas':('#2E0314','#7D0B38')}
LID='#FFFDF6'
BG={'lineup':'#FFC2D2','kimchi':'#F9C6CC','carrots':'#FBCFB0','kombucha':'#FBEFA6','kraut':'#CFE6C3','pickles':'#AEDFD9','kvas':'#E3C9E8'}[SHOT]
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)]; return [x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c]+[1]
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene
def mat(n,col=None,rough=.5,**k):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    if col:b.inputs['Base Color'].default_value=lin(col)
    b.inputs['Roughness'].default_value=rough
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m,b
def mesh(n,v,f,m,smooth=True,parent=None):
    me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); me.materials.append(m); me.update()
    for p in me.polygons:p.use_smooth=smooth
    o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); o.parent=parent; return o
def lathe(n,prof,m,parent,seg=144,mod=None):
    v=[];f=[]
    for j,(r,z) in enumerate(prof):
        for i in range(seg):
            a=2*math.pi*i/seg; R=r*(mod(i,j) if mod else 1); v.append((R*math.sin(a),-R*math.cos(a),z))
    for j in range(len(prof)-1):
        for i in range(seg): k=(i+1)%seg; f.append((j*seg+i,j*seg+k,(j+1)*seg+k,(j+1)*seg+i))
    return mesh(n,v,f,m,True,parent)
def arc(cx,cz,r,a0,a1,n=8): return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)),cz+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
glass,_=mat('Glass','#FFFFFF',.02,Transmission_Weight=1,IOR=1.45); lidm,_=mat('Lid',LID,.28,Coat_Weight=.4)
def stuff(k):
    m,b=mat('Contents '+k,rough=.18,Coat_Weight=.5); t=m.node_tree; vo=t.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=95 if k!='kraut' else 150
    ns=t.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=60; ns.inputs['Detail'].default_value=3; tc=t.nodes.new('ShaderNodeTexCoord'); mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,1.9); t.links.new(tc.outputs['Object'],mp.inputs[0]); t.links.new(mp.outputs[0],ns.inputs['Vector']); t.links.new(mp.outputs[0],vo.inputs['Vector'])
    r=t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.36; r.color_ramp.elements[1].position=.64
    for e,c in zip(r.color_ramp.elements,IN[k]): e.color=lin(c)
    t.links.new(ns.outputs[0],r.inputs[0]); t.links.new(r.outputs[0],b.inputs['Base Color'])
    if k!='kombucha':
        bu=t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.5; bu.inputs['Distance'].default_value=.004; t.links.new(vo.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],b.inputs['Normal'])
    return m
def jar(k,loc=(0,0,0),rot=(0,0,0),pop=None):
    e=bpy.data.objects.new('Jar '+k,None); sc.collection.objects.link(e); e.location=loc; e.rotation_euler=[math.radians(a) for a in rot]
    if k=='kombucha':
        R,nr,h,s,z0=.036,.0135,.205,.8,.026
        out=[(0,0)]+arc(R-.006,.006,.006,-90,0)+[(R,.115)]+[(nr+(R-nr)*(.5+.5*math.cos(math.pi*t/12)),.115+.055*t/12) for t in range(1,13)]+[(nr,h)]
        fill=.204; lr,lh,lz=.0165,.015,h-.0115
    else:
        R,nr,h,s,z0=.043,.0365,.142,.95,.022
        out=[(0,0)]+arc(R-.007,.007,.007,-90,0)+arc(R-.013,.118,.013,0,62)+[(nr,.133),(nr,h)]
        fill=.127; lr,lh,lz=.0392,.0125,h-.0105
    w=.0022; inn=[(max(0,r-w),max(z,w)) for r,z in out]
    lathe('Glass '+k,out+[(nr-w,h)]+inn[::-1][1:],glass,e)
    c=[(max(0,r-w-.0004),z+w*.4) for r,z in out if z<fill]; lathe('Contents '+k,c+[(c[-1][0],fill),(0,fill)],stuff(k),e)
    seg=160; H=.07*s; rr=R+.00035; v=[];f=[];uv=[]
    for i in range(seg+1):
        a=2*math.pi*i/seg-math.pi; v+=[(rr*math.sin(a),-rr*math.cos(a),z0),(rr*math.sin(a),-rr*math.cos(a),z0+H)]
    for i in range(seg): f.append((2*i,2*i+2,2*i+3,2*i+1)); uv+=[(i/seg,0),((i+1)/seg,0),((i+1)/seg,1),(i/seg,1)]
    m,b=mat('Label '+k,rough=.62,Specular_IOR_Level=.22); tx=m.node_tree.nodes.new('ShaderNodeTexImage'); tx.image=bpy.data.images.load(f'{HERE}/tex/{D}-{k}.png'); m.node_tree.links.new(tx.outputs[0],b.inputs['Base Color'])
    lo=mesh('Label '+k,v,f,m,True,e); l=lo.data.uv_layers.new()
    for i,u in enumerate(uv): l.data[i].uv=u
    prof=[(0,lh-.0002),(lr-.004,lh-.0002)]+arc(lr-.003,lh-.003,.003,90,0,5)+[(lr,lh*.7),(lr,lh*.12),(lr+.0007,lh*.08),(lr+.0007,0),(lr-.002,0)]
    n=len(prof); L=lathe('Lid '+k,prof[::-1],lidm,e,288,lambda i,j:1); L.location=(0,0,lz)
    if pop: L.location=pop[0]; L.rotation_euler=[math.radians(a) for a in pop[1]]
    return e
bgm,_=mat('Backdrop',BG,.9); g=[]
for j in range(33):
    t=j/32
    y,z=((-3+3.5*t/.5,0) if t<.5 else (.5+.5*math.sin(math.pi*(t-.5)),.5-.5*math.cos(math.pi*(t-.5))) if t<.999 else (1,4)); g+=[(-6,y,z),(6,y,z)]
mesh('Backdrop',g,[(2*j,2*j+1,2*j+3,2*j+2) for j in range(32)],bgm)
def light(n,loc,to,e,size,col=(1,1,1)):
    d=bpy.data.lights.new(n,'AREA'); d.energy=e; d.size=size; d.color=col; o=bpy.data.objects.new(n,d); sc.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
w=bpy.data.worlds.new('World'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
light('Key',(-.9,-1.0,1.25),(0,0,.05),17,.16); light('Softbox',(.9,-.9,.5),(0,0,.06),4,.6)
cam=bpy.data.cameras.new('Camera'); co=bpy.data.objects.new('Camera',cam); sc.collection.objects.link(co); sc.camera=co
def shoot(loc,to,lens,x,y): co.location=loc; co.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cam.lens=lens; sc.render.resolution_x=x; sc.render.resolution_y=y
if SHOT=='lineup':
    for i,k in enumerate(K): jar(k,((i-2.5)*.099,[0,-.022,.012,-.012,.01,-.02][i],0),(0,0,[-7,5,3,-4,6,-5][i]-(i-2.5)*3.2))
    shoot((0,-1.5,.15),(0,0,.092),82,1800,1012)
else:
    jar(SHOT,(0,0,0),(0,0,-3 if SHOT in('kimchi','kraut','kvas') else 3)); z=.107 if SHOT=='kombucha' else .078
    shoot((0,-1.5,z+.06),(0,0,z),212,1080,1350)
sc.render.engine='CYCLES'; cy=sc.cycles; cy.samples=int(SAMP); cy.use_denoising=True; cy.max_bounces=14; cy.transmission_bounces=12
pr=bpy.context.preferences.addons['cycles'].preferences
for t in('OPTIX','CUDA'):
    try:
        pr.compute_device_type=t; pr.get_devices(); ok=[d for d in pr.devices if d.type==t]
        if ok:
            for d in pr.devices:d.use=d.type==t
            cy.device='GPU'; print('GPU',t); break
    except Exception as ex: print(t,ex)
sc.view_settings.view_transform='Standard'; sc.render.resolution_percentage=int(PCT); sc.render.filepath=f'{HERE}/renders/{D}-{SHOT}.png'
bpy.ops.render.render(write_still=True)
if int(PCT)==100: bpy.ops.wm.save_as_mainfile(filepath=f'{HERE}/renders/{D}-{SHOT}.blend',relative_remap=True)
