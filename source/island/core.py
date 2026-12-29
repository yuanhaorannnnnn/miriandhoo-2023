"""Miriandhoo | December 2023. Geometry in metres. Run from project root."""
import bpy, random, os, sys, json
import numpy as np
from mathutils import Vector as V, Matrix, Euler
from math import *
from device import device
from pathlib import Path

root = Path.cwd()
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
    # Single glazing is entered from either room or terrace. Keep equal Fresnel
    # response on both sides; uncorrected backs turn into perfect mirrors.
    geom = node('NewGeometry', -576, 591)
    coeff = node('Math', -324, 613)
    coeff.operation='MULTIPLY_ADD'
    link(geom,coeff,0,'Backfacing')
    coeff.inputs[1].default_value=1.0/refl-refl
    coeff.inputs[2].default_value=refl
    link(coeff,f,'IOR')
    link(f, mix, 0)
    link(tr, mix, 1)
    link(bs, mix, 2)
    link(mix, out, 0)
    bs.inputs["Metallic"].default_value = 1
    return m


glass = glassmat("Low iron • sliding panels", "fafafa", 0.035)
mirror = mat("Silvered mirror", "edeff0", 0.038, 1)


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
        b.use_clamp_overlap = True
        b.limit_method = "ANGLE"
        b.angle_limit = 0.71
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


def cyl(p, r, h, m, n=20, A=I, sy=1):
    lathe(p, [(0, -h / 2), (r, -h / 2), (r, h / 2), (0, h / 2)], m, n, A, sy)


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


# Fitted to relative distances between the pool, end villa, arrival and western sand.
S = .703 if "before" in sys.argv else .789
N = T(a=radians(-18.0 if "before" in sys.argv else -19.3))
EAST_ANGLE=-113.0 if "before" in sys.argv else -112.6194


def xy(u, v):
    return (S * (u - 530), S * (250 - v))


def loc(u, v, z=2.2, a=0):
    return N @ T(*xy(u, v), z, a)


H = loc(900, 77, 2.2, radians(EAST_ANGLE))


