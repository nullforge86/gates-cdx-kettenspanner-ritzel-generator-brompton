# Spokes (saving material)

[← Overview](../../README.md) · [All pages](../../README.md#documentation)

---

Between hub and tooth rim sits a solid web across the full width. It is not needed for strength. The part is a ball-bearing idler and transmits no torque; the web only keeps the tooth rim centred on the hub. The **Spokes** field lets you cut openings into it.

| Field | Meaning |
|---|---|
| `Spokes` | Number of arms. **0 turns spokes off** (the sprocket's default); 4 to 6 make sense. |
| `Spoke Width` | Width of one arm, measured across the spoke (default 4.5 mm). |
| `Sweep (°)` | At 0° the spokes run straight outwards. Larger values bend the arms sideways. If the value does not fit the ring, it is reduced automatically. |
| `Wall Thickness` | Material left standing at the tooth rim **and** at the hub (default 2.0 mm). Because the wall grows on both sides, every extra millimetre costs the free ring 2 mm, and beyond a certain thickness the web stays solid. The limits: 2.5 mm at 17 teeth, 3.0 mm at 18, 4.0 mm at 19. |
| `Spoke Thickness` | Thickness of the arms across the disc. At 0 the arms are as wide as the sprocket. A smaller value recesses them equally on both sides, rim and hub stay full width. The floor of the step blends into hub and rim with a cove, so no sharp edge remains there. The arms never get thinner than 2 mm. Printed flat, recessed arms hang in the air underneath and need supports. |
| `Spoke Round` | Corner radius of the openings. It is drawn directly into the sketch, not added as a 3D fillet. At the rim it may be larger than the arm width, so narrow arms still blend softly into the rim. At the hub it is at most the arm width. |
| `Edge Radius` | Rounds the edges of the openings on the end faces (0 = sharp). This field exists only in the FreeCAD panel. |

## When it pays off

How far out the spokes can reach is set not by the tooth root but by the dirt pocket. The `Pocket angle` makes it deeper towards the end face, where it reaches about 2.8 mm further in than at the central ridge. Only below that point does material span the full width. If less than 5 mm of free ring is left between hub collar and tooth rim, the tool builds no spokes at all and the web stays solid.

With the default values the threshold is 17 teeth:

| Teeth | Free ring | Saving with 5 straight spokes |
|---|---|---|
| ≤ 16 | < 5 mm | none, web stays solid |
| 17 | 6.4 mm | 4.9 cm³ (≈ 5.2 g) |
| 18 | 8.0 mm | 6.6 cm³ (≈ 7.0 g) |
| 19 | 9.6 mm | 8.6 cm³ (≈ 9.1 g) |

If you want spokes on smaller sprockets, reduce `Depth at web` or `Pocket angle` first.

The idler roller has no teeth and no pockets. It comes with 5 spokes switched on by default. `Sweep (°)` and `Spoke Thickness` work for it just as for the sprocket; the wall thickness follows from `Hub Ø` and the tread thickness.

## Spokes and STEP

The ready-made release files for 12 to 19 teeth are built without spokes. As soon as you switch spokes on, your values differ from the standard and the web version offers only the STL. A STEP with spokes can be built locally by the [Linux app](linux-app.md), or you create the solid directly in the [FreeCAD panel](freecad.md).
