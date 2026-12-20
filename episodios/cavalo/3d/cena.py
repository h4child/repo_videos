import bpy, math, random, json, sys
argv = sys.argv[sys.argv.index("--")+1:]
FPS = int(argv[0]); RX = int(argv[1]); RY = int(argv[2]); OUT = argv[3]
ENGINE = argv[4] if len(argv) > 4 else "EEVEE"
TIM = json.load(open("/home/user/work/audio/timing.json"))
ST = TIM["starts"]; DU = TIM["durs"]; T = TIM["total"]
ENV = json.load(open(f"/home/user/work/blend/env{FPS}.json"))
random.seed(7)
NF = int(T*FPS)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = NF
sc.render.resolution_x = RX; sc.render.resolution_y = RY; sc.render.resolution_percentage = 100
sc.render.image_settings.file_format = "PNG"
if ENGINE == "EEVEE":
    sc.render.engine = "BLENDER_EEVEE"
    sc.eevee.taa_render_samples = 8
    sc.eevee.use_gtao = True
elif ENGINE == "CYCLES":
    sc.render.engine = "CYCLES"; sc.cycles.samples = 24; sc.cycles.use_denoising = True
else:
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.display.shading.light = "STUDIO"; sc.display.shading.color_type = "MATERIAL"
    sc.display.shading.show_cavity = True; sc.display.shading.show_shadows = True
def F(t): return max(1, int(round(t*FPS))+1)
def sm(x):
    x = max(0, min(1, x)); return x*x*(3-2*x)
def lerp(a, b, x): return a+(b-a)*x

def mat(name, col, rough=0.85, alpha=1.0, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Alpha"].default_value = alpha
    if emit > 0:
        b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = emit
    m.diffuse_color = (*col, alpha)
    if alpha < 1: m.blend_method = "BLEND"; m.shadow_method = "NONE" if hasattr(m, "shadow_method") else None
    return m
def assign(o, m): o.data.materials.append(m); return o
def prim(kind, loc=(0,0,0), scale=(1,1,1), rot=(0,0,0), m=None, parent=None, **kw):
    if kind == "sphere": bpy.ops.mesh.primitive_uv_sphere_add(location=loc, segments=24, ring_count=14, radius=1)
    elif kind == "cube": bpy.ops.mesh.primitive_cube_add(location=loc, size=2)
    elif kind == "cyl": bpy.ops.mesh.primitive_cylinder_add(location=loc, radius=1, depth=2, vertices=20)
    elif kind == "cone": bpy.ops.mesh.primitive_cone_add(location=loc, radius1=1, depth=2, vertices=16)
    o = bpy.context.active_object; o.scale = scale; o.rotation_euler = rot
    if kind != "cube": bpy.ops.object.shade_smooth()
    if m: assign(o, m)
    if parent: o.parent = parent
    return o
def key(o, f, loc=None, rot=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=f)
    if scale is not None: o.scale = scale; o.keyframe_insert("scale", frame=f)
def empty(name, loc=(0,0,0)):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = loc; return e

SKIN = mat("pele", (0.85, 0.64, 0.5)); MOUTH = mat("boca", (0.35, 0.03, 0.03), 0.5)
EYE = mat("olho", (0.02, 0.02, 0.02), 0.3)
MUD = mat("lama", (0.09, 0.055, 0.03), 0.95); GRASS = mat("capim", (0.2, 0.3, 0.08))
HORSE = mat("cavalo", (0.45, 0.26, 0.12), 0.8, alpha=0.3); HORSE_SOLID = mat("cavalo_s", (0.4, 0.22, 0.1), 0.8)
PAPER = mat("papel", (0.9, 0.87, 0.75), 0.9, alpha=0.3)
GREEN = mat("verde", (0.2, 0.28, 0.14)); BLUE = mat("azul", (0.1, 0.2, 0.5)); GREY = mat("cinza", (0.3, 0.3, 0.32))
METAL = mat("metal", (0.55, 0.55, 0.6), 0.35); WOOD = mat("madeira", (0.3, 0.17, 0.08)); DARK = mat("escuro", (0.05, 0.04, 0.03))
GLOW = mat("brilho", (1.0, 0.8, 0.2), 0.3, emit=12.0); BAG = mat("saco", (0.45, 0.38, 0.25))

# ground with noise relief
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0))
g = bpy.context.active_object
bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.subdivide(number_cuts=120); bpy.ops.object.mode_set(mode="OBJECT")
tex = bpy.data.textures.new("n", "CLOUDS"); tex.noise_scale = 1.4
d = g.modifiers.new("d", "DISPLACE"); d.texture = tex; d.strength = 0.12; d.mid_level = 0.5
assign(g, MUD)
for _ in range(260):  # grass tufts
    x, y = random.uniform(-14, 14), random.uniform(-9, 5)
    if abs(x) < 1.8 and abs(y) < 1: continue
    for k in range(3):
        prim("cone", (x+random.uniform(-.08, .08), y+random.uniform(-.08, .08), .12), (.02, .02, .14), (random.uniform(-.3, .3), random.uniform(-.3, .3), 0), GRASS)
for _ in range(40):  # rocks
    prim("sphere", (random.uniform(-12, 12), random.uniform(-8, 4), .05), (random.uniform(.08, .25),)*2+(.1,), (0, 0, random.random()), GREY)
for k in range(9):  # barbed wire posts + wire
    x = -3.0+k*0.9; prim("cyl", (x, 1.4, .45), (.03, .03, .45), m=WOOD)
for z in (.35, .7): prim("cyl", (-3.0+4*.9, 1.4, z), (.012, .012, 4.1), (0, math.pi/2, 0), DARK)
# trench + sandbags (left)
prim("cube", (-4.6, 0.55, -.3), (1.6, 1.0, .4), m=DARK)
for k in range(6): prim("sphere", (-5.3+k*.38, 0.0, .16), (.2, .13, .12), (0, 0, random.uniform(-.2, .2)), BAG)
for k in range(5): prim("sphere", (-5.1+k*.38, 0.0, .38), (.2, .13, .12), (0, 0, random.uniform(-.2, .2)), BAG)

# horse (lying, legs up)
hz = 0.62
body = prim("sphere", (0, 0, hz), (1.3, .55, .6), m=HORSE)
legs = []
for lx, ly in ((-.8, .25), (-.45, -.25), (.55, .25), (.9, -.2)):
    legs.append(prim("cyl", (lx, ly, hz+.9), (.07, .07, .6), (random.uniform(-.2, .2), random.uniform(-.2, .2), 0), HORSE_SOLID))
    prim("sphere", (lx, ly, hz+1.5), (.09, .09, .07), m=DARK)
neck = prim("cyl", (1.45, 0, hz+.1), (.2, .2, .5), (0, math.radians(60), 0), HORSE_SOLID)
head = prim("sphere", (1.95, 0, hz-.15), (.42, .17, .17), (0, math.radians(-20), 0), HORSE_SOLID)
prim("sphere", (2.2, .08, hz-.2), (.03, .03, .03), m=DARK)
prim("cone", (1.7, .1, hz+.25), (.05, .05, .12), m=HORSE_SOLID); prim("cone", (1.7, -.1, hz+.25), (.05, .05, .12), m=HORSE_SOLID)
prim("cone", (-1.5, 0, hz), (.1, .1, .4), (0, math.radians(95), 0), DARK)
body_obj = body

def person(name, base, tunic, helm, faceyaw=0.0, spike=False, kepi=False):
    root = empty(name, base); root.rotation_euler = (0, 0, faceyaw)
    parts = {}
    parts["torso"] = prim("cyl", (0, 0, .85), (.17, .12, .28), m=tunic, parent=root)
    parts["hip"] = prim("sphere", (0, 0, .55), (.17, .12, .12), m=tunic, parent=root)
    head = prim("sphere", (0, 0, 1.3), (.13, .13, .15), m=SKIN, parent=root); parts["head"] = head
    for sx in (-.045, .045): prim("sphere", (sx, -.115, 1.33), (.018, .01, .022), m=EYE, parent=root)
    parts["mouth"] = prim("sphere", (0, -.122, 1.25), (.04, .012, .004), m=MOUTH, parent=root)
    prim("sphere", (0, 0, 1.38), (.16, .16, .1), m=helm, parent=root)
    prim("cyl", (0, 0, 1.345), (.2, .2, .01), m=helm, parent=root)
    if spike: prim("cone", (0, 0, 1.52), (.015, .015, .07), m=METAL, parent=root)
    parts["armL"] = prim("cyl", (-.23, 0, .85), (.045, .045, .27), (0, math.radians(8), 0), tunic, root)
    parts["armR"] = prim("cyl", (.23, 0, .85), (.045, .045, .27), (0, math.radians(-8), 0), tunic, root)
    parts["legL"] = prim("cyl", (-.07, 0, .26), (.06, .06, .28), m=GREY, parent=root)
    parts["legR"] = prim("cyl", (.07, 0, .26), (.06, .06, .28), m=GREY, parent=root)
    return root, parts

# hero inside horse (seated)
hero, hp = person("heroi", (0, 0.0, 0.0), GREEN, GREEN)
hero.location = (0.15, 0, 0.0); hero.scale = (1, 1, 0.88)
for k in ("legL", "legR"): hp[k].rotation_euler = (math.radians(80), 0, 0); hp[k].location.y = -.28; hp[k].location.z = .5
rifle = prim("cyl", (1.0, -0.05, hz+.05), (.9, .025, .025), (0, math.radians(90), 0), WOOD)
rifle.rotation_euler = (0, math.radians(90), 0)
# friend behind sandbags
friend, fp = person("amigo", (-4.5, 0.45, 0.0), BLUE, BLUE, faceyaw=math.radians(-20))
for k in ("legL", "legR"): fp[k].scale = (.06, .06, .0001)
# enemy
enemy, ep = person("inimigo", (8, 0.1, 0), GREY, GREY, faceyaw=math.radians(90), spike=True)
erifle = prim("cyl", (-.28, -.25, .95), (.025, .025, .6), (math.radians(90), 0, 0), WOOD, enemy)
ebay = prim("cone", (-.28, -.9, .95), (.02, .02, .13), (math.radians(90), 0, 0), METAL, enemy)  # points -y local
enemy.rotation_euler = (0, 0, math.radians(90))
# phone wire
wire = prim("cyl", (-2.2, 0.35, .04), (.012, .012, 1.8), (0, math.radians(90), 0), GLOW)
pulses = [prim("sphere", (0, 0.35, .07), (.07, .07, .07), m=GLOW) for _ in range(4)]
for p in pulses: key(p, 1, loc=(100, 0, 0))
# bullets
BUL = mat("bala", (1, .9, .5), .3, emit=20)
bt = 0.2
while bt < T-0.5:
    z = random.uniform(.25, 1.7); y = random.uniform(-.9, -.35) if random.random() < .5 else random.uniform(.9, 1.2)
    b = prim("sphere", (14, y, z), (.28, .012, .012), m=BUL)
    key(b, F(bt), loc=(14, y, z)); key(b, F(bt+.35), loc=(-14, y, z)); key(b, F(bt+.36), loc=(60, y, z))
    for fc in b.animation_data.action.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = "LINEAR"
    bt += random.uniform(.5, 1.1)

# lighting + world
sun = bpy.data.lights.new("sol", "SUN"); sun.energy = 3.0; sun.color = (1, .82, .62)
so = bpy.data.objects.new("sol", sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(55), 0, math.radians(-35))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs["Strength"].default_value = 1.0
bg.inputs["Color"].default_value = (.55, .45, .4, 1); bg.inputs["Color"].keyframe_insert("default_value", frame=1)
bg.inputs["Color"].default_value = (.05, .06, .15, 1); bg.inputs["Color"].keyframe_insert("default_value", frame=F(ST[8]-0.4))
bg.inputs["Color"].default_value = (.05, .06, .15, 1); bg.inputs["Color"].keyframe_insert("default_value", frame=F(ST[9]))
bg.inputs["Color"].default_value = (.55, .45, .4, 1); bg.inputs["Color"].keyframe_insert("default_value", frame=F(ST[9]+1.0))
moon = prim("sphere", (-9, 12, 8), (.9, .9, .9), m=mat("lua", (1, 1, .85), .3, emit=3)); key(moon, 1, loc=(-9, 12, -50)); key(moon, F(ST[8]-.4), loc=(-9, 12, 7)); key(moon, F(ST[9]), loc=(-9, 12, 7)); key(moon, F(ST[9]+1.0), loc=(-9, 12, -50))

# swap horse -> paper (twist at line index 8)
body_obj.data.materials[0] = HORSE
key_swap_frame = F(ST[8])
def set_mat_at(frame, m_):
    pass
# dead horse shown with brown, paper shown by tinting: animate base color
bc = HORSE.node_tree.nodes["Principled BSDF"].inputs["Base Color"]
bc.default_value = (.45, .26, .12, 1); bc.keyframe_insert("default_value", frame=F(ST[8])-1)
bc.default_value = (.92, .88, .75, 1); bc.keyframe_insert("default_value", frame=F(ST[8])+4)
for fc in HORSE.node_tree.animation_data.action.fcurves: pass

# animation: speaker, gestures, lip-sync
def speaker(f):
    t = (f-1)/FPS
    for i in range(10):
        if ST[i] <= t < ST[i]+DU[i]: return i
    return -1
for f in range(1, NF+1):
    t = (f-1)/FPS; e = ENV[min(f-1, len(ENV)-1)]; i = speaker(f)
    hs = fs = 0.0
    if i >= 0:
        if i in (1, 4): fs = e
        else: hs = e
    hp["mouth"].scale = (.04, .012, .004+.05*hs); hp["mouth"].keyframe_insert("scale", frame=f)
    fp["mouth"].scale = (.04, .012, .004+.05*fs); fp["mouth"].keyframe_insert("scale", frame=f)
    # gestures
    hp["head"].rotation_euler = (math.radians(4*math.sin(t*2.3)), 0, math.radians(8*math.sin(t*1.7))); hp["head"].keyframe_insert("rotation_euler", frame=f)
    hp["armR"].rotation_euler = (math.radians(35*math.sin(t*3.1)*(1 if i in (0, 2, 3, 5, 8, 9) else .2)), 0, math.radians(-8)); hp["armR"].keyframe_insert("rotation_euler", frame=f)
    fp["armR"].rotation_euler = (math.radians(70+40*math.sin(t*6)*(1 if i in (1, 4) else .3)), 0, math.radians(-8)); fp["armR"].keyframe_insert("rotation_euler", frame=f)
    fp["head"].rotation_euler = (0, 0, math.radians(6*math.sin(t*2.9))); fp["head"].keyframe_insert("rotation_euler", frame=f)
    fp["torso"].location.z = .85+.012*math.sin(t*5); fp["torso"].keyframe_insert("location", frame=f)
    # enemy path
    if t < ST[5]: ex, ey = 9.0, 0.1
    elif t < ST[6]: x = sm((t-ST[5])/(DU[5]+.1)); ex, ey = lerp(8.0, 2.35, x), lerp(.1, 0.55, x)
    elif t < ST[8]: ex, ey = 2.35, 0.55
    else: x = sm((t-ST[8]-1.2)/5.0); ex, ey = lerp(2.35, 9.0, x), lerp(.55, .1, x)
    walking = (ST[5] <= t < ST[6]) or (t >= ST[8]+1.2 and ex < 8.9)
    enemy.location = (ex, ey, .03*abs(math.sin(t*7)) if walking else 0)
    yaw = 90 if t < ST[8]+.9 else (90 + 180*sm((t-ST[8]-.9)/.8))
    enemy.rotation_euler = (0, 0, math.radians(yaw)); enemy.keyframe_insert("location", frame=f); enemy.keyframe_insert("rotation_euler", frame=f)
    sw = math.sin(t*7)*(.6 if walking else 0)
    ep["legL"].rotation_euler = (sw, 0, 0); ep["legR"].rotation_euler = (-sw, 0, 0)
    ep["legL"].keyframe_insert("rotation_euler", frame=f); ep["legR"].keyframe_insert("rotation_euler", frame=f)
    poke = 0.0
    if ST[6] <= t < ST[7]: poke = max(0, math.sin((t-ST[6])*5.5))
    erifle.location = (-.28, -.25-poke*.45, .95-poke*.1); erifle.keyframe_insert("location", frame=f)
    ebay.location = (-.28, -.9-poke*.45, .95-poke*.1); ebay.keyframe_insert("location", frame=f)
    ep["head"].rotation_euler = (0, 0, math.radians(15*math.sin(t*1.3))); ep["head"].keyframe_insert("rotation_euler", frame=f)
    # wire pulses
    active = (ST[3] <= t < ST[4]) or t >= ST[9]
    for k, p in enumerate(pulses):
        ph = ((t*.9+k/4) % 1)
        p.location = (lerp(.7, -4.1, ph) if active else 100, .35, .07); p.keyframe_insert("location", frame=f)
    # hero breath hold (line 6): tiny shake otherwise breathing
    hero.scale = (1, 1, .88+(.004 if i != 6 else 0)*math.sin(t*9)); hero.keyframe_insert("scale", frame=f)

# camera: orbit pivot
pivot = empty("pivo"); aim = empty("alvo")
cam_d = bpy.data.cameras.new("cam"); cam_d.lens = 20; cam_d.sensor_fit = "VERTICAL"; cam_d.sensor_width = 36
co = bpy.data.objects.new("cam", cam_d); sc.collection.objects.link(co); sc.camera = co; co.parent = pivot
tc = co.constraints.new("TRACK_TO"); tc.target = aim; tc.track_axis = "TRACK_NEGATIVE_Z"; tc.up_axis = "UP_Y"
KX = [0.7, -2.1, 0.6, -.9, -2.1, 0.9, 0.9, 0.7, 0.7, 0.7]
KR = [5.2, 7.6, 5.6, 6.4, 7.6, 6.0, 4.4, 4.4, 5.8, 5.2]
KH = [1.7, 1.5, 1.6, 1.4, 1.5, 1.5, 1.2, 1.2, 1.6, 1.7]
def segidx(t):
    for i in range(10):
        if t < ST[i]+DU[i]+.15: return i
    return 9
def camp(t):
    i = segidx(t); p = max(i-1, 0)
    x = sm((t-ST[i])/1.2) if i > 0 else 1.0
    px, R, H = lerp(KX[p], KX[i], x), lerp(KR[p], KR[i], x), lerp(KH[p], KH[i], x)
    if t > T-1.2:
        y = sm((t-(T-1.2))/1.2); px, R, H = lerp(px, KX[0], y), lerp(R, KR[0], y), lerp(H, KH[0], y)
    yaw = 52*math.sin(2*math.pi*t/T)
    if ST[7] <= t < ST[9]+2: yaw += 360*sm((t-ST[7])/(ST[9]+2-ST[7]))
    elif t >= ST[9]+2: yaw += 360
    return px, R, H, yaw
for f in range(1, NF+1):
    t = (f-1)/FPS; px, R, H, yaw = camp(t)
    sh = .012*math.sin(t*31)+.01*math.sin(t*17)
    pivot.location = (px, .3, .7+sh); pivot.rotation_euler = (0, 0, math.radians(yaw)); co.location = (0, -R, H-.7+sh)
    aim.location = (px, .3, .75)
    for o, a in ((pivot, "location"), (pivot, "rotation_euler"), (co, "location"), (aim, "location")): o.keyframe_insert(a, frame=f)
sc.frame_set(1)
sc.render.filepath = OUT
bpy.ops.wm.save_as_mainfile(filepath="/home/user/work/blend/cena.blend")
print("OK frames", NF)
