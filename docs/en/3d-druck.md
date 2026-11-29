# 3D printing (PA12-CF)

[← Overview](../../README.md) · [All pages](../../README.md#documentation)

---

The same recommendations appear in the **Print guide** tab of the [configurator](https://nullforge86.github.io/gates-cdx-kettenspanner-ritzel-generator-brompton/). Both are generated from one file (`web/js/print-data.js`), so they always match. Make changes there and run `npm run docs`, not in this text.

<!-- PRINT:START (auto-generiert aus web/js/print-data.js, nicht von Hand ändern; `npm run docs`) -->
> ✅ Proven in use: a PA12-CF sprocket has run 2,800 to 2,850 km over about 5 months and is still in service.
>
> **PA12-CF properties:** highly wear-resistant · stiff and dimensionally stable · low moisture absorption · good sliding properties (quiet running) · high fatigue endurance · chemically resistant · lightweight

### Print settings

| Parameter | Recommendation | Details |
|---|---|---|
| **Filament** | PA12-CF | Nylon reinforced with carbon fibre. Very wear-resistant and stiff, absorbs less moisture than PA6. |
| **Nozzle** | ≥ 0.4 mm, hardened steel | The fibres clog smaller nozzles and wear down brass, so use a hardened steel or ruby-tipped nozzle. |
| **Infill** | 100% | The flanges need full infill, otherwise they will not last. |
| **Layer height** | 0.12–0.16 mm | The tooth flanks guide the belt. Finer layers make it run more smoothly, with less vibration. |
| **Print speed** | slow, about 20–40 mm/s | The filament is abrasive and viscous. Printing slowly improves layer adhesion and dimensional accuracy. |
| **Cooling (part fan)** | 0–20%, as little as possible | Too much cooling weakens layer adhesion, so keep the part fan off or very low. |
| **Orientation** | flat on the end face | The teeth are then printed from the side and the flanks need no support. |
| **Support** | only hub and openings | The 1 mm deep bearing seat prints cleanly without supports. |
| **Nozzle temperature** | 250–280 °C, start at 260 °C | PA12-CF needs high and, above all, steady heat. Start at 260 °C and adjust in 5 °C steps as needed. |
| **Bed temperature** | 80–120 °C | A heated bed is a must. The warmer it is, the less the part warps and the less often layers separate. |
| **Chamber temperature** | 60–80 °C | A heated enclosure makes print quality noticeably more consistent. With a material this demanding, it pays off. |
| **Drying** | 8 hours at 70 °C | Dry before printing if the spool has been sitting open. For long prints keep the spool in a dry box or with desiccant, because nylon keeps absorbing moisture while it prints. |

### Compatible printers for PA12-CF

- Prusa XL + Enclosure
- Bambu Lab X1 Carbon
- Prusa MK3S+ / MK3.9S + Enclosure
- Zortrax M300+ / M300 Dual
- Ultimaker S5 Pro

**Requirements:** Heated bed (80–120 °C) · Heated chamber (ideally 60–80 °C) · Reliable hotend cooling · Good bed adhesion (e.g. PEI or Garolite)

### Important notes

1. **PA12-CF is demanding:** The material is unforgiving. If you have never printed nylon before, start with something easier.
2. **Storage:** Keep the spool dry, ideally with silica gel.
3. **Annealing (optional):** Annealing the part after printing makes it stronger and more dimensionally stable under constant load. Typical is 1 to 2 hours just below the softening temperature, then a slow cool-down; the manufacturer gives the exact values. Try it on a test piece first, because the part may warp slightly.
4. **Bearing fit:** PA12-CF shrinks as it cools. Making the bore for the bearing outer ring 0.2 mm larger has worked well, so 14.2 instead of 14 mm for the F605-2RS. That gives a firm press fit. Shrinkage varies between printers, so check with a test print.
5. **Fracture strength:** PA12-CF is very stiff but more brittle than plain PA12. It handles impacts and overload less well.
6. **Test piece first:** Before printing the real part, do a test print and check dimensions and surface.
7. **Health:** Sanding and drilling create fine fibre dust that irritates airways and skin. Use extraction and an FFP2 or FFP3 mask.

### Smoothing and sealing the surface (optional)

> ⚠️ Mask the functional surfaces and neither coat nor sand them: bearing seat and bore (the fit for the F605-2RS) and the tooth flanks the belt runs on.

1. **Fill:** Fill the layer lines with thin CA glue, epoxy (e.g. XTC-3D) or 2K filler primer. Sanding alone is not enough on fibre-reinforced nylon.
2. **Wet-sand:** Work up from 240 through 400 and 600 to 1000 or finer. Sanding wet keeps the fibre dust down. For dry work, wear an FFP2 or FFP3 mask.
3. **Seal:** Apply a thin coat of epoxy or UV- and weather-resistant 2K PU clear coat. Degrease and lightly scuff the nylon first, otherwise the coat will not stick well. A plastic adhesion promoter helps if needed.
4. **Order:** If you anneal, do it before sealing. The heat would ruin the coating.
5. **Not advisable:** Chemical vapour smoothing needs formic acid, which is toxic and corrosive. Better avoided at home. A heat gun or flame will warp the part.

> ⚠️ This information comes from manufacturer specs, datasheets, printer documentation, community experience and my own use. There is no guarantee. Test it yourself before relying on it and check it against current sources. Meant for hobby projects; commercial use only with permission.
<!-- PRINT:END -->
