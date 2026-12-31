# Oilskin roll

An adjustable rolled oilskin coat for Blender, over the front of a saddle or straight.

![A rolled coat, as it hangs over a horse](images/over-a-horse.jpg)

- **Really rolled up:** you can see the layers at the ends
- **Badly rolled:** folds, pleats at the ties and a loose edge
- **Its own oilskin:** included, with no image textures
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

1. **For an adjustable one,** open `Oilskin roll.blend`, or append the **Oilskin roll** object to your scene. Select it and change the settings in its Geometry Nodes modifier.
2. **For a common size,** use the settings under [Common sizes](#common-sizes).
3. It comes with its own material, **Oilskin**. You can replace it.

**For a finished saddle,** use [Western riding saddle](https://github.com/StoryUniverseStudio/western-riding-saddle).

Made and tested in Blender 5.3. Older versions haven't been tested.

![The straight version](images/straight.jpg)

## Settings

| Setting | What it does |
|---|---|
| Length, Radius | The size |
| Cloth thickness, Looseness | The cloth, and the air between the layers |
| Flatness | 0 is round |
| Tie place, Tie squeeze | Where ties pull it in, and how far |
| Over a horse | Off leaves it straight, on the ground |
| Off centre | How far it has slipped to one side |
| Lift | Height above the horse's back |
| Swept back | How far the ends hang behind the middle |
| Seed | A different roll for each number |
| Folds | How badly it was rolled |
| Dirt | How dirty it is |
| Oilskin | The material |
| Detail | Hero, Standard or Background |

## Common sizes

These are settings, not finished files. Each one is under `presets` in [asset.json](asset.json), so you can set the same numbers yourself, or have a finished shape made. For that you need [Asset format](https://github.com/StoryUniverseStudio/asset-format) in a folder beside this one:

```
blender -b --factory-startup --python-exit-code 1 -P ../asset-format/compile.py -- asset.json --library .. --make "oilskin-roll-over-a-horse:Hero"
```

| Piece | Size | For |
|---|---|---|
| Oilskin roll, over a horse | 78 cm long | The front of a saddle |
| Oilskin roll, straight | 78 cm long | Packs, camps and shelves |

Names, sizes and origins match at every level, so you can swap one level for another.

## Detail levels

![Hero, Standard and Background versions](images/detail-levels.jpg)

| Level | Faces on Oilskin roll, over a horse |
||---|---|
| Hero | 300,558 |
| Standard | 16,990 |
| Background | 1,384 |

![The end of a straight roll](images/close-up.jpg)

**There are no straps,** so you can choose your own. It isn't a whole coat either: it's a rolled sheet, and can't be unrolled.

## Materials

**Oilskin** uses no images. To change its colour, change the node labelled **Oilskin colour**. For your own cloth, there are point attributes from 0 to 1: `wear`, `cavity`, `grime` and `tone`. The UV map is called `UVMap`. One unit is 1 metre.

## Where the design comes from

Riders often roll a waxed coat and strap it to the saddle. This isn't a copy of any brand, and its size is an estimate.

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None. No images or other people's work were used.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, chose the textures, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.1.0:** finished files are no longer stored here. Their settings are under `presets` in `asset.json`, and [Asset format](https://github.com/StoryUniverseStudio/asset-format) makes them. The script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The adjustable file is the same
- **1.0.0:** first version
