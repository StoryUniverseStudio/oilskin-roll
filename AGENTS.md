# Oilskin roll: notes for AI agents

An adjustable rolled oilskin coat. It's made for Blender only, with geometry nodes. `README.md` explains every setting to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

## Files

| File | What it is |
|---|---|
| `Oilskin roll.blend` | The adjustable model. The node group is called `Oilskin roll` |
| `asset.json` | The version. It needs no other repositories. [Format](https://github.com/StoryUniverseStudio/asset-format) |

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Oilskin roll.blend", link=False) as (src, dst):
    dst.node_groups = ["Oilskin roll"]
group = dst.node_groups[0]
obj = bpy.data.objects.new("My piece", bpy.data.meshes.new("My piece"))
bpy.context.scene.collection.objects.link(obj)
mod = obj.modifiers.new("Oilskin roll", "NODES")
mod.node_group = group
ids = {s.name: s.identifier for s in group.interface.items_tree
       if s.item_type == "SOCKET" and s.in_out == "INPUT"}
settings = {"Over a horse": False, "Folds": 0.9, "Detail": "Standard"}
for name, value in settings.items():
    getattr(mod.properties.inputs, ids[name]).value = value
```

- Set values through `modifier.properties.inputs`, as above. In Blender 5.3 the older `modifier["Socket_2"]` way fails.
- Find inputs by name, not number. The numbers can change between versions.
- Units are metres.

## What to rely on

- **Origin, straight:** in the middle, at ground level. It lies along Y.
- **Origin, over a horse:** the same height and sideways position as [Western saddle](https://github.com/StoryUniverseStudio/western-saddle), with the spine 0.1248 m above it. Move it along X to where you want it. On that saddle, use 0.352, with **Lift** at 0.020.
- **Direction:** the horse's head is towards +X, and its left side is +Y.
- **Ties are only a squeeze.** At each side of the middle, **Tie place** metres along, it's narrower, so a strap can go round it. **Off centre** moves them too.
- **One closed surface.**
- **Materials:** one slot, set through the **Oilskin** socket. `Oilskin` is included in every file, so other scenes can link it from `Oilskin roll.blend`.
- **Attributes:** `wear`, `cavity`, `grime` and `tone`, on points, 0 to 1.
- **UVs:** `UVMap`, where 1 unit is 1 metre of cloth.
- **UVs:** `UVMap`, where 1 unit is 1 metre.
- **Detail levels:** Hero, Standard and Background share the same names, sizes and origins, so they can be swapped.

## Change it

The script is `oilskin-roll/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Common sizes are `presets` in `asset.json`. Look at it close up and from a few metres away, at all three detail levels.
