# Spokes (saving material)

[← Overview](../../README.md) · [All pages](../../README.md#documentation)

---

Between hub and tooth rim sits a solid web across the full width. It is not needed for strength. The part is a ball-bearing idler and transmits no torque; the web only keeps the tooth rim centred on the hub. The **Spokes** field lets you cut openings into it.

| Field | Meaning |
|---|---|
| `Spokes` | Number of arms. **0 turns spokes off** (the sprocket's default); 4 to 6 make sense. |
| `Head Width` | Width of one arm at the rim, measured across the spoke (default 4.5 mm). With `Foot Width` 0 it applies to the whole arm. No arm is built narrower than 2 mm. |
| `Foot Width` | Width of one arm at the hub. 0 means the same as `Head Width`. With a wider foot the openings taper towards the hub. An opening of at least 1.6 mm always remains there. |
| `Sweep (°)` | At 0° the spokes run straight outwards. Larger values bend the arms sideways. If the value does not fit the ring, it is reduced automatically. |
| `Foot Sweep (°)` | Shifts the foot at the hub. Positive values give more curve, negative ones less. At 0 the foot stays where it is. |
| `Wall Thickness` | Minimum material left standing at the tooth rim and around bore and bearing seat (default 2.0 mm). The spokes stand directly on the cylinder (hub) as long as this wall is kept there. The thicker the wall, the narrower the free ring. Below 5 mm the web stays solid. |
| `Spoke Thickness` | Thickness of the arms across the disc. At 0 the arms are as wide as the sprocket. A smaller value recesses them equally on both sides, rim and hub stay full width. The floor of the step blends into hub and rim with a cove, so no sharp edge remains there. The arms never get thinner than 2 mm. Printed flat, recessed arms hang in the air underneath and need supports. |
| `Spoke Round` | Corner radius of the openings. It is drawn directly into the sketch, not added as a 3D fillet. At the rim it may be larger than the arm width, so narrow arms still blend softly into the rim. At the hub it is at most the arm width. |
| `Edge Radius` | Rounds the edges of the openings on the end faces (0 = sharp). This field exists only in the FreeCAD panel. |

## Teardrop shape

`Foot Width` and `Spoke Round` turn the openings into teardrops: round at the rim, narrow at the hub. A good starting point for an idler roller with 45 mm outer Ø:

| Field | 10 spokes | 12 spokes |
|---|---|---|
| `Head Width` | 3.0 | 2.5 |
| `Foot Width` | 4.5 | 3.5 |
| `Sweep (°)` | 20 | 25 |
| `Foot Sweep (°)` | 0 | 10 |
| `Spoke Round` | 4.0 | 4.0 |

As soon as the arms sweep or one of the two foot values is not 0, both ends are built as round as possible, up to the rounding you set. The shallow corner at the rim is an exception: it automatically gets a larger radius, otherwise an edge would stay visible there. If the values do not fit the ring, the tool first makes head and foot narrower and only then reduces foot sweep and sweep. The info line at the top shows what is actually built.

## When it pays off

How far out the spokes can reach is set not by the tooth root but by the dirt pocket. The `Pocket angle` makes it deeper towards the end face, where it reaches about 2.8 mm further in than at the central ridge. Only below that point does material span the full width. If less than 5 mm of free ring is left between hub collar and tooth rim, the tool builds no spokes at all and the web stays solid.

With the default values the threshold is 17 teeth:

| Teeth | Free ring | Saving with 5 straight spokes |
|---|---|---|
| ≤ 16 | < 5 mm | none, web stays solid |
| 17 | 6.4 mm | 4.9 cm³ (≈ 5.2 g) |
| 18 | 8.0 mm | 6.6 cm³ (≈ 7.0 g) |
| 19 | 9.6 mm | 8.6 cm³ (≈ 9.1 g) |

## When the fields appear

If there is not enough room, the section shows a note instead of the input fields, with the free ring you have and the one required. As soon as there is enough room, the fields appear by themselves. Values you entered are remembered, but they do not count while the fields are hidden.

The thresholds are in `params.json` in the spokes section under `sichtbar_ab`, separately for the sprocket (`sec4`) and the idler roller (`rsec2`):

| Value | Meaning |
|---|---|
| `ring_mm` | Minimum width of the free ring (default 5 mm). Smaller values have no effect, because spokes are never built below 5 mm. |
| `flaeche_mm2` | Minimum area of the free ring in mm² (default 500 mm² for the sprocket, 0 = not checked for the idler roller). |
| `wand_mm` | Wall thickness used for the check (default 2 mm, sprocket only). The `Wall Thickness` field itself does not count here. |

For the sprocket with default values this means:

| Hub and bore | Fields appear | Free area there |
|---|---|---|
| Hub Ø 20 mm | from 17 teeth | 606 mm² |
| no hub (`Hub Ø` 0), bore 10 to 12 mm | from 15 teeth | 565 to 518 mm² |

After a change the web version has to be rebuilt (`npm run build`). FreeCAD reads the file at startup.

If you want spokes on smaller sprockets, reduce `Depth at web` or `Pocket angle` first.

The idler roller has no teeth and no pockets. It comes with 5 spokes switched on by default. `Sweep (°)` and `Spoke Thickness` work for it just as for the sprocket; the wall thickness follows from `Hub Ø` and the tread thickness.

## Spokes and STEP

The ready-made release files for 12 to 19 teeth are built without spokes. As soon as you switch spokes on, your values differ from the standard and the web version offers only the STL. A STEP with spokes can be built locally by the [Linux app](linux-app.md), or you create the solid directly in the [FreeCAD panel](freecad.md).
