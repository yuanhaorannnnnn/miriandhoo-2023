"""Read only: python check_food.py /path/to/Miriandhoo.blend (bpy Python)."""
import json
import sys
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree


def parts(obj):
    # A single scene mesh batches disjoint vessels, rims, handles and food.
    obj = obj.evaluated_get(depsgraph)
    mesh = obj.data
    points = [obj.matrix_world @ v.co for v in mesh.vertices]
    neighbors = [[] for _ in points]
    for edge in mesh.edges:
        a, b = edge.vertices
        neighbors[a].append(b)
        neighbors[b].append(a)
    roots = [None] * len(points)
    for i in range(len(points)):
        if roots[i] is None:
            roots[i] = i
            queue = [i]
            for a in queue:
                for b in neighbors[a]:
                    if roots[b] is None:
                        roots[b] = i
                        queue.append(b)
    groups = defaultdict(list)
    for tri in mesh.loop_triangles:
        groups[roots[tri.vertices[0]]].append(tri)
    return [Part(points, triangles, mesh.materials[triangles[0].material_index].name)
            for triangles in groups.values()]


class Part:
    def __init__(self, points, triangles, material):
        index = {}
        self.faces = [tuple(index.setdefault(v, len(index)) for v in tri.vertices) for tri in triangles]
        self.xyz = np.array([points[i] for i in index])
        self.lo = self.xyz.min(axis=0)
        self.hi = self.xyz.max(axis=0)
        self.size = self.hi - self.lo
        self.mid = (self.hi + self.lo) / 2
        self.mat = material
        self.tree = BVHTree.FromPolygons(self.xyz, self.faces, all_triangles=True)


def check(label, pairs, gap=0):
    # Independent props must not cross. For props designed with an air gap,
    # also sample vertex-to-triangle distances in both directions (metres).
    count = hits = 0
    for a, b in pairs:
        count += 1
        if np.any(np.minimum(a.hi,b.hi) + gap < np.maximum(a.lo,b.lo)):
            continue
        cross = a.tree.overlap(b.tree)
        if cross or (gap and any(p.tree.find_nearest(v, gap)[0] is not None
                                 for p,q in ((a,b),(b,a)) for v in q.xyz)):
            hits += 1
            if hits <= 3:
                print(label, a.mat, a.mid.round(4), b.mat, b.mid.round(4), 'triangle pairs:', len(cross))
    assert count, label
    results[label] = dict(pairs=count, conflicts=hits, clearance_mm=gap*1000)


def counter():
    prep = parts(bpy.data.objects['Hawker / Produce • preserves and lacquer trays'])
    ware = parts(bpy.data.objects['Hawker / Wok • mise en place'])
    plates = [p for p in prep if p.mat in ('Spun celadon','Vitreous porcelain','Enamel • seafoam') and p.size[0] > .20]
    jars = [p for p in ware if p.mat=='Brushed stainless' and p.size[2] > .08]
    cups = [p for p in ware if p.mat=='Caterer • brushed metal' and p.size[2] > .16]
    spoons = [p for p in ware if p.mat=='Chrome • bath' and p.size[2] > .22]
    heads = [p for p in ware if p.mat=='Chrome • bath' and .03 < p.size[2] < .07]
    assert len(plates)==115 and len(jars)==6 and len(cups)==3 and len(spoons)==len(heads)==24
    check('plate vs jar', product(plates,jars), .001)
    check('plate vs cup', product(plates,cups), .001)
    check('plate vs plate', combinations(plates,2))
    # Unlike adjacent tools, the feet sit nearly flush with the cup floor.
    check('cup vs handle', product(cups,spoons), .0001)
    check('handle vs handle', combinations(spoons,2), .0005)
    check('head vs head', combinations(heads,2), .0005)
    check('jar vs jar', combinations(jars,2), .001)
    check('cup vs jar', product(cups,jars), .001)


def sleeves():
    # The cap faces of the filleted handles are separate islands; test the
    # long side walls against the sleeve, paper, chopsticks and other spoons.
    walls, utensils, neighbors = [], [], []
    tables = [o for o in bpy.data.objects if o.name.startswith('Hawker / Tableware ')]
    assert len(tables)==17
    for table in tables:
        batch = parts(table)
        sleeve = [p for p in batch if p.mat in ('Sapele • dressed','Satin aluminium','French hem • pale')
                  and (p.size[2]>.12 or .01<p.size[2]<.012)]
        assert len(sleeve)==16
        chopsticks = [p for p in batch if p.mat in ('Brushed stainless','Teak • radial') and p.size[2]>.20]
        handles = [p for p in batch if p.mat=='Chrome • bath' and p.size[2]>.12 and len(p.xyz)>16]
        heads = [p for p in batch if p.mat=='Chrome • bath' and .05<p.size[2]<.06]
        assert len(handles)==len(heads)==3 and len(chopsticks)==8
        walls.extend(product(chopsticks+handles+heads,sleeve))
        utensils.extend(combinations(chopsticks+handles,2))
        neighbors.extend(combinations(heads,2))
        neighbors.extend(product(heads,chopsticks))
    check('table cutlery vs sleeve and paper',walls)
    check('table handles and chopsticks',utensils,.0003)
    check('table spoon heads vs neighbors',neighbors,.0003)


def lunch():
    dish = parts(bpy.data.objects['Beach table / Satay and peanut sauce'])
    china = [p for p in dish if p.mat.startswith('Bone china') or (p.mat.startswith('Enamel lip') and p.size[0]<.1)]
    meat = [p for p in dish if p.mat=='Grilled chicken' and p.size.max()>.012]
    # A turned skewer can be longer than any axis of its world-space bounding
    # box. Test the length against the original 150 mm minimum along its axis.
    sticks = [p for p in dish if p.mat=='Bamboo sticks']
    spans=[]
    for stick in sticks:
        xyz=stick.xyz-stick.xyz.mean(0)
        axis=np.linalg.svd(xyz,full_matrices=False)[2][0]
        spans.append(float(np.ptp(xyz@axis)))
    print('AXIAL LENGTHS mm',np.round(np.array(spans)*1000,4),'world extents mm',np.round([p.size.max()*1000 for p in sticks],4),flush=True)
    assert len(spans)==4 and min(spans)>.15
    plate = [p for p in dish if p.mat=='Yellow enamel']
    assert len(china)==2 and len(plate)==1 and len(meat)==19 and len(sticks)==4
    check('satay vs dip', product(meat+sticks,china), .001)
    check('satay vs plate', product(meat+sticks,plate))
    check('stick vs stick', combinations(sticks,2), .001)
    check('dip vs plate', product(china,plate))
    check('leaf and rice vs plate', product([p for p in dish if p.mat in ('Banana leaf','Steamed rice','Scallion / bright')],plate))
    setting = parts(bpy.data.objects['Hawker / Tableware 02'])
    rims = [p for p in dish if p.mat.startswith('Enamel lip') and p.size.max()>.2]
    check('satay plate vs napkins', product(plate+rims, [p for p in setting if p.mat in ('French hem • pale','Coverlet • fold')]),.0005)
    liquids = []
    for name in ('Satay and peanut sauce','Pho, coriander & chilli','Stock and chilli'):
        serving = dish if name.startswith('Satay') else parts(bpy.data.objects['Beach table / '+name])
        bowl = max((p for p in serving if p.mat.startswith('Bone china')),key=lambda p:p.size.max())
        liquid, = [p for p in serving if p.mat in ('Peanut sauce','Ginger and star anise')]
        liquids.append((bowl,liquid))
    check('liquid vs china',liquids)
    results['raised grill lines'] = dict(conflicts=sum(1 for p in dish if p.mat=='Grill marks' and p.size.max()>.005 and len(p.xyz)>8))


if __name__ == '__main__':
    bpy.ops.wm.open_mainfile(filepath=str(Path(sys.argv[-1]).resolve(strict=True)), load_ui=False, use_scripts=False)
    depsgraph = bpy.context.evaluated_depsgraph_get()
    results = {}
    counter()
    sleeves()
    lunch()
    print(json.dumps(results, indent=2))
    sys.exit(int(any(v['conflicts'] for v in results.values())))
