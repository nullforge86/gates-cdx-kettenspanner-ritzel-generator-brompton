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

A **STEP** file with exact CAD fillets is available right away for the standard values: ready-made files for 12 to 19 teeth sit in the "serie" release.

Once your values differ from the standard, the **Build STEP for these values** button appears. GitHub then builds the file with FreeCAD, which takes a few minutes. Keep the page open meanwhile, the download starts by itself. This also works for the idler roller. To build without waiting and without internet, use the [Linux app](linux-app.md) or [FreeCAD](freecad.md).

## Technical drawing

The **Technical drawing** tab shows the dimensioned part on two to four sheets, ready to save as PDF or DXF. Tick **With belt guard** to add a sheet for the guard. For sprockets with 12 to 19 teeth and the idler roller it is there right away with the standard values. The mouse wheel zooms, holding the mouse button moves the sheet, and a double click shows the whole sheet again. When the page is set to English, the drawing is in English too.

If your values differ from the standard, click **Create drawing**. GitHub then draws the part with FreeCAD, which takes a few minutes. Keep the page open meanwhile. The drawing stays until you reload the page, so save it first. To draw on your own computer, use the [Linux app](linux-app.md#technical-drawing).

## Install as app

The "Install as app" button saves the web page as a browser app. It then opens in its own window and, after the first visit, also works offline. This is **not** the Linux application, even though the name sounds similar. The real Linux app is described on the [Linux app](linux-app.md) page.
