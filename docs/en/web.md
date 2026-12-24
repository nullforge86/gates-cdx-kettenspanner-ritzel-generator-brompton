# Web version

[← Overview](../../README.md) · [All pages](../../README.md#documentation)

---

<img src="../../bilder/ansicht-web.png" alt="Web configurator in the browser" width="720">

**Right in your browser, nothing to install:** <https://nullforge86.github.io/gates-cdx-kettenspanner-ritzel-generator-brompton/>

Tooth profile, dirt pockets, belt guide, hub and bearing seats update the moment you change a value. You can rotate and zoom the 3D view with mouse or finger.

At the top are the tabs **Sprocket**, **Idler roller**, **Technical drawing** and **Print guide**, next to the **DE / EN** language switch. Your values stay when you switch, until you reload the page. The explanations for each field start out collapsed. The **ⓘ** button at the right of the tab bar shows and hides them, and the browser remembers your choice for next time.

## Downloads

The **STL** always comes straight from the browser, whatever values you entered. It is a closed mesh that slicers such as Orca, Prusa or Cura read without repair. Fillets are approximated.

Only the sprocket is downloaded. Tick **With belt guard** and the guard appears in the preview, and you get sprocket and guard together as a ZIP. This applies to STL and STEP.

A **STEP** file with exact CAD fillets is only available for the standard values in the web version. Ready-made files for 12 to 19 teeth sit in the "serie" release. There is no ready-made STEP for the idler roller.

Once your values differ from the standard, the page offers only the STL. The cloud service that used to build STEP files for custom values is switched off for now. To get your own values as STEP, use the [Linux app](linux-app.md) or [FreeCAD](freecad.md).

## Technical drawing

The **Technical drawing** tab shows the dimensioned part on two or three sheets, ready to save as PDF or DXF. It covers sprockets with 12 to 19 teeth and the idler roller, each with the standard values. The mouse wheel zooms, holding the mouse button moves the sheet, and a double click shows the whole sheet again. When the page is set to English, the drawing is in English too.

GitHub draws the sheets with FreeCAD whenever the part changes. For drawings with your own values, use the [Linux app](linux-app.md#technical-drawing).

## Install as app

The "Install as app" button saves the web page as a browser app. It then opens in its own window and, after the first visit, also works offline. This is **not** the Linux application, even though the name sounds similar. The real Linux app is described on the [Linux app](linux-app.md) page.
