"""The waxed cloth, made from scratch with no pictures. Imported by build.py."""
import bpy


def oilskin():
    m = bpy.data.materials.new('Oilskin'); t = m.node_tree; N, L = t.nodes, t.links.new; b = N['Principled BSDF']; x = [0]
    def n(k, **v):
        q = N.new('ShaderNode' + k); x[0] += 1; q.location = (-1700 + (x[0] % 7) * 230, 400 - (x[0] // 7) * 300); [setattr(q, a, w) for a, w in v.items()]; return q
    def noise(scale, detail): q = n('TexNoise'); L(uv.outputs[0], q.inputs['Vector']); q.inputs['Scale'].default_value = scale; q.inputs['Detail'].default_value = detail; return q.outputs[0]
    def rng(v, a, c, d, e): q = n('MapRange'); L(v, q.inputs[0]); [setattr(q.inputs[i + 1], 'default_value', w) for i, w in enumerate((a, c, d, e))]; return q.outputs[0]
    def mix(f, a, c, how='MIX'): q = n('Mix', data_type='RGBA', blend_type=how); L(f, q.inputs[0]) if not isinstance(f, float) else setattr(q.inputs[0], 'default_value', f); [L(v, q.inputs[i]) if not isinstance(v, tuple) else setattr(q.inputs[i], 'default_value', (*v, 1)) for i, v in ((6, a), (7, c))]; return q.outputs[2]
    def math(op, a, c): q = n('Math', operation=op); [L(v, q.inputs[i]) if not isinstance(v, float) else setattr(q.inputs[i], 'default_value', v) for i, v in enumerate((a, c))]; return q.outputs[0]
    mul = lambda a, c: math('MULTIPLY', a, c); att = lambda a: n('Attribute', attribute_name=a).outputs[2]; uv = n('UVMap', uv_map='UVMap'); d = n('RGB', label='Oilskin colour', name='Oilskin colour'); d.outputs[0].default_value = (.058, .037, .022, 1); d = d.outputs[0]
    c = mix(rng(noise(4, 6), .35, .68, 0, .55), d, mix(1., d, (.55, .52, .50), 'MULTIPLY')); c = mix(rng(noise(24, 7), .52, .72, 0, .45), c, mix(1., d, (1.7, 1.6, 1.45), 'MULTIPLY')); c = mix(mul(att('wear'), .75), c, mix(1., d, (2.1, 2.0, 1.85), 'MULTIPLY')); c = mix(mul(att('cavity'), .7), c, mix(1., d, (.28, .27, .26), 'MULTIPLY'))   # dry and pale on the creases, dark where the wax gathers
    dust = mul(att('grime'), rng(noise(9, 8), .38, .7, .1, 1.)); c = mix(mul(dust, .38), c, (.19, .14, .09)); r = rng(noise(13, 6), .3, .7, .34, .58); r = mix(mul(att('wear'), .7), r, (.72, .72, .72)); r = mix(mul(dust, .7), r, (.85, .85, .85)); L(c, b.inputs['Base Color']); L(r, b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value = .42
    w = []
    for turn in (0., 1.570796): q = n('Mapping'); L(uv.outputs[0], q.inputs[0]); q.inputs['Rotation'].default_value = (0, 0, turn); v = n('TexWave', bands_direction='X'); L(q.outputs[0], v.inputs['Vector']); v.inputs['Scale'].default_value = 520; v.inputs['Distortion'].default_value = .6; w.append(v.outputs['Fac'])
    weave = n('Bump'); weave.inputs['Distance'].default_value = .00012; weave.inputs['Strength'].default_value = .5; L(math('MULTIPLY', *w), weave.inputs['Height']); soft = n('Bump'); soft.inputs['Distance'].default_value = .0009; soft.inputs['Strength'].default_value = .55; L(noise(38, 6), soft.inputs['Height']); L(weave.outputs[0], soft.inputs['Normal']); L(soft.outputs[0], b.inputs['Normal']); m.diffuse_color = (.058, .037, .022, 1); return m


MAKE = {'Oilskin': oilskin}
