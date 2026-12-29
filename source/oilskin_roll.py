"""Builds the Oilskin roll node group: a long waxed coat, folded and rolled up. Imported by the other scripts."""
import bpy, math
from mathutils import Vector

def group(name):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.is_modifier = True; I = g.interface
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    return g, I, S


class Nodes:
    """Short names for adding maths and geometry nodes."""
    def __init__(self, g): self.g, self.n, self.gi, self.made = g, 0, None, {}; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.name = f'{self.n}'; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b)
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = int(v) if s.type == 'INT' else v
        else: self.L(v, s)
    def m(self, op, *a):
        if all(isinstance(v, (int, float)) for v in a) and op in ('ADD', 'MULTIPLY', 'SUBTRACT', 'DIVIDE'): return {'ADD': lambda x, y: x + y, 'MULTIPLY': lambda x, y: x * y, 'SUBTRACT': lambda x, y: x - y, 'DIVIDE': lambda x, y: x / y}[op](*a)
        return self.once(('m', op, *a), lambda: self.fill(self.N('ShaderNodeMath', operation=op), a))
    def once(self, key, make):   # the same sum is only worked out once
        key = tuple(v.as_pointer() if hasattr(v, 'as_pointer') else v for v in key)
        if key not in self.made: self.made[key] = make()
        return self.made[key]
    def fill(self, n, a): [self.put(v, n.inputs[i]) for i, v in enumerate(a)]; return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def ab(self, a): return self.m('ABSOLUTE', a)
    def pw(self, a, b): return self.m('POWER', self.mx(a, 0.), b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def cl(self, v, a=0., b=1.): return self.mn(self.mx(v, a), b)
    def sw(self, f, a, b): return self.add(self.mul(self.sub(1., f), a), self.mul(f, b))
    def ease(self, v, a, b):   # smooth 0 to 1 as v goes from a to b
        t = self.cl(self.div(self.sub(v, a), self.sub(b, a))); return self.mul(t, t, self.sub(3., self.mul(2., t)))
    def gauss(self, t): return self.m('EXPONENT', self.mul(t, t, -1.))
    def xyz(self, a, b, c):
        return self.once(('xyz', a, b, c), lambda: self.fill(self.N('ShaderNodeCombineXYZ'), (a, b, c)))
    def sep(self, v): return self.once(('sep', v), lambda: self.fill(self.N('ShaderNodeSeparateXYZ'), (v,)).node.outputs[:3])
    def rnd(self, i, a=0., b=1.):
        c = self.N('FunctionNodeInputInt'); c.integer = i; n = self.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value = a; f[1].default_value = b
        self.L(c.outputs[0], n.inputs['ID']); self.L(self.gi['Seed'], n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    def choose(self, sock, names):
        n = self.N('GeometryNodeMenuSwitch', data_type='INT'); n.enum_items.clear()
        for i, q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value = i
        self.L(self.gi[sock], n.inputs[0]); return n.outputs[0]
    def pick(self, idx, *v):
        n = self.N('GeometryNodeIndexSwitch', data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; self.L(idx, n.inputs[0]); [self.put(q, n.inputs[i + 1]) for i, q in enumerate(v)]; return n.outputs[0]
    def noise(self, p, f, det=2., o=0.):   # about -1 to 1
        off = [self.rnd(q, 0., 60.) for q in (1, 2, 3)]; n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = det
        f = f if isinstance(f, tuple) else (f,) * 3; self.L(self.xyz(*(self.add(self.mul(v, f[q]), off[q], o * (q + 1)) for q, v in enumerate(p))), n.inputs['Vector']); return self.mul(self.sub(n.outputs[0], .5), 2.4)
    def cells(self, p, size, smooth=.2):   # distance to the middle of each dent
        v = self.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .9; v.inputs['Smoothness'].default_value = smooth
        size = size if isinstance(size, tuple) else (size,) * 3; self.L(self.xyz(*(self.add(self.div(q, size[w]), self.rnd(w + 5, 0., 60.)) for w, q in enumerate(p))), v.inputs['Vector']); return v.outputs['Distance']
    def keep(self, geo, vals, domain='POINT'):   # stores values so that later nodes see the originals
        c = self.N('GeometryNodeCaptureAttribute', domain=domain); [c.capture_items.new('FLOAT', q) for q in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[q]) for q, v in vals.items()]; return c.outputs[0], c.outputs
    def move(self, geo, pos): n = self.N('GeometryNodeSetPosition'); self.L(geo, n.inputs['Geometry']); self.L(pos, n.inputs['Position']); return n.outputs[0]
    def store(self, geo, name, v, t='FLOAT', domain='POINT'):
        q = self.N('GeometryNodeStoreNamedAttribute', data_type=t, domain=domain); q.inputs['Name'].default_value = name; self.L(geo, q.inputs['Geometry']); self.L(v, next(s for s in q.inputs if s.name == 'Value' and s.enabled)); return q.outputs[0]
    def named(self, name): n = self.N('GeometryNodeInputNamedAttribute', data_type='FLOAT'); n.inputs['Name'].default_value = name; return n.outputs['Attribute']
    def on_face(self, v): n = self.N('GeometryNodeFieldOnDomain', data_type='FLOAT', domain='FACE'); self.L(v, n.inputs[0]); return n.outputs[0]
    def paint(self, geo, mat, where=None):
        n = self.N('GeometryNodeSetMaterial'); self.L(geo, n.inputs['Geometry']); self.L(self.gi[mat], n.inputs['Material'])
        if where is not None: self.L(where, n.inputs['Selection'])
        return n.outputs[0]
    def finish(self, geo, smooth, angle):
        n = self.N('GeometryNodeSetShadeSmooth'); self.L(geo, n.inputs[0]); self.L(smooth, n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); geo = n.outputs[0]
        n = self.N('GeometryNodeSetShadeSmooth', domain='EDGE'); self.L(geo, n.inputs[0]); self.L(self.lt(self.N('GeometryNodeInputMeshEdgeAngle').outputs[0], angle), n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); self.L(n.outputs[0], self.N('NodeGroupOutput').inputs[0])
    def curve(self, v, vals):   # a smooth line through evenly spaced values, as v goes from 0 to 1
        return self.once(('curve', v, *vals), lambda: self.curve_(v, vals))
    def curve_(self, v, vals):
        n = self.N('ShaderNodeFloatCurve'); c = n.mapping; c.use_clip = False; p = c.curves[0].points; k = len(vals) - 1
        p[0].location = (0., vals[0]); p[1].location = (1., vals[-1])
        for i in range(1, k): p.new(i / k, vals[i])
        for q in p: q.handle_type = 'AUTO'
        c.update(); self.L(self.cl(v), n.inputs['Value']); return n.outputs[0]
    def vm(self, op, a, b=None, scale=None):
        n = self.N('ShaderNodeVectorMath', operation=op); self.put(a, n.inputs[0]); self.put(b, n.inputs[1]) if b is not None else None; self.put(scale, n.inputs['Scale']) if scale is not None else None
        return n.outputs['Value'] if op in ('LENGTH', 'DOT_PRODUCT', 'DISTANCE') else n.outputs[0]
    def hold(self, geo, **vals):   # like keep, for vectors
        c = self.N('GeometryNodeCaptureAttribute'); [c.capture_items.new('VECTOR', k) for k in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[k]) for k, v in vals.items()]; return c.outputs[0], c.outputs
    def index(self): return self.once(('GeometryNodeInputIndex',), lambda: self.N('GeometryNodeInputIndex').outputs[0])
    def here(self): return self.once(('GeometryNodeInputPosition',), lambda: self.N('GeometryNodeInputPosition').outputs[0])
    def normal(self): return self.once(('GeometryNodeInputNormal',), lambda: self.N('GeometryNodeInputNormal').outputs[0])
    def flip(self, geo): n = self.N('GeometryNodeFlipFaces'); self.L(geo, n.inputs[0]); return n.outputs[0]
    def on_surface(self, geo, uv, value, at):   # the value of a surface at a place on its map
        n = self.N('GeometryNodeSampleUVSurface', data_type='FLOAT_VECTOR'); self.L(geo, n.inputs['Mesh']); self.L(value, n.inputs['Value']); self.L(uv, n.inputs['UV Map'] if 'UV Map' in n.inputs else n.inputs['Source UV Map']); self.L(at, n.inputs['Sample UV']); return n.outputs[0]



def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v


def swap(q, f, a, b):
    n = q.N('GeometryNodeSwitch', input_type='GEOMETRY'); q.L(f, n.inputs[0]); q.L(a, n.inputs[1]) if a else None; q.L(b, n.inputs[2]) if b else None; return n.outputs[0]


def join(q, *geo):
    j = q.N('GeometryNodeJoinGeometry'); [q.L(a, j.inputs[0]) for a in geo[::-1]]; return j.outputs[0]


P1, L1, START, FAR, P2, DROP = 1.0472, .155, .175, .34, 1.36, .1248   # the same horse's back as the Western saddle model
BEND = (P2 - P1) / FAR


def build():
    g, I, S = group('Oilskin roll')
    p = I.new_panel('Size'); S(p, 'Length', 'Float', .78, .2, 1.6, 'DISTANCE'); S(p, 'Radius', 'Float', .058, .02, .15, 'DISTANCE'); S(p, 'Cloth thickness', 'Float', .0018, .0008, .006, 'DISTANCE'); S(p, 'Looseness', 'Float', .0062, .001, .03, 'DISTANCE', 'Air between the layers'); S(p, 'Flatness', 'Float', .45, 0, 1, 'FACTOR', '0 is round')
    p = I.new_panel('Ties'); S(p, 'Tie place', 'Float', .135, 0, .8, 'DISTANCE', 'From the middle to each tie'); S(p, 'Tie squeeze', 'Float', .24, 0, .6, 'FACTOR', 'How far the ties pull it in. The ties are not included')
    p = I.new_panel('Place'); S(p, 'Over a horse', 'Bool', True, tip="Hangs over the horse's back. Off leaves it straight, on the ground"); S(p, 'Off centre', 'Float', -.03, -.3, .3, 'DISTANCE', 'How far it has slipped to one side. Below 0 is the right'); S(p, 'Lift', 'Float', 0., 0, .1, 'DISTANCE', "Height above the horse's back"); S(p, 'Swept back', 'Float', .045, 0, .2, 'DISTANCE', 'How far the ends hang behind the middle')
    p = I.new_panel('Wear'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different roll for each number'); S(p, 'Folds', 'Float', .6, 0, 1, 'FACTOR', 'How badly it was rolled'); S(p, 'Dirt', 'Float', .5, 0, 1, 'FACTOR')
    p = I.new_panel('Materials'); S(p, 'Oilskin', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx, cl, ease, pick, noise, curve, xyz, sep = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.cl, q.ease, q.pick, q.noise, q.curve, q.xyz, q.sep; sin, cos = (lambda v: m('SINE', v)), (lambda v: m('COSINE', v)); lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); hero = q.lt(lvl, .5); close = q.lt(lvl, 1.5); here = sep(q.here())
    def dress(geo, mat, U, V, **k):
        geo = q.store(geo, 'UVMap', xyz(U, V, 0.), 'FLOAT2', 'CORNER')
        for name, v in dict(dict(cavity=0., wear=0., edge=0., grime=0., tone=0.), **k).items(): geo = q.store(geo, name, v if not isinstance(v, float) else add(mul(here[0], 0.), v))
        return q.paint(geo, mat)
    LN, R, T, mess = gi['Length'], gi['Radius'], gi['Cloth thickness'], gi['Folds']; cell = pick(lvl, .0026, .011, .040); pi = math.pi; r0 = .010; step = add(T, gi['Looseness']); total = div(mul(pi, sub(mul(R, R), r0 * r0)), step)   # how much cloth is rolled up
    c = q.N('GeometryNodeMeshCube'); c.inputs[0].default_value = (1., 1., 1.); q.L(add(1., mx(m('ROUND', div(total, cell)), 30.)), c.inputs[1]); q.L(add(1., mx(m('ROUND', div(LN, cell)), 16.)), c.inputs[2]); q.L(pick(lvl, 4., 2., 2.), c.inputs[3]); geo, C = q.keep(c.outputs[0], dict(s=mul(add(here[0], .5), total), v=here[1], t=here[2])); s, v, t = C['s'], C['v'], C['t']; f = div(s, total)
    rad = m('SQRT', add(r0 * r0, div(mul(step, s), pi))); th = div(mul(sub(rad, r0), 2. * pi), step); end = div(mul(sub(R, r0), 2. * pi), step); ang = sub(th, add(end, -.55)); out = div(rad, R); ca, sa = cos(ang), sin(ang)   # the loose edge ends up near the top
    a = add(mul(v, LN), mul(mess, add(noise((mul(f, 5.), m('SIGN', v), 0.), 1.4, 3., 3.), mul(sin(add(mul(th, .37), m('SIGN', v))), .5)), .036, ease(q.ab(v), .2, .5)))   # the ends don't line up
    near = add(*[q.gauss(div(sub(a, mul(gi['Tie place'], k)), .024)) for k in (-1., 1.)]); wide = add(*[q.gauss(div(sub(a, mul(gi['Tie place'], k)), .075)) for k in (-1., 1.)])
    big = noise((mul(ca, .055), mul(a, .5), mul(sa, .055)), 11., 1., 11.); drift = add(ang, mul(a, 1.6), mul(noise((a, 0., 0.), 4., 1., 5.), .9)); valley = lambda n, w: q.gauss(div(n, w))   # creases lie where the noise passes through nothing, so they are long lines that wander, split and meet
    cd, sd_ = cos(drift), sin(drift); long_ = valley(noise((mul(cd, .055), mul(a, .16), mul(sd_, .055)), 15., 1., 13.), .17); small = valley(noise((mul(cd, .055), mul(a, .42), mul(sd_, .055)), 21., 1., 17.), .10); fan = valley(sin(add(mul(ang, 5.), mul(noise((ca, sa, 0.), 1.7, 1., 19.), 2.6))), .55); part = lambda n: ease(noise((mul(ca, .04), a, mul(sa, .04)), 9., 1., n), -.35, .35)
    slack = sub(1., mul(near, .9)); fold = mul(mess, add(mul(big, .20, slack), mul(long_, -.20, slack), mul(small, part(23.), -.085, slack), mul(fan, wide, sub(1., mul(near, .4)), -.17)))
    belly = mul(.12, ease(q.ab(a), .16, .30), sub(1., mul(ease(q.ab(v), .44, .5), .7))); size = mul(sub(1., mul(gi['Tie squeeze'], near)), add(1., fold, belly)); own = mul(mess, gi['Looseness'], .35, noise((s, a, 0.), 8., 1., 29.), ease(out, .3, .8)); loose = mul(ease(s, sub(total, .07), total), sub(1., near), add(.005, mul(mess, .009, add(1., noise((a, 0., 0.), 8., 2., 31.)))))
    rr = add(mul(rad, size), own, loose, mul(t, T)); wide_, flat_ = add(1., mul(gi['Flatness'], .72)), sub(1., mul(gi['Flatness'], .52)); X, H = mul(rr, ca, wide_), mul(rr, sa, flat_); under = mul(R, flat_, -.80); below = mx(sub(under, H), 0.); room = mul(R, .16); H = q.sw(q.gt(below, 0.), H, sub(under, mul(room, sub(1., m('EXPONENT', mul(div(below, room), -1.)))))); H = add(H, mul(under, -1.), room); tight = mul(near, R, -.10); H = add(mx(add(H, mul(tight, ease(H, 0., .05))), .0004), gi['Lift'])
    ab, sd = q.ab(add(a, gi['Off centre'])), m('SIGN', add(a, gi['Off centre'], 1e-9)); X = sub(X, mul(gi['Swept back'], ease(ab, .1, .36))); r = L1 / P1; f1 = div(mn(ab, L1), r); st = cl(sub(ab, L1), 0., START - L1); s2 = cl(sub(ab, START), 0., FAR); g_ = add(P1, mul(BEND, s2)); s3 = mx(sub(ab, START + FAR), 0.); fc = q.sw(q.lt(ab, L1), g_, f1); y = add(mul(r, sin(f1)), mul(st, math.cos(P1)), div(sub(sin(g_), math.sin(P1)), BEND), mul(s3, math.cos(P2))); z = add(mul(-r, sub(1., cos(f1))), mul(st, -math.sin(P1)), div(sub(cos(g_), math.cos(P1)), BEND), mul(s3, -math.sin(P2)))
    def either(w, a, b): n = q.N('ShaderNodeMix', data_type='VECTOR'); q.L(w, n.inputs[0]); q.L(a, n.inputs[4]); q.L(b, n.inputs[5]); return n.outputs[1]
    geo = q.move(geo, either(gi['Over a horse'], xyz(X, a, H), xyz(X, mul(sd, add(y, mul(H, sin(fc)))), add(z, mul(H, cos(fc)), DROP)))); ridge = cl(mul(ease(big, -.1, .6), sub(1., long_), .8)); hem = sub(1., ease(mn(sub(total, s), mul(sub(.5, q.ab(v)), LN)), .001, .006))
    geo = dress(geo, 'Oilskin', s, a, wear=mul(mess, ridge, ease(out, .7, .95)), cavity=mul(cl(add(mul(long_, .7), mul(fan, wide, .6), mul(small, .4), mul(near, .4))), .8), edge=mul(hem, .6), grime=mul(gi['Dirt'], cl(add(.25, mul(noise((a, mul(ca, .06), mul(sa, .06)), 9., 5., 37.), .5)))), tone=q.rnd(41)); q.finish(q.flip(geo) if FLIP else geo, q.gt(T, 0.), 1.2); menu.default_value = 'Hero'; return g


FLIP = True
