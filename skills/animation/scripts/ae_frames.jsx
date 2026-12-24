// Saves frames of one comp of the open After Effects project as PNGs, and changes nothing in it. Run by ae_frames.py, which
// sets $.global.__CONFIG, a JSON file: { comp: "name" ("" = the open one), times: [seconds], out: "folder", tag: "r01_name" }.
(function () {
  var f = new File($.global.__CONFIG), text, F, P = app.project, c = null, i, names = [];
  f.encoding = "UTF-8"; f.open("r"); text = f.read(); f.close(); F = eval("(" + text + ")");
  for (i = 1; i <= P.numItems; i++) {
    if (P.item(i) instanceof CompItem) { names.push(P.item(i).name); if (P.item(i).name === F.comp) c = P.item(i); }
  }
  if (!F.comp && P.activeItem instanceof CompItem) c = P.activeItem;
  if (!c) throw new Error((F.comp ? "no comp called \"" + F.comp + "\"" : "no comp is open") + "; the project has: " + names.join(", "));
  for (i = 0; i < F.times.length; i++) {
    var t = Math.round(F.times[i] * c.frameRate) / c.frameRate, n = Math.round(t * c.frameRate);
    if (t < 0 || t > c.duration - c.frameDuration / 2) { $.global.__AE_LOG_LINE("SKIPPED " + F.times[i] + " s: the comp is " + c.duration + " s long"); continue; }
    c.saveFrameToPng(t, new File(F.out + "/" + F.tag + "_f" + n + ".png"));
    $.global.__AE_LOG_LINE("FRAME " + F.tag + "_f" + n + ".png");
  }
})();
