"""Miriandhoo | December 2023. Geometry in metres. Run from project root."""
import bpy, random, os, sys, json
import numpy as np
from mathutils import Vector as V, Matrix, Euler
from math import *
from device import device
from pathlib import Path

root = Path.cwd()
bpy.ops.wm.read_factory_settings(use_empty=True)
assert not bpy.data.filepath and not bpy.data.objects and not bpy.data.meshes and not bpy.data.libraries
print('Empty Blender scene verified',flush=True)
s = device()
s.render.resolution_percentage = 100
s.render.resolution_x = 2560
s.render.resolution_y = 1440
s.cycles.samples = 64
s.cycles.use_denoising = True
s.cycles.max_bounces = 9
s.cycles.transparent_max_bounces = 14
s.cycles.sample_clamp_indirect = 8
s.view_settings.look = "AgX - Medium High Contrast"
s.view_settings.exposure = 0.12
s.render.image_settings.file_format = "PNG"
s.render.fps = 24
s.render.film_transparent = False
s.render.use_persistent_data = True
rng = random.Random(122023)
U = rng.uniform
pick = rng.choice
tau = 2 * pi
I = Matrix.Identity(4)


def T(x=0, y=0, z=0, a=0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, "Z")


def R(a, axis="X"):
    return Matrix.Rotation(a, 4, axis)


def color(c):
    if not isinstance(c, str):
        return (*c, 1)
    return (*[(i / 255) ** 2.2 for i in bytes.fromhex(c)], 1)


def obj(n, d, col=None):
    o = bpy.data.objects.new(n, d)
    (col or coll).objects.link(o)
    return o


def group(name):
    global coll
    coll = bpy.data.collections.new(name)
    s.collection.children.link(coll)


group("01   /   Daylight")


def node(typ, x=0, y=0, **kw):
    o = nt.nodes.new("ShaderNode" + typ)
    o.location = (x, y)
    for k, v in kw.items():
        o.inputs[k.replace("_", " ")].default_value = v
    return o


def link(a, b, sock, out=0):
    nt.links.new(a.outputs[out], b.inputs[sock])


def mat(name, c, rough=0.48, metal=0, tex=None, sc=(1, 1, 1), bump=0.002, emit=0):
    global nt, bs, noise, tc
    m = bpy.data.materials.new(name)
    m.diffuse_color = color(c)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    bs = node("BsdfPrincipled", 200, 0, Base_Color=color(c), Roughness=rough, Metallic=metal)
    out = node("OutputMaterial", 700, 0)
    link(bs, out, 0)
    if emit:
        bs.inputs["Emission Color"].default_value = color(c)
        bs.inputs["Emission Strength"].default_value = emit
    if tex:
        tc = node("TexCoord", -1070, 0)
        mul = node("VectorMath", -850, 0)
        mul.operation = "MULTIPLY"
        mul.inputs[1].default_value = sc
        link(tc, mul, 0, "Object")
        noise = node("TexNoise", -620, 0, Scale=1, Detail=5, Roughness=0.64, Distortion=0.32)
        link(mul, noise, 0)
        ramp = node("ValToRGB", -340, 40)
        el = ramp.color_ramp.elements
        el[0].position = 0.26
        el[1].position = 0.75
        el[0].color = color(c)
        el[1].color = color(tex)
        link(noise, ramp, 0)
        link(ramp, bs, 0)
        bp = node("Bump", -70, -180, Strength=0.55, Distance=bump)
        link(noise, bp, "Height")
        link(bp, bs, "Normal")
    return m


def glassmat(name, base, rough, refl=1.46, trans=(0.94, 0.98, 0.98)):
    m = mat(name, base, rough)
    out = next(o for o in nt.nodes if o.type == "OUTPUT_MATERIAL")
    mix = node("MixShader", 482, 100)
    tr = node("BsdfTransparent", 170, 260, Color=(*trans, 1))
    f = node("Fresnel", -60, 410, IOR=refl)
    link(f, mix, 0)
    link(tr, mix, 1)
    link(bs, mix, 2)
    link(mix, out, 0)
    bs.inputs["Metallic"].default_value = 1
    return m


glass = glassmat("Low iron • sliding panels", "fafafa", 0.035)
mirror = mat("Silvered mirror", "edeff0", 0.038, 1)


def liquid(name, sc, b):
    m = glassmat(name, "f2fcff", 0.058, 1.333, (0.85, 0.97, 1))
    co = node("TexCoord", -1050, -40)
    v = node("VectorMath", -850, 0)
    v.operation = "MULTIPLY"
    v.inputs[1].default_value = sc
    link(co, v, 0, "Object")
    n = node("TexNoise", -620, -40, Scale=1, Detail=4, Roughness=0.53, Distortion=0.22)
    link(v, n, 0)
    bp = node("Bump", -250, 0, Distance=b, Strength=0.65)
    link(n, bp, "Height")
    link(bp, bs, "Normal")
    link(bp, next(o for o in nt.nodes if o.type == "FRESNEL"), "Normal")
    mix = next(o for o in nt.nodes if o.type == "MIX_SHADER")
    ray = node("LightPath", -240, 790)
    ref = node("BsdfRefraction", 0, 615, Color=(0.52, 0.951, 0.996, 1), Roughness=0.049, IOR=1.333)
    link(bp, ref, "Normal")
    tr = next(o for o in nt.nodes if o.type == "BSDF_TRANSPARENT")
    lens = node("MixShader", 304, 470)
    link(ray, lens, 0, "Is Camera Ray")
    link(tr, lens, 1)
    link(ref, lens, 2)
    link(lens, mix, 1)
    bs.inputs["Roughness"].default_value = 0.092
    bs.inputs["Base Color"].default_value = (0.52, 0.743, 0.879, 1)
    return m


sea = liquid("Indian Ocean • ripples", (1.75, 4, 0.1), 0.103)
pool = liquid("Pool • sheltered", (5, 8, 0.1), 0.016)
steel = mat("Brushed stainless", "bac5c5", 0.23, 0.85)
brass = mat("Patinated brass", "bc9154", 0.29, 0.77)
dark = mat("Powder coated iron", "252426", 0.4, 0.41)
black = mat("Ebonised oak", "211917", 0.33, 0, "50352b", (2, 40, 30))
cream = mat("Limestone plaster", "ebe9df", 0.68, 0, "fffef7", (42, 42, 42))
stone = mat("Travertine", "c8bdae", 0.38, 0, "f5f2ea", (1.4, 6, 8))
tile = mat("Lagoon mosaic", "338e9e", 0.34, 0, "a2ebdf", (4, 4, 2))
white = mat("Porcelain", "fffdf6", 0.19)
light = mat("Filament", "ffbe70", 0.2, 0, emit=8)
linen = mat("Cotton sateen", "e6e4df", 0.7, 0, "fffefa", (210, 189, 178), 0.00055)
bs.inputs["Sheen Weight"].default_value = 0.4
cloth = mat("Natural flax", "bfae95", 0.8, 0, "f4e9d6", (120, 120, 98), 0.00065)
teal = mat("Ocean linen", "25546a", 0.66, 0, "76b4bd", (170, 160, 150), 0.0007)
jade = mat("Celadon", "49958a", 0.21, 0, "9ce9d7", (8, 8, 5))
woods = [
    mat("Teak • " + str(i), a, 0.37, 0, b, (1.3, 42, 24), 0.0014)
    for i, (a, b) in enumerate(
        [("744125", "cf995e"), ("78472e", "d19663"), ("65361f", "bf8253"), ("673a29", "c78b58")]
    )
]
decks = [
    mat("Salt washed • " + str(i), a, 0.56, 0, b, (1.4, 34, 28))
    for i, (a, b) in enumerate([("86614a", "c59872"), ("7c5b45", "be9773"), ("734e39", "b98969")])
]
rib = mat("Fluted cedar", "69331a", 0.45, 0, "da9356", (36, 18, 1.2))
roof = mat("Shingles • ironwood", "442826", 0.68, 0, "97593a", (5, 13, 1), 0.009)


# Batched parts in local coordinates
def start(X=I):
    global xf, verts, faces, ids, mats, smooth
    xf = X
    verts = []
    faces = []
    ids = []
    mats = []
    smooth = []


def add(v, f, m, sm=False):
    if m not in mats:
        mats.append(m)
    off = len(verts)
    verts.extend(v)
    faces.extend([tuple(j + off for j in a) for a in f])
    ids.extend([mats.index(m)] * len(f))
    smooth.extend([sm] * len(f))


def finish(name, bev=0):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    for m in mats:
        me.materials.append(m)
    me.polygons.foreach_set("material_index", np.array(ids, dtype=np.int32))
    me.polygons.foreach_set("use_smooth", np.array(smooth, dtype=np.bool_))
    me.update()
    o = obj(name, me)
    o.matrix_world = xf
    if bev:
        b = o.modifiers.new("Soft edge", "BEVEL")
        b.width = bev
        b.segments = 3
        b.harden_normals = True
        b.use_clamp_overlap = False
        b.limit_method = "ANGLE"
        b.angle_limit = 0.65
    return o


def box(p, size, m, A=I):
    x, y, z = p
    u, v, w = (t / 2 for t in size)
    a = [(x + i, y + j, z + k) for k in (-w, w) for i, j in [(-u, -v), (u, -v), (u, v), (-u, v)]]
    add(
        a if A is I else [A @ V(t) for t in a],
        [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)],
        m,
    )


def grid(rows, m, sm=True, loop=False, rev=False):
    n = len(rows[0])
    f = []
    for j in range(len(rows) - 1):
        for i in range(n if loop else n - 1):
            a = j * n + i
            b = j * n + (i + 1) % n
            f.append((a, b, b + n, a + n)[:: -1 if rev else 1])
    add([p for r in rows for p in r], f, m, sm)


def lathe(p, profile, m, n=24, A=I, sy=1):
    h = A @ T(*p)
    grid(
        [
            [h @ V((r * cos(t * tau / n), sy * r * sin(t * tau / n), z)) for t in range(n)]
            for r, z in profile
        ],
        m,
        True,
        True,
    )


def cyl(p, r, h, m, n=20, A=I):
    lathe(p, [(0, -h / 2), (r, -h / 2), (r, h / 2), (0, h / 2)], m, n, A)


def rod(a, b, r, m, n=10, A=I, r2=None):
    a = V(a)
    b = V(b)
    d = b - a
    if d.length < 1e-6:
        return
    h = A @ T(*a) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()
    lathe((0, 0, 0), [(0, 0), (r, 0), (r2 or r, d.length), (0, d.length)], m, n, h)


def beam(a, b, w, h, m, A=I):
    d = V(b) - V(a)
    box(
        (0, 0, d.length / 2),
        (w, h, d.length),
        m,
        A @ T(*a) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4(),
    )


def line(points, r, m, A=I, n=8):
    for a, b in zip(points, points[1:]):
        rod(a, b, r, m, n, A)


def lamp(p, energy, size, X, c=(1, 0.73, 0.5), kind="POINT"):
    l = bpy.data.lights.new("Bounce", kind)
    l.energy = energy
    l.color = c
    if kind == "AREA":
        l.shape = "DISK"
        l.size = size
    else:
        l.shadow_soft_size = size
    o = obj("Indirect • " + kind, l)
    o.visible_glossy = False
    o.matrix_world = X @ T(*p)
    return o


def camera(name, X, p, q, l=28):
    d = bpy.data.cameras.new(name)
    o = obj(name, d)
    o.location = X @ V(p)
    o.rotation_euler = (X @ V(q) - o.location).to_track_quat("-Z", "Y").to_euler()
    d.lens = l
    d.clip_start = 0.025
    d.clip_end = 9000
    return o


def sky():
    global nt
    s.world = bpy.data.worlds.new("Trade wind • cloud light")
    s.world.use_nodes = True
    nt = s.world.node_tree
    nt.nodes.clear()
    co = node("TexCoord", -940)
    mp = node("Mapping", -718)
    mp.inputs["Rotation"].default_value[2] = 0.78
    link(co, mp, 0, "Generated")
    env = node("TexEnvironment", -470)
    env.image = bpy.data.images.load(str(root / "references/sky2.hdr"))
    env.image.pack()
    link(mp, env, 0)
    bg = node("Background", 10, 0, Strength=0.63)
    link(env, bg, 0)
    link(bg, node("OutputWorld", 300), 0)
    sun = bpy.data.lights.new("December • east", "SUN")
    sun.energy = 3.6
    sun.angle = 0.055
    sun.color = (1, 0.88, 0.73)
    o = obj("Sun", sun)
    o.rotation_euler = V((1, -0.49, 0.72)).to_track_quat("Z", "Y").to_euler()


sky()
# Coordinates from aerial, p6 rotated 180. North aligned to map.
S = 0.703
N = T(a=radians(-18))


def xy(u, v):
    return (S * (u - 530), S * (250 - v))


def loc(u, v, z=2.2, a=0):
    return N @ T(*xy(u, v), z, a)


H = loc(900, 77, 2.2, radians(-113))


def cushion(p, size, m, A=I, q=0.43, fold=0.009):
    # continuous superellipsoid with slight sewn gathers
    x, y, z = (a * 0.5 for a in size)
    B = A @ T(*p)

    def powr(a, b):
        return copysign(abs(a) ** b, a)

    rows = []
    for a in np.linspace(-pi / 2, pi / 2, 29):
        row = []
        for b in np.linspace(0, tau, 72, endpoint=False):
            u = powr(cos(a), q) * powr(cos(b), q)
            v = powr(cos(a), q) * powr(sin(b), q)
            dz = (
                fold
                * (sin(14 * u + 5 * v) + 0.48 * sin(27 * v - 6 * u) + 0.35 * sin(43 * u + 19 * v))
                * (0.18 + 0.82 * abs(v) ** 3)
            )
            row.append(B @ V((x * u, y * v, z * powr(sin(a), q) + dz)))
        rows.append(row)
    grid(rows, m, True, True)


def chair(B, fabric=cloth):
    for i in (-1, 1):
        for j in (-1, 1):
            rod((i * 0.25, j * 0.23, 0), (i * 0.204, j * 0.192, 0.43), 0.017, woods[2], 10, B, 0.028)
        rod((i * 0.206, -0.191, 0.31), (i * 0.24, -0.264, 0.82), 0.018, woods[2], 12, B)
        rod((i * 0.22, -0.23, 0.63), (i * 0.22, 0.18, 0.63), 0.018, woods[1], 12, B)
        rod((i * 0.22, 0.18, 0.63), (i * 0.22, 0.17, 0.4), 0.013, woods[1], 10, B)
    box((0, 0, 0.412), (0.47, 0.43, 0.056), black, B)
    box((0, 0, 0.463), (0.48, 0.45, 0.064), fabric, B)
    for z, w in [(0.735, 0.102), (0.813, 0.027)]:
        grid(
            [
                [B @ V((0.34 * sin(t), 0.105 - 0.38 * cos(t), zz)) for t in np.linspace(-0.85, 0.85, 23)]
                for zz in (z - w / 2, z + w / 2)
            ],
            woods[1],
        )


def pendant(p, size=1):
    B = T(*p) @ Matrix.Scale(size, 4)
    for i in range(14):
        a = i * tau / 14
        pts = [
            (r * cos(a + z * 2.4), r * sin(a + z * 2.4), z)
            for z, r in [(-0.26, 0.045), (-0.15, 0.07), (0, 0.143), (0.16, 0.055), (0.22, 0.028)]
        ]
        line(pts, 0.0045, brass, B, 6)
    lathe((0, 0, 0), [(0.001, -0.087), (0.046, -0.056), (0.052, 0.014), (0.021, 0.1)], light, 18, B)


def bed():
    start(H)
    box((1.65, 2.94, 0.65), (3.29, 0.21, 1.3), woods[1])
    box((1.65, 3.08, 0.79), (2.34, 0.15, 1.02), cloth)
    box((1.65, 4.19, 0.175), (1.93, 1.97, 0.29), black)
    box((1.65, 4.19, 0.365), (2.04, 2.14, 0.23), linen)
    for x in (0.18, 3.12):
        box((x, 3.24, 0.35), (0.61, 0.54, 0.55), black)
        box((x, 3.514, 0.393), (0.56, 0.018, 0.14), woods[2])
        box((x, 3.516, 0.54), (0.56, 0.019, 0.116), black)
    finish("146 • bedside joinery", 0.018)
    start(H)
    for j in range(3):
        for i in (-1, 1):
            cushion(
                (0, 0, 0),
                (0.99 - 0.094 * j, 0.288, 0.694 - 0.085 * j),
                linen,
                T(1.65 + i * (0.507 - 0.028 * j), 3.33 + j * 0.171, 0.846 - 0.045 * j, U(-0.05, 0.05))
                @ R(0.18 + j * 0.105),
                0.698,
                0.022,
            )
    # draped duvet with hanging hem and rolled return
    for y0, y1, w0, w1, offset in [(3.93, 5.48, -1.24, 1.24, 0), (3.872, 4.23, -1.246, 1.246, 0.053)]:
        rows = []
        for y in np.linspace(y0, y1, 77):
            row = []
            for u in np.linspace(w0, w1, 139):
                d = max(0, abs(u) - 0.972)
                e = max(0, y - 5.21)
                k = (d**3 + e**3) ** (1 / 3)
                z = (
                    0.577
                    + 0.023 * cos(u * 4)
                    - k**1.32 * 1.79
                    + 0.009 * sin(12 * u + 2 * y)
                    + 0.006 * sin(24 * u - 9 * y)
                    + 0.004 * sin(37 * y + u * 8)
                    + 0.024 * exp(-(((y - y0 - 0.05) / 0.051) ** 2))
                )
                row.append(
                    (
                        1.65 + u - copysign(0.482 * d * d / 0.27, u),
                        y - 0.482 * e * e / 0.27 + 0.015 * cos(u * 9),
                        z + offset,
                    )
                )
            rows.append(row)
        grid(rows, linen)
    o = finish("146 • Heavenly / turn-down")
    md = o.modifiers.new("Linen hem", "SOLIDIFY")
    md.thickness = 0.024
    start(H)
    for x, k in [(0.47, 1), (2.83, -1)]:
        line([(x, 3.08, 1.12), (x, 3.18, 1.41), (x + k * 0.09, 3.34, 1.43)], 0.012, brass)
        rod((x + k * 0.09, 3.34, 1.43), (x + k * 0.11, 3.395, 1.31), 0.033, brass)
    for x in [-0.06, 3.43]:
        cyl((x, 2.93, 1.91), 0.069, 0.246, dark)
        cyl((x, 2.93, 1.91), 0.064, 0.253, light)
    finish("146 • reading lights")


def barrel(B, length=16.32, y=4.16, w=9.9, h=2.32, rise=2.75, cover=roof):
    start(B)
    for dz, material in [(0, cover), (-0.113, woods[2])]:
        grid(
            [
                [(x, y + w * 0.5 * sin(a), h + rise * cos(a) + dz) for x in (-length / 2, length / 2)]
                for a in np.linspace(-1.5, 1.5, 49)
            ],
            material,
        )
    for x in np.linspace(-length / 2, length / 2, 19):
        grid(
            [
                [
                    (x + dx, y + w * 0.5 * sin(a), h + rise * cos(a) - r)
                    for dx, r in [(-0.052, 0.08), (-0.052, 0.265), (0.052, 0.265), (0.052, 0.08)]
                ]
                for a in np.linspace(-1.5, 1.5, 31)
            ],
            dark,
            True,
            True,
        )
    for a in np.linspace(-1.5, 1.5, 47):
        box((0, y + w * 0.5 * sin(a), h + rise * cos(a)), (length, 0.035, 0.028), cover)
    return finish("Vault • laminated ribs / tiles")


def shell(B, hero):
    barrel(B)
    start(B)
    for x in [-7.77, -3.98, 0.21, 4.1, 7.72]:
        for y in [0.43, 5.98, 9.75, 11.7]:
            cyl((x, y, -2.55), 0.158, 4.82, dark, 12)
            cyl((x, y, -2.07), 0.171, 0.27, black, 12)
        box((x, 6, -0.275), (0.27, 12, 0.27), black)
    for y in [0, 1.3, 6.99, 9.98, 12.05]:
        box((0, y, -0.18), (16, 0.16, 0.28), black)
    for x in [-7.95, -4.28, -0.7, 3.93, 7.95]:
        box((x, 6.9, 1.67), (0.16, 0.205, 3.34), woods[1])
        box((x, 1.36, 1.67), (0.15, 0.2, 3.34), dark)
    box((7.96, 6, 1.31), (0.16, 12.12, 2.72), cream)
    box((7.91, 4.14, 3), (0.16, 5.65, 0.79), cream)
    box((0, 6.94, 3.12), (16, 0.24, 0.43), dark)
    for x in [-8, 8]:
        grid([[(x, y, z) for y in (1.36, 6.95)] for z in (3.17, 4.56)], rib)
        grid(
            [
                [(x, 4.16 + 4.93 * sin(a), z) for z in (3.3, 2.32 + 2.75 * cos(a))]
                for a in np.linspace(-1.2, 1.2, 41)
            ],
            rib,
        )
    for y in [1.35, 6.94]:
        box((0, y, 3.941), (16, 0.16, 1.34), rib)
    for a, b in [(-8, -3.4), (-2.19, 8)]:
        box(((a + b) / 2, 1.34, 1.54), (b - a, 0.18, 3.1), cream)
    box((-2.795, 1.34, 2.837), (1.24, 0.2, 0.84), rib)
    for x in [-3.43, -2.16]:
        box((x, 1.34, 1.22), (0.12, 0.28, 2.44), woods[2])
    box(
        (-3.34 if hero else -2.795, 1.95 if hero else 1.34, 1.2),
        (0.08, 1.16, 2.4) if hero else (1.15, 0.08, 2.4),
        woods[1],
    )
    for x in np.arange(-7.95, 8, 0.18):
        if -3.5 < x < -2.08:
            continue
        box((x, 1.207, 1.55), (0.083, 0.081, 3.1), rib)
    for i in [-1, 1]:
        for j in range(19):
            x = 6.69 + i * 0.15 - j * 0.172
            box((x, 0.22, 1.48), (0.067, 0.127, 2.98), rib)
        if i < 0:
            break
    if not hero:
        box((-7.97, 4.13, 1.64), (0.1, 5.62, 3.28), cream)
        box((0, 4.12, -0.06), (16, 5.61, 0.12), woods[1])
        box((0, 6.6, 1.47), (15.88, 0.04, 2.96), black)
    for y in (0, 7.01):
        for j in range(10 if y == 0 else 37):
            a = y + 0.069 + j * 0.138
            cut = a > 10.03
            box((-4.33 if cut else 0, a, -0.05), (7.34 if cut else 16, 0.133, 0.09), pick(decks))
    box((3.68, 11.075, -1.18), (8.68, 2.1, 0.17), cream)
    for y in (10.08, 12.047):
        box((3.68, y, -0.58), (8.68, 0.151, 1.18), cream)
    for x in [-0.615, 7.82]:
        box((x, 11.06, -0.58), (0.155, 1.96, 1.18), cream)
    box((3.63, 11.065, -1.068), (8.31, 1.84, 0.064), tile)
    for j in range(4):
        box((-0.36 + j * 0.26, 11.06, -0.65 - j * 0.11), (0.275, 1.82, 0.91 - 0.22 * j), stone)
    finish("Deck • timber / piled frame / infinity trough", 0.006 if hero else 0)
    start(B)
    grid([[(-0.545, y, -0.026), (7.75, y, -0.026)] for y in (10.15, 11.98)], pool)
    for x1, x2 in [(-7.89, -4.36), (-4.2, -0.78), (-0.62, 3.83), (4.02, 7.86)]:
        for j in range(3):
            x = x1 + (x2 - x1) / 3 * j
            w = (x2 - x1) / 3
            if hero and j and x1 in [-7.89, -0.62, 4.02]:
                continue
            grid([[(x, 6.95, z), (x + w, 6.95, z)] for z in (0.023, 2.949)], glass)
            box((x, 6.952, 1.482), (0.034, 0.065, 2.96), dark)
    if hero:
        grid([[(-7.96, y, z) for y in (1.42, 6.9)] for z in (0.03, 3.18)], glass)
        for y in [1.46, 3.1, 5.25, 6.8]:
            box((-7.965, y, 1.6), (0.07, 0.068, 3.2), woods[1])
    for x in (-7.43, -6.86):
        line(
            [
                (x, 11.35, 0),
                (x, 11.35, 0.52),
                (x, 11.49, 0.72),
                (x, 11.71, 0.79),
                (x, 12.16, 0.75),
                (x, 12.35, 0.55),
                (x, 12.35, -3.4),
            ],
            0.028,
            steel,
        )
    for z in np.arange(-3.27, 0, 0.267):
        box((-7.145, 12.35, z), (0.62, 0.14, 0.038), steel)
    finish("Water • deck ladder / glazing")
    start(B)
    for x in (-3.76, -2.29):
        for i in (-1, 1):
            line(
                [
                    (x + i * 0.34, 9.67, 0.024),
                    (x + i * 0.34, 9.43, 0.31),
                    (x + i * 0.34, 11.25, 0.31),
                    (x + i * 0.34, 11.5, 0.024),
                ],
                0.025,
                dark,
            )
            rod((x + i * 0.34, 9.43, 0.31), (x + i * 0.34, 8.73, 0.74), 0.025, dark)
        box((x, 10.37, 0.35), (0.759, 1.798, 0.11), linen)
        box((0, 0, 0), (0.759, 0.89, 0.11), linen, T(x, 9.1, 0.589) @ R(-0.53))
        cyl((0, 0, 0), 0.097, 0.68, cloth, 20, T(x, 9.08, 0.747) @ R(pi / 2, "Y"))
    box((-3.021, 10.02, 0.35), (0.49, 0.51, 0.065), black)
    cyl((-3.021, 10.02, 0.175), 0.11, 0.35, black)
    finish("For two • loungers", 0.022 if hero else 0)


def interior():
    start(H)
    for j in range(31):
        y = 1.422 + (j + 0.5) * 0.18
        for a, b in [(-7.94, -6.91), (-5.29, 4.16)] if 3.4 < y < 5.02 else [(-7.94, 4.16)]:
            while a < b - 0.002:
                e = min(b, a + U(1.6, 3.69))
                box(((a + e) / 2, y, -0.046), (e - a - 0.001, 0.1788, 0.092), pick(woods))
                a = e
    for x in (-6.9, -5.3):
        box((x, 4.21, -0.064), (0.065, 1.67, 0.192), dark)
    for y in (3.41, 5.01):
        box((-6.1, y, -0.064), (1.67, 0.064, 0.192), dark)
    grid([[(x, y, 0.003) for x in (-6.9, -5.3)] for y in (3.41, 5.01)], glass)
    box((0.01, 4.18, 3.84), (15.99, 5.75, 0.13), woods[1])
    for y in np.arange(1.48, 7, 0.135):
        box((0, y, 3.746), (15.85, 0.092, 0.071), pick(woods))
    for x in np.linspace(-7.85, 7.85, 19):
        box((x, 4.15, 3.591), (0.127, 5.53, 0.25), dark)
    for x in (-7.9, -4.27, -0.75, 3.96, 7.85):
        box((x, 4.13, 3.195), (0.185, 5.6, 0.31), dark)
    for y in [1.6, 6.65]:
        box((0, y, 3.19), (15.8, 0.2, 0.32), black)
    box((1.63, 2.74, 1.64), (4.66, 0.17, 3.28), black)
    for x in np.arange(-0.674, 3.948, 0.067):
        box((x, 2.856, 1.62), (0.045, 0.058, 3.24), rib)
    for x in np.arange(-0.73, 3.65, 0.6):
        box((x + 0.236, 1.73, 1.46), (0.593, 0.56, 2.92), woods[0])
    for x in [-3.86, -1.72]:
        box((x, 2.17, 1.5), (0.83, 1.36, 3), woods[1])
        box((x, 2.867, 0.83), (0.795, 0.075, 1.58), black)
    box((-7.65, 5.47, 0.438), (0.56, 2.53, 0.876), black)
    box((-7.591, 5.55, 1.563), (0.097, 1.91, 1.1), dark)
    box((-7.534, 5.55, 1.56), (0.024, 1.87, 1.042), mirror)
    for x in [-7.74, -4.27, -0.63, 3.93, 7.77]:
        for i in range(2):
            grid(
                [
                    [
                        (
                            x + 0.52 * (k - 0.5) * (1.16 - z * 0.092),
                            6.66
                            + 0.06 * cos(k * 12 * pi + i * 0.15)
                            + i * 0.023
                            + 0.02 * sin(6 * z + k),
                            z + 0.012 * sin(8 * k),
                        )
                        for k in np.linspace(0, 1, 92)
                    ]
                    for z in np.linspace(0.045, 3.064, 18)
                ],
                linen if not i else cloth,
            )
    finish("146 • salon / oiled floor / sheer drapery")
    start(H)
    for x in (-5.87, -4.87):
        B = T(x, 2.066, 0) if x < -5 else T(x, 4.2, 0, -pi / 2)
        box((0, 0, 0.198), (2.52, 0.975, 0.204), black, B)
        for i in [-1, 1]:
            for j in [-1, 1]:
                box((i * 1.1, j * 0.41, 0.106), (0.086, 0.085, 0.21), woods[2], B)
        cushion((0, 0, 0.395), (2.44, 0.934, 0.26), cloth, B, 0.28)
        cushion((0, -0.372, 0.666), (2.4, 0.214, 0.64), cloth, B @ R(0.05), 0.25)
        for j in (-1, 1):
            cushion(
                (0, 0, 0),
                (0.518, 0.23, 0.529),
                teal,
                B @ T(j * 0.775, -0.151, 0.769, U(-0.23, 0.22)) @ R(0.28),
                0.61,
            )
    for x, y in [(-4.16, 3.53), (-6.98, 3.02)]:
        lathe(
            (x, y, 0),
            [
                (0.18, 0.01),
                (0.223, 0.054),
                (0.102, 0.14),
                (0.197, 0.24),
                (0.072, 0.34),
                (0.245, 0.439),
                (0.251, 0.486),
                (0, 0.493),
            ],
            black,
            40,
        )
    for x, y, r in [(-4.2, 2.977, 0.107), (-4.41, 2.986, 0.075)]:
        lathe(
            (x, y, 0),
            [(0.081, 0), (r, 0.14), (0.06, 0.39), (0.054, 0.407), (0.048, 0.41), (0.045, 0.32)],
            jade,
        )
    cyl((-2.34, 5.305, 0.76), 0.713, 0.068, black, 56)
    cyl((-2.34, 5.305, 0.371), 0.118, 0.732, dark)
    cyl((-2.34, 5.305, 0.026), 0.384, 0.05, dark)
    for a in [0, -pi / 2, pi / 2]:
        chair(T(-2.34, 5.305, 0, a) @ T(0, -0.974))
    pendant((-2.34, 5.305, 2.329))
    rod((-2.34, 5.305, 2.54), (-2.34, 5.305, 3.8), 0.009, dark)
    for x, y in [(1.61, 4.65), (-5.58, 4.46)]:
        cyl((x, y, 3.261), 0.025, 0.7, dark)
        cyl((x, y, 2.977), 0.104, 0.116, black)
        for i in range(3):
            box((0.517, 0, 0), (0.98, 0.147, 0.023), woods[1], T(x, y, 2.998, i * tau / 3) @ R(0.13))
    finish("146 • daybed / dining / fans")
    bed()
    start(H)
    for j in range(7):
        for k in range(10):
            box((4.429 + j * 0.535, 1.698 + k * 0.556, -0.041), (0.532, 0.553, 0.086), stone)
    for x in [4.106, 5.586, 7.845]:
        box((x, 2.095, 1.593), (0.093, 1.36, 3.19), stone)
    for x in [4.81, 6.74]:
        grid([[(u, 2.78, z) for u in (x - 0.663, x + 0.663)] for z in (0, 2.452)], glass)
        rod((x + 0.49, 2.793, 0.816), (x + 0.49, 2.793, 1.165), 0.017, steel)
    box((7.437, 4.694, 0.531), (0.785, 3.193, 0.628), woods[2])
    box((7.426, 4.694, 0.872), (0.845, 3.32, 0.091), stone)
    box((7.848, 4.69, 1.96), (0.06, 3.53, 1.44), woods[1])
    box((7.802, 4.69, 1.967), (0.041, 3.348, 1.277), mirror)
    for y in [3.884, 5.402]:
        lathe(
            (7.394, y, 0.917),
            [
                (0.099, 0.001),
                (0.201, 0.047),
                (0.202, 0.143),
                (0.192, 0.154),
                (0.183, 0.14),
                (0.145, 0.052),
                (0.024, 0.029),
                (0, 0.03),
            ],
            white,
            42,
            sy=1.34,
        )
        line([(7.69, y, 0.917), (7.69, y, 1.218), (7.51, y, 1.218), (7.51, y, 1.186)], 0.018, steel)
        for h in range(3):
            cyl((7.346, y + 0.387 + h * 0.072, 0.997), 0.031, 0.16, black, 12)
    lathe(
        (5.1, 4.79, 0),
        [
            (0.29, 0),
            (0.38, 0.13),
            (0.441, 0.533),
            (0.436, 0.586),
            (0.407, 0.598),
            (0.39, 0.575),
            (0.338, 0.292),
            (0.25, 0.108),
            (0, 0.106),
        ],
        white,
        72,
        sy=2.14,
    )
    line([(5.66, 4.45, 0), (5.66, 4.45, 0.843), (5.39, 4.45, 0.843), (5.39, 4.45, 0.78)], 0.024, steel)
    box((6.74, 1.695, 0.39), (0.43, 0.35, 0.73), white)
    lathe(
        (6.74, 2.118, 0.03),
        [(0.16, 0), (0.21, 0.34), (0.219, 0.394), (0.175, 0.401), (0.123, 0.25), (0, 0.214)],
        white,
        32,
        sy=1.43,
    )
    for x, y, k in [(4.18, 2.14, 1), (7.84, 9.04, -1)]:
        line([(x, y, 0.49), (x, y, 2.433), (x + k * 0.425, y, 2.433)], 0.021, steel)
        cyl((x + k * 0.425, y, 2.408), 0.155, 0.048, steel)
        cyl((x, y, 1.091), 0.053, 0.131, steel)
    finish("146 • rainfall / bath / vanities")
    lamp((1.48, 5.92, 2.86), 92, 3, H, (1, 0.886, 0.771), "AREA")
    lamp((-4.61, 5.17, 2.878), 97, 3, H, (1, 0.887, 0.776), "AREA")
    lamp((6, 4.87, 2.9), 77, 1.91, H, (1, 0.88, 0.72), "AREA")
    lamp((-2.34, 5.305, 2.22), 9, 0.18, H)


group("02   /   146     Heavenly")
shell(H, True)
interior()
cam = {}


def shot(n, *args):
    cam[n] = camera(n, *args)


shot("02 Bed", H, (5.13, 6.284, 1.334), (0.087, 4.33, 1.226), 26)
shot("03 Salon", H, (-7.265, 4.023, 1.467), (-1.687, 5.57, 1.046), 20)
shot("04 Horizon", H, (1.404, 3.732, 1.178), (0.247, 10.32, 1.139), 22)
shot("05 Bath", H, (3.221, 3.28, 1.681), (6.277, 5.83, 1.235), 21)
shot("06 Two", H, (-7.61, 7.631, 1.544), (-0.01, 11.961, 1.04), 30)
shot("07 146", H, (-12.4, 29, 5.35), (0, 6.8, 1.09), 34)
s.camera = cam["03 Salon"]


def save(file):
    for screen in bpy.data.screens:
        for a in screen.areas:
            if a.type == "VIEW_3D":
                v = a.spaces.active
                v.clip_end = 7000
                v.overlay.show_overlays = False
                v.region_3d.view_perspective = "CAMERA"
                v.shading.color_type = "MATERIAL"
                v.shading.light = "STUDIO"
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(filepath=str(root / file), compress=True)


if "sample" in sys.argv:
    start()
    box((0, 0, -2.217), (4000, 4000, 0.027), tile)
    box((0, 0, -0.017), (4000, 4000, 0.017), sea)
    finish("water test")
    save("validation/hero.blend")
    sys.exit(0)


# Coast, reef and vegetation follow the annotated and aerial surveys
def spline(controls, n=6, closed=False):
    pts = list(map(V, controls))
    L = len(pts)
    res = []
    for i in range(L if closed else L - 1):
        a, b, c, d = [pts[j % L if closed else max(0, min(L - 1, j))] for j in [i - 1, i, i + 1, i + 2]]
        for t in (np.arange(n) / n).tolist():
            res.append(
                b + 0.5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)))
            )
    if not closed:
        res.append(pts[-1])
    return res


sand = mat("Coral sand", "cfbc9f", 0.82, 0, "fff6de", (85, 85, 75), 0.003)
pathmat = mat("Packed sand", "c9b99d", 0.86, 0, "e8d8bd", (7, 8, 4), 0.012)
shore = [
    (280, 258),
    (292, 217),
    (334, 174),
    (399, 163),
    (469, 170),
    (536, 177),
    (637, 143),
    (713, 111),
    (754, 110),
    (778, 145),
    (781, 206),
    (742, 259),
    (681, 316),
    (650, 358),
    (551, 370),
    (463, 369),
    (401, 369),
    (355, 349),
    (307, 343),
    (292, 312),
]


def lagoon():
    group("03   /   Baa Atoll")
    contour = spline([xy(*p) for p in shore], 17, True)
    mid = V((0, 3))
    start(N)
    rows = []
    for extra, z in [(-13, 1.8), (-7, 1.79), (-3, 1.06), (0, 0.02), (2, -0.46), (9, -1.53)]:
        rows.append(
            [
                (
                    *tuple(
                        v + (v - mid).normalized() * (extra + 1.1 * sin(i * 0.51) + 0.43 * cos(i * 1.7))
                    ),
                    z,
                )
                for i, v in enumerate(contour)
            ]
        )
    grid(rows, sand, False, True)
    add(rows[0], [tuple(range(len(contour) - 1, -1, -1))], sand)
    finish("Beach • tidal berm")
    reef = mat("Patch reef / sunlit shelf", "033d48", 0.59, 0, "58e3cf", (0.16, 0.16, 0.2), 0.17)
    ramp = next(o for o in nt.nodes if o.type == "VALTORGB")
    ramp.color_ramp.elements[0].position = 0.28
    ramp.color_ramp.elements[1].position = 0.63
    e = ramp.color_ramp.elements.new(0.435)
    e.color = color("157a77")
    e = ramp.color_ramp.elements.new(0.535)
    e.color = color("35c8bb")
    # deeper shelf seen through water
    deep = mat("Reef wall", "02354d", 0.55, 0, "13879c", (0.042, 0.043, 0.01), 0.25)
    ocean = mat("Pelagic blue", "002542", 0.4, 0, "035481", (0.03, 0.03, 1), 0.19)
    shallows = mat("Lagoon • sun caustics", "49bcb8", 0.55, 0, "a0f3e0", (0.93, 0.84, 0.02), 0.06)
    start(N)
    # outer shoal
    for j, (w, h, z, m) in enumerate(
        [
            (4000, 4000, -9, ocean),
            (391, 174, -5, deep),
            (366, 154, -3.25, reef),
            (279, 117, -2.74, shallows),
        ]
    ):
        q = [
            (
                w * cos(a) * (1 + 0.018 * sin(a * 17) + 0.008 * cos(a * 73)),
                h * sin(a) * (1 + 0.08 * sin(7 * a) + 0.024 * sin(39 * a)) + 0.108 * w * cos(a),
                z,
            )
            for a in np.linspace(0, tau, 413, endpoint=False)
        ]
        add(q, [tuple(range(len(q)))], m)
    for i in range(6300):
        a = U(0, tau)
        d = U(0.42, 1)
        x = 359 * d * cos(a)
        y = 146 * d * sin(a) + x * 0.108
        if abs(x) < 151 and abs(y) < 70:
            continue
        if abs(x) > 272 or abs(y) > 0.8 * 98:
            m = pick([reef, deep, reef])
        elif rng.random() < 0.82:
            continue
        else:
            m = reef
        rr = U(0.16, 2.88)
        b = U(0.51, 1.37)
        ring = [
            (cos(a) * U(0.46, 1.42) * rr, sin(a) * U(0.6, 1.53) * rr * b)
            for a in np.linspace(0, tau, 13, endpoint=False)
        ]
        grid(
            [
                [(x + u * r, y + v * r, z + U(-0.16, 0.16)) for u, v in ring]
                for r, z in [(1.14, -3.45), (1, -2.61), (0.58, -2.43), (0.01, -2.32)]
            ],
            m,
            True,
            True,
        )
    finish("Bomboras • reef and sand bars")
    start(N)
    grid([[(x, y, 0) for x in (-4700, 4700)] for y in (-4700, 4700)], sea)
    finish("Sea • Fresnel")


lagoon()


# Jetty paths in aerial sheet frame, metres.
def route(a):
    return [V(xy(*p)) for p in a]


def unit(a):
    return V((cos(a), sin(a)))


Z = 2.2
origin = V(xy(900, 77)) + unit(radians(-113)) * (-2.8) + unit(radians(-23)) * (-4.6)
E = [origin]
angles = [radians(-113 - 2.41 * i) for i in range(14)]
for i in range(13):
    E.append(E[-1] + unit((angles[i] + angles[i + 1]) / 2) * 18.0)
landing = E[9].lerp(E[10], 0.28)
spine = spline(
    route(
        [
            (715, 262),
            (702, 270),
            (686, 274),
            (665, 278),
            (628, 284),
            (582, 292),
            (538, 299),
            (491, 305),
            (463, 305),
            (437, 304),
            (428, 289),
            (424, 269),
            (410, 261),
            (383, 261),
            (355, 263),
            (342, 268),
            (342, 281),
            (343, 294),
            (343, 303),
            (342, 309),
            (339, 309),
        ]
    ),
    9,
)
W = spline(
    route(
        [
            (320, 258),
            (239, 266),
            (154, 274),
            (111, 291),
            (74, 320),
            (58, 347),
            (86, 366),
            (137, 381),
            (188, 382),
            (242, 369),
            (280, 343),
            (309, 314),
        ]
    ),
    9,
)


def pier(points, width=2.66, lights=True, z=Z):
    start(N)
    dist = 0
    due = 1.6
    pp = 0
    for p, q in zip(points, points[1:]):
        d = q - p
        ang = atan2(d.y, d.x)
        B = T(*p, z, ang)
        box((d.length / 2, 0, -0.146), (d.length + 0.07, width - 0.09, 0.048), black, B)
        n = max(1, round(d.length / 0.19))
        dx = d.length / n
        for j in range(n):
            b = (j + 0.5) * dx
            box((b, 0, -0.059), (dx - 0.005, width, 0.116), pick(decks), B)
            if dist + b > pp:
                for k in (-1, 1):
                    cyl((b, k * (width / 2 - 0.19), -2.38), 0.113, 4.6, black, 10, B)
                    box((b, k * (width / 2 - 0.16), -0.241), (0.21, 0.276, 0.34), black, B)
                pp += 3.27
            if lights and dist + b > due:
                for k in (-1, 1):
                    y = k * (width / 2 - 0.103)
                    cyl((b, y, 0.36), 0.065, 0.72, black, 12, B)
                    cyl((b, y, 0.706), 0.058, 0.098, light, 12, B)
                    cyl((b, y, 0.8), 0.088, 0.1, black, 12, B)
                due += 8.9
        for k in (-1, 1):
            box((d.length / 2, k * (width / 2 - 0.165), -0.179), (d.length + 0.12, 0.13, 0.24), black, B)
            box(
                (d.length / 2, k * (width / 2 - 0.038), 0.029),
                (d.length + 0.03, 0.075, 0.061),
                decks[0],
                B,
            )
        dist += d.length
    finish("Ulin • pier / piles / edge lights")


def walk(points, w=3.15):
    start(N)
    rows = []
    for i, p in enumerate(points):
        v = (points[min(len(points) - 1, i + 1)] - points[max(i - 1, 0)]).normalized()
        rows.append([(*(p + j * V((-v.y, v.x)) * U(0.91, 1.12) * w / 2), 1.817) for j in (-1, 1)])
    grid(rows, pathmat, rev=True)
    finish("Footpath")


def replica(objects, X, sx=1):
    for orig in objects:
        o = obj(orig.name.split(".")[0], orig.data)
        o.matrix_world = X @ orig.matrix_world @ Matrix.Diagonal((sx, 1, 1, 1))


group("04   /   Sunrise • 133–146")
pier([E[0] - unit(angles[0]) * 3.56] + E + [E[-1] + unit(angles[-1]) * 7.6])
pier([landing, spine[0]], 3.12)
pier([E[0], E[0] + unit(angles[0] + pi / 2) * 4.64], 1.98, False)
start(H)
for y in np.arange(-3.38, 1.3, 0.138):
    for x in [-3.458, -2.194]:
        cyl((x, y, 0.005), 0.009, 0.004, steel, 8)
box((-2.8, 1.38, -0.127), (1.34, 0.315, 0.04), black)
box((-3.91, 1.109, 1.55), (0.65, 0.069, 0.286), black)
box((-3.37, 2.214, 1.11), (0.124, 0.295, 0.043), brass)
finish("Threshold")
font = bpy.data.curves.new("Inlaid brass", "FONT")
font.body = "146"
font.align_x = "CENTER"
font.align_y = "CENTER"
font.size = 0.242
font.extrude = 0.008
font.materials.append(brass)
o = obj("146", font)
o.matrix_world = H @ T(-3.91, 1.061, 1.55) @ R(pi / 2)
group("05   /   Standard water villa • linked")
shell(I, False)
proto = list(coll.objects)


def villa(p, a, sx=1):
    axis = unit(a + pi / 2)
    h = p + unit(a) * 2.8 * sx + axis * 4.59
    replica(proto, N @ T(*h, Z, a), sx)
    pier([p, p + 4.62 * axis], 1.84, False)


group("06   /   Sunrise • linked villas")
for i in range(1, len(E)):
    villa(E[i], angles[i])
group("07   /   Sunset • 101–116")
pier(W)


def arclen(pts):
    return [0] + list(np.cumsum([(a - b).length for a, b in zip(pts, pts[1:])]))


def interp(pts, L, t):
    i = max(0, min(len(L) - 2, int(np.searchsorted(L, t) - 1)))
    return pts[i].lerp(pts[i + 1], (t - L[i]) / (L[i + 1] - L[i]))


wl = arclen(W)
for u, v, num, flip in [(4, 44, 6, -1), (50, 84, 10, -1)]:
    for f in np.linspace(wl[u * 1 if u != 4 else 17], wl[v], num):
        p = interp(W, wl, f)
        d = interp(W, wl, f + 1) - p
        a = atan2(d.y, d.x) + (pi if flip == -1 else 0)
        villa(p, a, 0.902)
for o in proto:
    bpy.data.objects.remove(o, do_unlink=True)
group("08   /   Coconut walk")
walk(spine, 3.62)
upper = spline(
    route([(339, 260), (392, 234), (487, 247), (536, 252), (662, 222), (715, 204), (733, 189)]), 6
)
walk(upper)
walk(spline(route([(722, 196), (728, 222), (715, 262)])))
# landing steps
for p in [spine[0], W[0], W[-1]]:
    start(N)
    for j, r in enumerate([2.9, 2.52, 2.16]):
        cyl((*p, 1.864 + 0.128 * j), r, 0.14, decks[1], 40)
    finish("Landing")
print("west spans", wl[17], wl[44], wl[49], wl[82], flush=True)

shot("01 Atoll", loc(530, 250, 0), (385, -488, 418), (0, 0, 0), 35)
shot("08 Jetty", N, (*(E[0] + unit(angles[0]) * 0.85), 3.78), (*E[2], 3.22), 31)
if "water" in sys.argv:
    save("validation/water.blend")
    sys.exit(0)
group("09   /   Hawker • show kitchen")
K = loc(326, 305, 1.966, pi)
blue = mat("Sea paint • Hawker", "218e94", 0.45, 0, "51c4c5", (1, 6, 14))
glaze = [mat("Peranakan tile", c, 0.19) for c in ("2e5670", "184369", "497d94", "44738b", "719baa")]
mango = mat("Mango", "ffad21")
lime = mat("Lime", "9dad22")
chilli = mat("Red pepper", "be3521")
coffee = mat("Tea", "672f14", 0.11)
straw = mat("Woven abaca", "b8814b", 0.6, 0, "e3b276", (130, 120, 5))


def hawker():
    start(K)
    box((0, -0.03, -0.122), (17.46, 11.28, 0.232), cream)
    for x in np.arange(-8.1, 8.51, 1.08):
        for y in np.arange(-5.01, 5.54, 1.059):
            box((x, y, -0.018), (1.078, 1.057, 0.035), stone)
    box((0, -5.32, 1.72), (17.43, 0.19, 3.44), cream)
    box((0, -3.15, 1.73), (17.43, 0.19, 3.46), cream)
    for sign in [-1, 1]:
        box((sign * 8.58, -2.997, 1.79), (0.144, 5.21, 3.58), cream)
        for y in np.arange(-5.5, -0.43, 0.17):
            box((sign * 8.714, y, 1.787), (0.145, 0.099, 3.574), rib)
    for x in [-8.575, -5.145, -1.715, 1.715, 5.145, 8.575]:
        for y in [0.012, 5.371]:
            box((x, y, 1.701), (0.211, 0.22, 3.402), rib)
            for t in [-0.102, 0.102]:
                box((x + t, y, 1.666), (0.031, 0.278, 3.33), woods[2])
    for y in (-4.98, 0.024):
        box((0, y, 3.107), (17.41, 0.223, 0.484), cream)
    box((0, 5.39, 3.278), (18.196, 0.204, 0.236), woods[0])
    for x in np.arange(-9, 9.1, 0.228):
        box((x, 0, 3.507), (0.064, 12.63, 0.223), woods[1])
    box((0, 0, 3.672), (18.37, 12.84, 0.115), black)
    for x in [-7, -3.4, 0, 3.4, 7]:
        cyl((x, 2.66, 3.113), 0.017, 0.742, dark)
        cyl((x, 2.66, 2.815), 0.113, 0.14, dark)
        for i in range(3):
            box(
                (0.454, 0, 0),
                (0.89, 0.117, 0.031),
                woods[2],
                T(x, 2.66, 2.802, tau * i / 3 + 0.33) @ R(0.159),
            )
    finish("Hawker • open pavilion", 0.006)
    start(K)
    for x in np.arange(-8.37, 8.4, 0.156):
        for z in np.arange(0.1, 1.62, 0.156):
            box((x, -3.019, z), (0.153, 0.024, 0.153), pick(glaze))
    for x in [-5.76, 0, 5.76]:
        box((x, -0.342, 0.552), (4.69, 1.001, 1.072), black)
        box((x, -0.329, 1.118), (4.81, 1.16, 0.082), dark)
        for d in np.arange(-2.294, 2.33, 0.124):
            box((x + d, 0.177, 0.559), (0.088, 0.077, 1.041), pick(woods))
        for i in [-1, 1]:
            for y in np.arange(-0.78, 0.19, 0.124):
                box((x + i * 2.36, y, 0.559), (0.079, 0.091, 1.041), rib)
        box((x, -2.623, 0.45), (5.54, 0.743, 0.9), steel)
        for j in range(7):
            xx = x + 0.771 * (j - 3)
            box((xx, -2.223, 0.47), (0.738, 0.043, 0.841), steel)
            rod((xx - 0.14, -2.17, 0.8), (xx + 0.14, -2.17, 0.8), 0.016, dark)
        box((x, -2.58, 0.919), (5.64, 0.88, 0.081), stone)
    for x in [0, 5.76]:
        box((x, -1.072, 2.484), (3.85, 1.734, 0.383), steel)
        box((x, -1.07, 2.28), (3.626, 1.52, 0.039), dark)
        box((x, -1.267, 3.01), (2.51, 1.156, 0.74), steel)
        for i in [-1, 1]:
            for j in [-1, 1]:
                cyl((x + 1.75 * i, -1 + j * 0.68, 2.946), 0.022, 0.841, steel)
        box((x, -1.16, 0.496), (3.868, 0.756, 0.967), steel)
        for d in np.arange(-1.48, 1.49, 0.74):
            cyl((x + d, -1.16, 1), 0.249, 0.105, dark)
            lathe(
                (x + d, -1.16, 1.017),
                [
                    (0, 0),
                    (0.101, 0.012),
                    (0.213, 0.097),
                    (0.26, 0.173),
                    (0.243, 0.164),
                    (0.175, 0.082),
                    (0, 0.023),
                ],
                black,
                32,
            )
            rod((x + d, -1.364, 1.136), (x + d + 0.067, -1.689, 1.235), 0.028, black)
    for x in [-7.79, -2.67, 3.42, 7.87]:
        box((x, -2.646, 1.584), (1.25, 0.774, 1.481), steel)
        for i in [-1, 1]:
            box((x + 0.296 * i, -2.238, 1.588), (0.566, 0.046, 1.36), dark)
            box((x + 0.296 * i, -2.207, 1.611), (0.506, 0.017, 1.172), mirror)
            rod((x + 0.088 * i, -2.18, 1.337), (x + 0.088 * i, -2.18, 1.776), 0.014, steel)
    for x in [-7.34, -4.3, -1.46, 1.61, 4.03, 7.52]:
        for i in range(5):
            xx = x + 0.084 * i
            lathe(
                (xx, -0.48, 1.16),
                [(0.031, 0), (0.034, 0.153), (0.017, 0.18), (0.013, 0.241)],
                pick([coffee, black, jade]),
                14,
            )
            cyl((xx, -0.48, 1.264), 0.0345, 0.088, cream, 14)
            cyl((xx, -0.48, 1.407), 0.015, 0.021, brass, 12)
        for j in range(9):
            lathe(
                (x + 0.5, -0.142, 1.165 + j * 0.019),
                [(0.073, 0), (0.14, 0.031), (0.14, 0.038), (0.081, 0.012), (0.012, 0.012)],
                white,
                24,
            )
    for x in [-6.29, -5.51, -4.73, 4.78, 5.57, 6.36]:
        lathe(
            (x, -0.156, 1.16),
            [(0.136, 0), (0.317, 0.148), (0.302, 0.183), (0.241, 0.151), (0.121, 0.024)],
            straw,
            28,
        )
        m = pick([mango, lime, chilli])
        for j in range(37):
            a = j * 2.39
            r = 0.254 * sqrt(j / 37)
            lathe(
                (x + r * cos(a), -0.156 + r * sin(a), 1.476 - 0.56 * r + U(-0.018, 0.017)),
                [(0.001, -0.041), (0.036, -0.023), (0.046, 0), (0.036, 0.033), (0.004, 0.051)],
                m,
                9,
            )
    finish("Hawker • pass / woks / chillers / mise en place")
    start(K)
    for r, a, b in [(0.827, 0.15, 5.97), (0.751, 0.6, 5.6)]:
        line(
            [(-8.86, -2.59 + r * cos(t), 1.89 + r * sin(t)) for t in np.linspace(a, b, 69)], 0.017, brass
        )
    finish("Hawker • brass ring")
    font = bpy.data.curves.new("Hawker", "FONT")
    font.body = "HAWKER"
    font.size = 0.267
    font.align_x = "CENTER"
    font.align_y = "CENTER"
    font.extrude = 0.012
    font.materials.append(cream)
    o = obj("Hawker", font)
    o.matrix_world = K @ T(-8.89, -2.59, 1.89, -pi / 2) @ R(pi / 2)
    for x in (-6, 0, 6):
        lamp((x, -1.79, 2.221), 124, 2, K, (1, 0.832, 0.634), "AREA")


def setting():
    start(I)
    for i in [-1, 1]:
        for j in [-1, 1]:
            box((0.431 * i, 0.375 * j, 0.354), (0.066, 0.066, 0.709), woods[2])
    for i in range(7):
        box((0, (i - 3) * 0.133, 0.743), (1.057, 0.131, 0.069), woods[i % 4])
    for j in [-1, 1]:
        B = T(j * 0.802, 0, 0, pi / 2 * j + U(-0.072, 0.072))
        m = blue if j < 0 else woods[1]
        for i in [-1, 1]:
            beam((i * 0.249, -0.279, 0), (i * 0.249, 0.197, 0.476), 0.044, 0.049, m, B)
            beam((i * 0.25, 0.211, 0), (i * 0.25, -0.351, 0.832), 0.041, 0.06, m, B)
            rod((i * 0.224, -0.066, 0.405), (i * 0.272, -0.066, 0.405), 0.016, brass, 10, B)
        box((0, -0.301, 0.739), (0.538, 0.034, 0.163), m, B @ R(0.054))
        for i in range(5):
            box((0, 0.086 * (i - 2), 0.453), (0.511, 0.081, 0.033), m, B)
        box((0, 0.105, 0.163), (0.484, 0.046, 0.046), m, B)
    finish("Hawker • folding chairs / table", 0.005)
    start(I)
    for j in [-1, 1]:
        A = T(0.312 * j, 0, 0.781, pi / 2 * j)
        lathe(
            (0, 0, 0),
            [(0.061, 0.001), (0.143, 0.019), (0.149, 0.027), (0.14, 0.031), (0.095, 0.014), (0, 0.011)],
            white,
            36,
            A,
        )
        box((0, 0, 0.022), (0.171, 0.084, 0.013), linen, A)
        for i in [-1, 1]:
            rod((0.181 * i, -0.104, 0.008), (0.181 * i, 0.066, 0.011), 0.006, steel, 10, A)
            for d in [-0.009, 0, 0.009]:
                rod((0.181 * i + d, 0.066, 0.011), (0.181 * i + d, 0.112, 0.016), 0.002, steel, 6, A)
        lathe(
            (0.253, 0.067, 0.005),
            [(0.027, 0), (0.045, 0.018), (0.048, 0.091), (0.041, 0.093), (0.039, 0.077), (0.001, 0.015)],
            white,
            24,
            A,
        )
        cyl((0.253, 0.067, 0.076), 0.04, 0.005, coffee, 24, A)
        line(
            [(0.301 + 0.027 * sin(a), 0.067, 0.054 + 0.026 * cos(a)) for a in np.linspace(0, pi, 14)],
            0.006,
            white,
            A,
        )
        lathe(
            (-0.255, 0.078, 0.001),
            [(0.03, 0), (0.043, 0.145), (0.041, 0.146), (0.027, 0.012)],
            glass,
            24,
            A,
        )
    cyl((0, 0.244, 0.858), 0.059, 0.156, straw)
    for j in range(11):
        rod(
            (U(-0.03, 0.03), 0.238, 0.872),
            (U(-0.083, 0.078), U(0.18, 0.32), U(0.987, 1.098)),
            0.004,
            steel,
        )
    for j in [-1, 1]:
        cyl((j * 0.043, 0.093, 0.83), 0.029, 0.101, white)
        cyl((j * 0.043, 0.093, 0.884), 0.026, 0.017, steel)
    finish("Hawker • porcelain / cutlery / tea")


hawker()
setting()
table = list(coll.objects)[-2:]
tables = []
for y, xx in [
    (1.845, [-7, -4.22, -1.34, 1.39, 4.235, 7]),
    (4.012, [-6.8, -3.31, 0, 3.4, 6.78]),
    (7.025, [-6.7, -3.24, 0.061, 3.51, 6.745]),
    (9.441, [-5.28, -1.71, 1.69, 5.264]),
]:
    for x in xx:
        B = K @ T(x, y, -0.166 if y > 6 else 0.0, U(-0.109, 0.109))
        tables.append(B)
        replica(table, B)
        for ob, src in zip(list(coll.objects)[-2:], table):
            for mo in src.modifiers:
                b = ob.modifiers.new("Eased edge", "BEVEL")
                b.width = 0.005
                b.segments = 2
                b.limit_method = "ANGLE"
for o in table:
    bpy.data.objects.remove(o, do_unlink=True)
shot("11 Hawker", K, (-9.891, 8.657, 1.542), (0.59, 1.974, 1.529), 28)
shot("12 Tea", K, (-2.086, 2.987, 1.277), (-3.831, 4.578, 0.864), 43)
shot("13 Wok", K, (2.369, -2.127, 1.662), (0.134, -0.726, 1.267), 35)
shot("14 Lunch", K, (-7.91, 2.95, 1.487), (1.963, 1.871, 1.476), 25)
if "food" in sys.argv:
    save("validation/food.blend")
    sys.exit(0)
# Island facilities
group("10   /   Beach houses")


def beach():
    start()
    box((0, 0, 0.15), (8.8, 13.65, 0.35), stone)
    box((0, -1.54, 1.946), (7.71, 10.02, 3.33), cream)
    box((0, 3.503, 1.672), (6.4, 0.084, 2.751), black)
    for x in np.arange(-3.22, 3.25, 1.059):
        box((x, 3.592, 1.686), (0.107, 0.107, 2.763), woods[0])
    for x in [-4.5, 4.5]:
        box((x, 0.03, 1.064), (0.143, 16, 2.22), stone)
        for y in [-5.83, 4.52]:
            box((x, y, 1.754), (0.14, 0.14, 3.37), rib)
    box((0, 6.032, 0.184), (6.2, 4.61, 0.35), cream)
    grid([[(x, y, 0.383) for x in [-2.84, 2.84]] for y in (3.983, 8.08)], tile)
    grid([[(x, y, 0.412) for x in [-2.84, 2.84]] for y in (3.983, 8.08)], pool)
    box((0, -6.619, 1.337), (1.641, 0.178, 2.594), woods[2])
    for d in np.arange(-3.26, 3.352, 0.15):
        if abs(d) > 0.9:
            box((d, -6.61, 1.58), (0.071, 0.123, 3.161), rib)
    for i in (-1, 1):
        box((3.46 * i, 5.278, 0.57), (0.78, 1.97, 0.223), linen)
        box((3.46 * i, 4.614, 0.74), (0.72, 0.413, 0.182), cloth)
    finish("Beach • courtyard / pool")
    barrel(T(0, -0.614, 0, pi / 2), 13.55, 0, 9.87, 2.61, 2.84)


beach()
bproto = list(coll.objects)
north = spline(route([(391, 222), (447, 224), (514, 235), (563, 232), (645, 208), (720, 188)]))
south = spline(route([(451, 333), (529, 333), (600, 330), (638, 322), (662, 314)]))
houses = []
for pts, num, sign in [(north, 25, 1), (south, 16, -1)]:
    L = arclen(pts)
    for i, t in enumerate(np.linspace(0, L[-1], num)):
        p = interp(pts, L, t)
        d = interp(pts, L, min(t + 1, L[-1])) - interp(pts, L, max(0, t - 1))
        a = atan2(d.y, d.x) + (pi if sign < 0 else 0)
        if sign < 0 and i == num - 1:
            a += 0.21
        B = T(*p, 1.813, a)
        houses.append((B, p, a))
        replica(bproto, N @ B, min(1, (L[-1] / (num - 1) - 0.26) / 9.3))
for o in bproto:
    bpy.data.objects.remove(o, do_unlink=True)
group("11   /   Main pool · Island Kitchen · Sunset")
P = loc(379, 309, 1.835, pi)
start(P)
box((0, 0, 0.068), (43.6, 17, 0.14), cream)
box((0, -3.72, 3.284), (42.995, 8.39, 6.49), cream)
box((0, 1.17, 3.265), (43.32, 12, 0.38), stone)
for x in np.linspace(-21.34, 21.34, 11):
    for j in (0, 1):
        box((x, 7.259, 3.546), (0.389, 0.366, 7.09), dark)
        box((x, 1.41, 1.597 + j * 3.3), (0.245, 12.98, 3.19), dark) if abs(x) > 21 else None
        for y in [2.23, 5.452]:
            cyl((x + 1.23 if x < 21 else x - 1.23, y, 1.01 + j * 3.33), 0.554, 0.082, woods[0])
            cyl((x + 1.23 if x < 21 else x - 1.23, y, 0.547 + j * 3.33), 0.132, 0.839, dark)
    for z in (3.72, 4.02, 4.37) if x == -21.34 else ():
        box((0, 6.788, z), (43.23, 0.115, 0.097), woods[1])
for sign in [-1, 1]:
    beam((-21.39, 0, 8.665), (-21.39, 9.53 * sign, 6.844), 0.26, 0.27, dark)
    box((0, 0, 0), (45.82, 9.6, 0.238), roof, T(0, 4.578 * sign, 7.91) @ R(-sign * 0.189))
for x in np.arange(-20, 20, 2.6):
    rod((x, 4.6, 6.666), (x, 4.6, 5.306), 0.01, dark)
    pendant((x, 4.6, 5.317))
box((0, 12, 0.119), (43.4, 8.382, 0.227), decks[2])
box((0, 15.29, 0.246), (22.79, 7.881, 0.164), cream)
box((0, 15.29, 0.341), (22.22, 7.526, 0.045), tile)
grid([[(x, y, 0.371) for x in [-11.125, 11.125]] for y in (11.529, 19.059)], pool)
for x in range(-20, 21, 2):
    box((x, 9.42, 0.414), (0.87, 1.941, 0.291), linen)
    if x % 4 == 0:
        cyl((x, 9.266, 1.464), 0.037, 2.74, black)
        lathe((x, 9.266, 2.578), [(1.56, 0), (1.59, 0.075), (0.292, 0.41), (0.016, 0.52)], cloth, 10)
for x in [-17, -13, 13, 17]:
    cyl((x, 15.246, 0.38), 1.258, 0.313, straw)
    cyl((x, 15.246, 0.584), 1.19, 0.193, linen)
finish("Island Kitchen • two storey / pool court")


def pavilion(title, B, w, d, h, cover=roof):
    start(B)
    box((0, 0, 0.038), (w, d, 0.18), decks[0])
    box((0, -0.57, h * 0.46), (w * 0.846, d * 0.521, h * 0.92), cream)
    box((0, 0.232 * d, h * 0.43), (0.789 * w, 0.056, 0.805 * h), black)
    for x in np.linspace(-w * 0.482, w * 0.482, max(3, int(w / 2.2))):
        for y in (-0.45 * d, 0.45 * d):
            box((x, y, h / 2), (0.171, 0.177, h), rib)
    for y in np.arange(-0.46 * d, 0.46 * d, 0.274):
        box((0, y, h - 0.056), (w + 0.6, 0.125, 0.151), woods[2])
    box((0, 0, h + 0.083), (w + 0.831, d + 0.94, 0.213), cover)
    finish(title)


for title, u, v, w, d, h in [
    ("Sunset Bar", 353, 288, 13, 10, 4.14),
    ("Welcome lounge", 334, 256, 17, 8, 4.21),
    ("Dive", 373, 216, 12, 17, 3.77),
    ("Kids", 404, 249, 16, 8, 4.21),
    ("Boutique", 374, 276, 13, 7, 3.75),
    ("Fitness", 705, 239, 9, 17, 3.96),
    ("Clinic", 454, 287, 11, 12, 3.57),
]:
    pavilion(title, loc(u, v, 1.835, pi), w, d, h, cream if title in ("Kids", "Arrival") else roof)
group("12   /   Village & tennis court")
for row in [0, 1]:
    for i in range(5):
        x = 492 + i * 37.6
        y = 263 - (x - 502) * 0.125 + row * 19.38
        B = loc(x, y, 1.817, 0.118)
        pavilion("Village • service roof", B, 23.9, 11.2, 5.245, stone)
        start(B)
        for xx in range(-4, 5):
            for yy in range(-2, 3):
                box((xx * 2.34, yy * 1.83, 5.464), (2.28, 1.79, 0.064), dark)
        finish("Solar array")
court = mat("DecoTurf", "1c555b")
start(loc(681, 243, 1.834, 0.16))
box((0, 0, 0), (13, 22, 0.046), court)
for x in [-5.6, -4.69, 0, 4.69, 5.6]:
    box((x, 0, 0.031), (0.064, 19.53, 0.021), cream)
for y in [-9.77, -5.4, 0, 5.4, 9.77]:
    box((0, y, 0.035), (11.25, 0.061, 0.021), white)
for x in (-6.1, 6.1):
    cyl((x, 0, 0.61), 0.068, 1.25, steel)
for z in np.arange(0.1, 1.15, 0.075):
    box((0, 0, z), (12.22, 0.021, 0.017), dark)
finish("Court")
group("13   /   The Pearl · arrival · Spa")
for title, u, v, tu, tv, w, d, h in [
    ("The Pearl", 416, 392, 414, 342, 10, 21, 4.09),
    ("Arrival", 251, 224, 244, 265, 13, 22, 3.81),
    ("Heavenly Spa", 806, 127, 732, 198, 11, 37, 4.12),
]:
    p = V(xy(u, v))
    q = V(xy(tu, tv))
    a = atan2((p - q).y, (p - q).x) - pi / 2
    pier([q, p - unit(a + pi / 2) * d * 0.434], 2.48)
    B = N @ T(*p, Z, a)
    pavilion(title, B, w, d, h, black)
    barrel(
        B @ T(a=pi / 2), d + 0.84, 0, w + 2.517, h - 0.56, 2.583, cream if title != "The Pearl" else roof
    )
    start(B)
    for x in [-w * 0.439, w * 0.439]:
        for y in np.linspace(-0.481 * d, 0.481 * d, 8):
            cyl((x, y, -2.357), 0.208, 4.756, black, 10)
            beam((x, y, 0.144), (x + 0.36, y + 1.825, h), 0.218, 0.196, woods[0])
    for j in (-1, 1):
        cyl((0, d / 2 * j, 0), w * 0.498, 0.217, decks[1], 32)
        for i in range(16):
            b = j * pi * i / 15
            cyl((cos(b) * w * 0.498, j * d / 2 + sin(b) * w * 0.498, 0.513), 0.032, 1.058, steel)
    finish(title + " • stilts and bow")
# remove duplicate or floating detailing at assembly
shot("15 Pool", P, (17.688, 19.91, 2.209), (-2.25, 12.43, 1.692), 24)
shot("16 Sunset", loc(195, 389, 0), (-39, -78, 42), (18, 42, 1.26), 36)
shot("17 Reef", H, (-40, 84, 48), (61, -19, 1.2), 34)
shot("18 Beach", loc(527, 364, 0), (-48, -38, 5.82), (25, 8, 3.1), 37)

group("14   /   Canopy · coconuts & beach cabbage")
bark = mat("Coconut bark", "584534", 0.84, 0, "b2a48a", (4, 4, 13), 0.029)
leaves = []
for i, (a, b) in enumerate(
    [
        ("183c23", "52752d"),
        ("2a5226", "83ae36"),
        ("355c1f", "a1b83d"),
        ("123b25", "46782f"),
        ("515c1d", "baba54"),
        ("143d1d", "608d25"),
    ]
):
    m = mat("Chlorophyll " + str(i), a, 0.54, 0, b, (6, 7, 4), 0.009)
    mix = node("MixShader", 482, 100)
    mix.inputs[0].default_value = 0.241
    tr = node("BsdfTranslucent", 173, 266, Color=color(b))
    link(bs, mix, 1)
    link(tr, mix, 2)
    link(mix, next(o for o in nt.nodes if o.type == "OUTPUT_MATERIAL"), 0)
    leaves.append(m)


def frond(B, L, tilt):
    droop = U(0.134, 0.23)
    m = pick(leaves)

    def center(t):
        return V((t * L, 0.107 * sin(t * 4), L * (tilt * t - droop * 3.2 * t * t)))

    for i in range(6):
        rod(center(i / 6), center((i + 1) / 6), 0.035 - 0.004 * i, m, 6, B, 0.031 - 0.004 * i)
    for side in [-1, 1]:
        for j in range(34):
            t = 0.11 + 0.86 * (j + U(-0.23, 0.23)) / 34
            l = (0.096 + 0.586 * sin(t * pi) ** 0.66) * U(0.82, 1.083)
            w = U(0.027, 0.056)
            p = center(t)
            tip = V((l * U(0.18, 0.68), l * side, l * U(-1.01, -0.317)))
            grid(
                [
                    [
                        B
                        @ (
                            p
                            + tip * k
                            + V(
                                (
                                    w * t2 * (1 - k * 0.79),
                                    0,
                                    0.132 * sin(k * pi) - 0.031 * abs(t2) * (1 - k),
                                )
                            )
                        )
                        for t2 in (-1, 0, 1)
                    ]
                    for k in (0, 0.37, 1)
                ],
                m,
                True,
            )


def palm():
    start()
    bend = U(0.468, 2.91)

    def stem(t):
        return V((bend * (1 - cos(t * 2.04)), 0.41 * sin(t * 6), 8.514 * t))

    rows = []
    for i in range(62):
        t = i / 61
        r = 0.149 + 0.089 * (1 - t) ** 4 + 0.018 * sin(t * 221)
        rows.append(
            [
                stem(t) + V((r * cos(a), r * sin(a), 0.013 * cos(3 * a + t)))
                for a in np.arange(10) * tau / 10
            ]
        )
    grid(rows, bark, True, True)
    for i in range(22):
        t = i / 22
        a = i * 2.399
        frond(T(*stem(1 - t * 0.052), a), U(3.26, 4.43) * (1 - 0.33 * (1 - t) ** 4), 1.174 - t * 1.245)
    for i in range(13):
        a = i * 2.4
        lathe(
            stem(0.967) + V((0.285 * cos(a), 0.285 * sin(a), U(-0.35, 0.088))),
            [(0.019, -0.154), (0.119, -0.081), (0.131, 0.024), (0.072, 0.158)],
            pick(leaves),
            8,
        )
    return finish("Cocos nucifera")


def leaf(origin, L, m, a, r):
    B = T(*origin, a) @ R(-r, "Y")
    grid(
        [
            [
                B @ V((k * L, L * t2 * w, L * (0.14 * sin(k * pi) - k * k * 0.17 + 0.074 * abs(t2))))
                for t2 in [-1, 0, 1]
            ]
            for k, w in [(0, 0.007), (0.33, 0.203), (0.7, 0.196), (1, 0.01)]
        ],
        m,
        True,
    )


def shrub(tree):
    start()
    if tree:
        rod((0, 0, -0.3), (0.182, 0, 2.14), 0.213, bark, 10, r2=0.173)
        for i in range(14):
            a = i * 2.4
            d = U(0.41, 2.31)
            p = V((d * cos(a), d * sin(a), U(3.91, 6.8) - 0.64 * d))
            rod((0.143, 0, 1.53), p, 0.083, bark, 7, r2=0.028)
            m = pick(leaves[:4])
            for j in range(26):
                q = p + V((U(-0.79, 0.79), U(-0.79, 0.79), U(-0.58, 0.61)))
                rod(p, q, 0.014, bark, 4, r2=0.006)
                for k in range(7):
                    leaf(q, U(0.295, 0.546), m, k * 0.89 + i, U(-0.347, 1.26))
    else:
        for i in range(46):
            p = V((U(-0.52, 0.52), U(-0.52, 0.52), 0.01))
            q = p + V((U(-0.47, 0.47), U(-0.47, 0.47), U(0.44, 1.45)))
            rod(p, q, 0.011, bark, 5)
            for j in range(10):
                leaf(q.lerp(p, 0.042 * j), U(0.31, 0.574), pick(leaves), i + j * 2.41, U(-0.53, 1.65))
    return finish("Scaevola" if not tree else "Calophyllum")


palms = [palm() for _ in range(4)]
trees = [shrub(True) for _ in range(3)]
hedge = [shrub(False) for _ in range(4)]
start()
for i in range(116):
    a = i * 2.4
    d = U(0.23, 0.881)
    p = V((U(-0.136, 0.136), U(-0.135, 0.135), 0))
    grid(
        [
            [
                p
                + V(
                    (
                        d * t * cos(a) - sin(a) * w,
                        d * t * sin(a) + cos(a) * w,
                        d * (1.85 * t - t * t * 1.59),
                    )
                )
                for w in [-0.032 * (1 - t), 0.033 * (1 - t)]
            ]
            for t in (0, 0.5, 0.999)
        ],
        pick(leaves),
    )
grasses = [finish("Pandanus")]


def plant(src, p, scale, z=1.762, a=None):
    pr = pick(src)
    o = obj(pr.name.split(".")[0], pr.data)
    o.matrix_world = N @ T(*p, z, U(0, tau) if a is None else a) @ Matrix.Scale(scale, 4)
    return o


def near(p, pts):
    return min((q - p).length_squared for q in pts)


for B, p, ang in houses:
    for j in range(11):
        x, y = 4.646 + U(-0.51, 0.31), -8 + j * 1.56
        q = p + unit(ang) * x + unit(ang + pi / 2) * y
        if near(q, spine) < 4.6:
            continue
        plant(hedge, q, U(0.746, 1.382))
        if j in (9,):
            plant(trees, q, U(0.852, 1.34))
        if j in (0, 8):
            plant(palms, q, U(0.764, 1.513))
    if rng.random() < 0.72:
        plant(palms, p + unit(ang) * U(-3.8, 3.8) + unit(ang + pi / 2) * 9.43, U(0.811, 1.281))


def borders(pts, wild=True):
    L = arclen(pts)
    for i in np.arange(0.24, L[-1] - 1, 0.88):
        p = interp(pts, L, i)
        d = interp(pts, L, i + 0.36) - p
        n = V((-d.y, d.x)).normalized()
        if p.x < -71 and not wild:
            continue
        if p.x < -66 and p.y < -15:
            continue
        if p.x < -125 and p.y < -10:
            continue
        for sign in [-1, 1]:
            v = n * sign
            plant(grasses, p + v * U(1.961, 2.446), U(0.389, 1.068))
            if rng.random() < 0.769:
                plant(hedge, p + v * U(2.64, 3.09), U(0.693, 1.22))
            if rng.random() < 0.069:
                plant(trees, p + v * U(3.42, 4.49), U(0.812, 1.242))
            if rng.random() < 0.081:
                plant(palms, p + v * U(2.91, 4.485), U(0.856, 1.415))


borders(spine)
borders(upper, False)
for u, v in [
    (349, 245),
    (355, 248),
    (330, 234),
    (372, 236),
    (369, 251),
    (301, 299),
    (305, 308),
    (305, 319),
    (309, 326),
    (340, 326),
    (344, 320),
    (345, 306),
    (357, 330),
    (361, 328),
    (397, 337),
    (413, 339),
    (416, 326),
    (429, 337),
    (426, 341),
    (418, 365),
    (439, 354),
    (711, 176),
    (727, 165),
    (742, 177),
    (752, 198),
    (743, 218),
    (712, 254),
]:
    p = V(xy(u, v))
    plant(palms, p, U(0.858, 1.221), 1.676)
    for i in range(9):
        q = p + unit(i * 2.41) * U(0.3, 2.423)
        if near(q, spine) > 3.99:
            plant(pick([hedge, grasses]), q, U(0.429, 0.87))
for x, y, w, h, num in [
    (456, 205, 56, 8, 26),
    (392, 234, 14, 21, 18),
    (704, 195, 41, 22, 31),
    (636, 332, 4, 13, 9),
    (560, 307, 96, 4, 42),
    (540, 248, 86, 5, 36),
    (720, 245, 8, 11, 14),
    (437, 282, 5, 22, 12),
    (361, 246, 8, 14, 12),
]:
    for j in range(num):
        p = V(xy(x + U(-w, w), y + U(-h, h)))
        if near(p, spine) > 26 and near(p, upper) > 12:
            plant(pick([trees, palms]), p, U(0.847, 1.352))
# plant palettes retained until final planting
# Sand path lanterns
start(N)
for j, p in enumerate(spine[4:-8:4]):
    d = spine[5 + j * 4] - p
    v = V((-d.y, d.x)).normalized()
    q = p + v * 1.657 * (-1 if j % 2 else 1)
    cyl((*q, 2.23), 0.088, 0.82, black)
    cyl((*q, 2.487), 0.092, 0.163, cream)
    cyl((*q, 2.665), 0.113, 0.049, black)
finish("Garden lights")
shot("09 Walk", N, (*spine[44], 3.383), (*spine[51], 3.234), 35)
shot("10 Morning", N, (*spine[31], 3.304), (*spine[38], 3.18), 29)
shot("19 Walkway", N, (*E[8], 3.8), (*spine[0], 3.343), 27)
shot("20 Morning light", K, (7.761, 7.38, 1.582), (-5.6, 3.984, 1.275), 31)
shot("21 Threshold", H, (-2.42, -3.367, 1.634), (-3.171, 1.54, 1.334), 33)
shot("22 Deck", H, (-2.791, 13.7, 1.611), (2.036, 4.561, 1.274), 27)
shot("23 Lagoon", H, (-13, 9, 1.017), (1.85, 9.7, -0.08), 26)
shot("24 Spa", loc(807, 127, 0), (51, -49, 14), (0, 0, 3.23), 37)

walkpts = [
    H @ V((x, y, 0))
    for x, y in [
        (0.25, 4.51),
        (0.22, 5.87),
        (1.57, 6.357),
        (1.67, 7.68),
        (1.61, 9.372),
        (1.97, 9.55),
        (2.293, 9.174),
        (2.23, 7.68),
        (1.88, 6.283),
        (0.088, 5.884),
        (-0.459, 3.839),
        (-0.762, 3.479),
        (-2.762, 3.36),
        (-2.79, 0.669),
        (-2.8, -4.6),
    ]
]
walkpts += [N @ V((*p, Z)) for p in E[1:10] + [landing, spine[0]]]
walkpts += [
    N @ V((*(spine[0] + (spine[3] - spine[0]).normalized() * d), z))
    for d, z in [(1.98, 2.19), (2.32, 2.06), (2.66, 1.94), (3.04, 1.817)]
]
walkpts += [N @ V((*p, 1.817)) for p in spine[4:]]
walkpts += [K @ V((x, y, 0.0)) for x, y in [(-8.371, 3.024), (-4.07, 3), (-1.15, 2.935), (1.513, 3.032)]]
json.dump([list(v) for v in walkpts], open("validation/path.json", "w"))
# Close-up pass: towel weave, tea, flowers and kitchen equipment.
group("15   /   Small things")
start(H)
box((-0.73, 4.16, -0.13), (8.94, 5.54, 0.058), black)
for y in [10.172, 11.953]:
    box((3.706, y, -0.56), (8.203, 0.018, 1.082), tile)
for x in np.arange(-0.263, 7.745, 0.161):
    box((x, 11.942, -0.53), (0.004, 0.009, 1.046), cream)
for z in np.arange(-1.026, -0.03, 0.161):
    box((3.654, 11.941, z), (8.239, 0.009, 0.005), cream)
for x in (-3.76, -2.29):
    for y in [9.059, 9.105]:
        cyl(
            (0, 0, 0),
            0.098,
            0.012,
            linen,
            24,
            T(x + 0.214 if y == 9.059 else x - 0.214, 9.08, 0.747) @ R(pi / 2, "Y"),
        )
for x in (0.18, 3.12):
    box((x, 3.226, 0.652), (0.242, 0.169, 0.036), linen)
    box((x, 3.226, 0.674), (0.251, 0.181, 0.009), teal)
    cyl((x + 0.17, 3.267, 0.698), 0.036, 0.14, glass, 24)
for x, y in [(6.727, 5.499)]:
    box((x, y, 0.315), (0.461, 0.466, 0.628), woods[2])
    for j in range(4):
        box((x, y, 0.671 + j * 0.085), (0.42, 0.391, 0.078), linen)
for z in [0.23, 0.44]:
    box((-2.16, 2.87, z), (0.276, 0.015, 0.031), brass)
for x in [-7.68, -4.14, -0.58, 3.94, 7.769]:
    rod((x, 6.623, 0.02), (x, 6.623, 3.09), 0.012, brass)
finish("146 • details", 0.002)
start(H)
for x in [-3.66, -2.191]:
    for dx in [-0.03, 0.03]:
        r = 0.0039
        line([(x + dx, 1.177, 1.156), (x + dx, 1.177, 1.327)], r, brass)
for x, y in [(-3.87, 3.221)]:
    for i in range(2):
        lathe(
            (x + 0.17 * i, y, 0),
            [(0.059, 0.003), (0.081, 0.375), (0.073, 0.409), (0.057, 0.411), (0.052, 0.326)],
            jade,
        )
finish("146 • ceramics")


def tea(A):
    for sign in (-1, 1):
        B = A @ T(0.184 * sign, 0.023, 0)
        lathe(
            (0, 0, 0),
            [(0.033, 0.004), (0.083, 0.009), (0.09, 0.018), (0.068, 0.016), (0.006, 0.014)],
            white,
            28,
            B,
        )
        lathe(
            (0, 0, 0.014),
            [(0.023, 0.001), (0.045, 0.035), (0.041, 0.078), (0.036, 0.075), (0.024, 0.016)],
            white,
            32,
            B,
        )
        cyl((0, 0, 0.078), 0.038, 0.004, coffee, 24, B)
        line(
            [(0.043 + 0.019 * sin(a), 0, 0.059 + 0.018 * cos(a)) for a in np.linspace(0, pi, 14)],
            0.004,
            white,
            B,
        )


def bouquet(B):
    lathe(
        (0, 0, 0),
        [(0.059, 0), (0.083, 0.064), (0.034, 0.178), (0.028, 0.181), (0.025, 0.14)],
        jade,
        28,
        B,
    )
    for j in range(9):
        a = 2.4 * j
        t = U(0.068, 0.177)
        p = V((t * cos(a), t * sin(a), U(0.298, 0.488)))
        rod((0, 0, 0.113), p, 0.0028, leaves[0], 6, B)
        for k in range(6):
            C = B @ T(*p, k * tau / 6) @ R(-0.512, "Y")
            lathe((0.023, 0, 0), [(0, -0.004), (0.027, 0), (0, 0.004)], linen, 10, C, 0.48)
        cyl(p, 0.015, 0.013, mango, 8, B)


start(H)
tea(T(-2.34, 5.305, 0.796))
bouquet(T(-2.342, 5.579, 0.796))
bouquet(T(7.437, 4.686, 0.919))
box((-3.021, 10.02, 0.405), (0.48, 0.431, 0.045), woods[0])
tea(T(-3.021, 10.02, 0.43, pi / 2))
finish("146 • frangipani and two cups")
start(K)
for x in [-6.87, -5.935, -1.919, 1.891, 5.17]:
    box((x, -0.226, 1.191), (0.526, 0.467, 0.059), woods[1])
    for i in range(9):
        B = T(x + U(-0.209, 0.209), -0.235 + U(-0.141, 0.141), 1.251, U(0, pi))
        lathe(
            (0, 0, 0),
            [(0.002, -0.027), (0.031, 0), (0.022, 0.021), (0, 0.023)],
            pick([lime, mango, chilli]),
            14,
            B,
            U(1, 1.8),
        )
for x in [-2.86, -1.079, 0.368, 1.909, 5.23]:
    for i in range(3):
        q = x + 0.127 * i
        lathe((q, -0.741, 1.165), [(0.043, 0), (0.059, 0.096), (0.05, 0.101), (0.042, 0.024)], steel, 18)
        cyl((q, -0.741, 1.242), 0.045, 0.009, pick([chilli, lime, coffee]), 16)
        rod((q, -0.741, 1.238), (q + 0.034, -0.807, 1.376), 0.0055, steel)
for x in [-3.606, 3.441, 7.312]:
    lathe((x, -0.267, 1.163), [(0.057, 0), (0.073, 0.184), (0.069, 0.194), (0.064, 0.142)], straw, 22)
    for j in range(19):
        rod(
            (x, -0.267, 1.17),
            (x + U(-0.085, 0.085), -0.267 + U(-0.076, 0.076), U(1.454, 1.572)),
            0.005,
            pick([steel, woods[1]]),
            6,
        )
for x in [-0.746, 0.738, 5.73]:
    B = T(x, -1.121, 1.151)
    for i in range(34):
        lathe(
            (U(-0.106, 0.106), U(-0.106, 0.106), U(0.0, 0.037)),
            [(0.012, 0), (0.025, 0.011), (0.01, 0.02)],
            pick([mango, lime, chilli, cream]),
            8,
            B,
            1.36,
        )
    rod((x, -1.11, 1.173), (x + 0.193, -1.448, 1.406), 0.013, steel)
    rod((x + 0.193, -1.448, 1.406), (x + 0.299, -1.544, 1.456), 0.018, black)
for x in (-6.81, -1.211, 5.615):
    box((x, -1.172, 2.258), (1.37, 0.101, 0.032), light)
for x in [-6.674, 6.782]:
    bouquet(T(x, 7.021, 0.616))
finish("Hawker • lemongrass, condiments, ladles")
# Soft shade and beach furniture
for u, v in [
    (451, 352),
    (479, 354),
    (515, 351),
    (552, 351),
    (588, 349),
    (623, 345),
    (650, 336),
    (420, 190),
    (470, 198),
    (515, 202),
    (565, 197),
    (614, 177),
    (663, 164),
    (692, 154),
]:
    B = loc(u, v, 1.806, U(-0.26, 0.26) + (pi if v > 250 else 0))
    start(B)
    cyl((0, 0, 1.216), 0.034, 2.47, woods[2])
    lathe((0, 0, 2.1), [(1.394, 0.008), (1.39, 0.057), (0.061, 0.52), (0.01, 0.62)], cloth, 12)
    for i in [-1, 1]:
        box((i * 0.66, 0.967, 0.196), (0.709, 1.989, 0.24), decks[2])
        box((i * 0.66, 0.967, 0.339), (0.692, 1.975, 0.089), linen)
    finish("Sand • pair")
for x, y in [
    (724, 256),
    (733, 233),
    (723, 232),
    (749, 208),
    (717, 213),
    (754, 184),
    (732, 175),
    (723, 163),
    (455, 345),
    (484, 347),
    (603, 344),
    (646, 338),
    (393, 341),
    (364, 337),
    (346, 324),
    (341, 322),
    (313, 322),
    (311, 312),
    (318, 290),
    (311, 283),
    (305, 270),
    (316, 248),
    (344, 232),
    (392, 201),
    (675, 186),
    (370, 236),
    (344, 293),
]:
    p = V(xy(x, y))
    if near(p, spine) < 9:
        continue
    plant(palms, p, U(0.823, 1.387))
    for j in range(12):
        q = p + unit(j * 2.4) * U(0.36, 3.31)
        if near(q, spine) > 8:
            plant(pick([grasses, hedge]), q, U(0.366, 0.933))
for o in palms + trees + hedge + grasses:
    bpy.data.objects.remove(o, do_unlink=True)
start(N)
for p in spine[5:128]:
    for j in range(5):
        q = p + unit(j * 2.43) * U(0.7, 2.22)
        leaf((*q, 1.827), U(0.042, 0.16), pick([decks[2], leaves[4], bark]), U(0, pi * 2), 0.27)
finish("Fallen leaves")
shot("25 Window", H, (-6.883, 5.888, 1.566), (-5.486, 3.665, 0.629), 22)
shot("26 Coffee", H, (-4.304, 5.229, 1.25), (-1.53, 5.673, 0.744), 48)
shot("27 First light", H, (0.04, 3.63, 1.006), (3.39, 6.7, 1.096), 28)
shot("28 Pass", K, (-3.719, 1.124, 1.382), (0.912, -0.482, 1.211), 43)
shot("29 Two seats", K, (1.236, 8.08, 1.075), (-0.631, 6.687, 0.87), 49)
shot("30 East", H, (-3.299, 7.623, 1.919), (0.606, 10.679, 0.926), 23)
if "path" in sys.argv:
    save("validation/island.blend")
    sys.exit(0)
# Island route film. Each cut uses a different 3D dolly around the still camera.
group("16   /   December • 24 fps")
from mathutils import Quaternion

film = camera("December • edit", I, (0, 0, 1), (0, 1, 0), 32)
film.rotation_mode = "QUATERNION"
s.camera = film
shots = [
    ("01", 96, (-44, 14, 5), 730),
    ("07", 84, (2.31, 0.09, 0.61), 24),
    ("02", 86, (-0.481, 0.481, 0.103), 4.2),
    ("03", 72, (0.393, 0.324, 0.183), 5),
    ("30", 82, (0.94, 0.122, 0.16), 6.5),
    ("21", 56, (0.17, 0.76, 0.06), 4.3),
    ("08", 76, (0.04, 3.58, 0), 26),
    ("09", 62, (-0.12, 2.61, 0), 16),
    ("11", 84, (1.54, 0.58, 0.14), 10),
    ("13", 62, (0.314, 0.094, 0.08), 2.47),
    ("06", 80, (-0.674, 0.564, 0.102), 7.21),
]
first = 1
for cid, count, motion, dist in shots:
    name = next(n for n in cam if n.startswith(cid))
    still = cam[name]
    rot = still.rotation_euler.to_quaternion()
    origin = still.location.copy()
    target = origin + rot @ V((0, 0, -dist))
    for f, sign in [(first, -0.5), (first + count - 1, 0.5)]:
        delta = rot @ V((motion[0], motion[2], -motion[1])) * sign
        film.location = origin + delta
        film.rotation_quaternion = (target + delta * 0.256 - film.location).to_track_quat("-Z", "Y")
        if sign < 0:
            start_orientation = film.rotation_quaternion.copy()
        elif start_orientation.dot(film.rotation_quaternion) < 0:
            film.rotation_quaternion.negate()
        film.data.lens = still.data.lens
        film.keyframe_insert("location", frame=f)
        film.keyframe_insert("rotation_quaternion", frame=f)
        film.data.keyframe_insert("lens", frame=f)
    s.timeline_markers.new(name, frame=first)
    first += count
for a in [film, film.data]:
    for curve in a.animation_data.action.fcurves:
        for k in curve.keyframe_points:
            k.interpolation = "LINEAR"
s.frame_start = 1
s.frame_end = first - 1
s.frame_set(1)
# small wind waves translated in local texture coordinates
for m, vel in [(sea, (1.91, 3.6, 0.42)), (pool, (1.4, 2.3, 0.31))]:
    nt = m.node_tree
    mult = next(n for n in nt.nodes if n.type == "VECT_MATH")
    n = next(n for n in nt.nodes if n.type == "TEX_NOISE")
    move = node("VectorMath", -748, -350)
    move.operation = "ADD"
    link(mult, move, 0)
    link(move, n, 0)
    for frame, k in [(1, 0), (s.frame_end, 1)]:
        move.inputs[1].default_value = tuple(v * k for v in vel)
        move.inputs[1].keyframe_insert("default_value", frame=frame)
# Use self-contained packed relative virtual path
for im in bpy.data.images:
    if im.packed_file:
        im.filepath_raw = "//Kloofendal_puresky.hdr"
s.render.filepath = "//frames/"
s.cycles.device = "CPU"
s.render.resolution_x = 3840
s.render.resolution_y = 2160
s.frame_set(1)
save("master/Miriandhoo.blend")
print("SHOT_END", s.frame_end, flush=True)
