// Builds the Word document. All numbers come from 10_figures.json, all quotes from 20_evidence.json.
const fs = require("fs");
const D = require("docx");
const F = JSON.parse(fs.readFileSync(__dirname + "/10_figures.json", "utf8"));
const E = JSON.parse(fs.readFileSync(__dirname + "/20_evidence.json", "utf8"));
const OUT = process.argv[2] || "/srv/cases/lift/Lift/results/Lift_waits_2026-11-24.docx";

const INK = "1A1D21", ACC = "1F5C8B", LINE = "C9CED4", HEAD = "E4EDF4", RED = "A93226", REDS = "F9E9E7", GREY = "5B636B", FONT = "Arial";
const n = x => String(x).replace(/\B(?=(\d{3})+(?!\d))/g, ",");
const word = x => ({ 1: "one", 2: "two", 3: "three", 4: "four", 5: "five" }[x] || String(x));
const hm = s => s.slice(11, 16), hms = s => s.slice(11, 19);
const day = s => { const [y, m, d] = s.slice(0, 10).split("-"); return `${+d} Nov`; };
const rng = o => (o.min === o.max ? `${o.min}` : `${o.min} to ${o.max}`) + " s";

function runs(t, base = {}) {                 // **bold**, [[German]] keeps the spell checker quiet
  return t.split(/(\*\*.+?\*\*|\[\[.+?\]\])/).filter(Boolean).map(p =>
    p.startsWith("**") ? new D.TextRun({ ...base, text: p.slice(2, -2), bold: true }) :
    p.startsWith("[[") ? new D.TextRun({ ...base, text: p.slice(2, -2), language: { value: "de-DE" } }) :
    new D.TextRun({ ...base, text: p }));
}
const P = (t, o = {}, r = {}) => new D.Paragraph({ spacing: { after: 120, line: 276 }, ...o, children: runs(t, r) });
const H1 = t => new D.Paragraph({ heading: D.HeadingLevel.HEADING_1, children: [new D.TextRun(t)] });
const H2 = t => new D.Paragraph({ heading: D.HeadingLevel.HEADING_2, children: [new D.TextRun(t)] });
const LI = (t, ref = "dots", o = {}) => new D.Paragraph({ numbering: { reference: ref, level: 0 }, spacing: { after: 80, line: 276 }, ...o, children: runs(t) });
const CAP = t => new D.Paragraph({ spacing: { before: 160, after: 80 }, keepNext: true, children: [new D.TextRun({ text: t, bold: true, size: 20, color: GREY })] });

const edge = { style: D.BorderStyle.SINGLE, size: 4, color: LINE };
const box = { top: edge, bottom: edge, left: edge, right: edge };
function cell(content, w, o = {}) {
  const kids = (Array.isArray(content) ? content : [content]).map(c => typeof c === "string"
    ? new D.Paragraph({ alignment: o.right ? D.AlignmentType.RIGHT : D.AlignmentType.LEFT, spacing: { after: 0, line: 252 }, children: runs(c, { size: o.size || 18, bold: o.bold, color: o.color, ...(o.de ? { language: { value: "de-DE" } } : {}) }) }) : c);
  return new D.TableCell({ width: { size: w, type: D.WidthType.DXA }, borders: box, columnSpan: o.span, verticalAlign: D.VerticalAlign.TOP,
    margins: { top: 60, bottom: 60, left: 90, right: 90 }, shading: o.fill ? { type: D.ShadingType.CLEAR, color: "auto", fill: o.fill } : undefined, children: kids });
}
function table(widths, head, rows, o = {}) {
  const size = o.size || 18;
  return new D.Table({ width: { size: widths.reduce((a, b) => a + b), type: D.WidthType.DXA }, columnWidths: widths, layout: D.TableLayoutType.FIXED, rows: [
    new D.TableRow({ tableHeader: true, cantSplit: true, children: head.map((h, i) => cell(h, widths[i], { bold: true, fill: HEAD, size, right: (o.right || []).includes(i) })) }),
    ...rows.map(r => r.section
      ? new D.TableRow({ cantSplit: true, children: [cell([new D.Paragraph({ keepNext: true, spacing: { before: 40, after: 20 }, children: [new D.TextRun({ text: r.section, bold: true, size, color: ACC })] })], widths.reduce((a, b) => a + b), { span: widths.length, fill: "F5F7F9" })] })
      : new D.TableRow({ cantSplit: true, children: r.map((c, i) => cell(c, widths[i], { size, right: (o.right || []).includes(i), de: (o.de || []).includes(i) })) })),
  ] });
}
const W = 9638;
const gap = (a = 120) => new D.Paragraph({ spacing: { after: a, line: 120 }, children: [] });

// ------------------------------------------------------------------ safety box
const red = { style: D.BorderStyle.SINGLE, size: 24, color: RED }, none = { style: D.BorderStyle.NONE, size: 0, color: "auto" };
const safety = new D.Table({ width: { size: W, type: D.WidthType.DXA }, columnWidths: [W], layout: D.TableLayoutType.FIXED, rows: [new D.TableRow({ children: [new D.TableCell({
  width: { size: W, type: D.WidthType.DXA }, borders: { top: none, bottom: none, right: none, left: red }, shading: { type: D.ShadingType.CLEAR, color: "auto", fill: REDS },
  margins: { top: 120, bottom: 80, left: 200, right: 160 }, children: [
    P("**Safety first**", { spacing: { after: 60 } }, { color: RED }),
    P("**Follow your plant's lockout procedure before anyone works on this machine. This is not a safety assessment.**"),
    LI("A waiting lift is not switched off. Green means automatic mode: it can start at any second, and nobody has to touch it."),
    LI(`Its log shows no manual or service mode today. It made ${word(F.near_0841.n)} trips between 08:38 and 08:43 and ${word(F.near_1005.n)} between 10:05 and 10:09. That is close to the times when the light barrier was cleaned and the mechanics were checked. Please ask maintenance how the lift was secured then.`),
    LI("Switching the lift off and on this morning repaired nothing. The fault is still there."),
  ] })] })] });

// ------------------------------------------------------------------ text
const a = F.diff_old, b = F.diff_new_before_update, c = F.diff_new_after_update, g = F.diff_new;
const body = [
  new D.Paragraph({ heading: D.HeadingLevel.TITLE, children: [new D.TextRun("Why the lift waits")] }),
  P("[[Lift Pufferlager]], PLB-21-0447. Tuesday, 24 November 2026, 13:40. Lists up to 13:30.", { spacing: { after: 40 } }, { color: GREY }),
  P("Draft: I calculated the cause from the lists. It is confirmed only when someone has read the clock on the lift's PC. All times are FLS time unless it says “lift's clock”.", { spacing: { after: 160 } }, { color: GREY }),
  safety,

  H1("The answer"),
  P("**The lift's clock is 4 minutes 10 seconds behind the clock of the FLS.** Every order has a start time, and the lift drives only when its own clock has reached it. So it waits 4:10 too long, on every trip. The trips themselves take as long as before. You notice it most when a finished tray ([[Kassette]]) stands right next to it."),
  P(`It began on Monday with the first order after the PC swap. The technician had set the clock of the new PC by hand, by the hall clock. Before that, the two clocks were at most ${a.max} second apart.`),
  CAP("The same orders on both clocks"),
  table([5238, 1700, 2700], ["When", "Orders", "Lift behind the FLS by"], [
    [`Old PC: ${day(a.first)} ${hm(a.first)} to ${day(a.last)} ${hm(a.last)}`, n(a.n), rng(a)],
    [`New PC, before the FLS update: ${day(b.first)} ${hm(b.first)} to ${hm(b.last)}`, n(b.n), rng(b)],
    [`New PC, after the FLS update: ${day(c.first)} ${hm(c.first)} to ${hm(c.last)}`, n(c.n), rng(c)],
  ], { right: [1, 2], size: 19 }),
  gap(),
  P("**The FLS update is not the cause.** It came on Monday at 22:15. The gap was there before it and did not change after it."),
  CAP("Tray 117, the one you watched at 9:20 today"),
  table([4438, 2600, 2600], ["What happened", "FLS or laser", "Lift's clock"], [
    ["Tray stands ready", "09:19:30", "09:15:20"],
    ["Start time in the order", "09:20:00", "09:20:00"],
    ["Lift drives off", "09:24:10 (calculated)", "09:20:00"],
    ["Tray leaves the laser", "09:24:36", "09:20:26"],
    ["Order reported as finished", "09:25:05", "09:20:55"],
  ], { right: [1, 2], size: 19 }),
  gap(),
  P(`By its own clock the lift left exactly on time. That is why the manufacturer sees no late order. One fact may convince him: by the lift's own log, it received all ${F.received_before_sent_new.n} orders since the swap about 4 minutes before the FLS sent them. That cannot be.`),
  P(`Since the swap, a change of tray takes about 4 minutes longer at each of the three stations. After ${F.station_loss.changes} changes that adds up to roughly 4½ hours of lost station time.`),

  H1("What to do now"),
  LI(`**Jens, in the FLS.** Look up orders TA-49636 and TA-49637. Both were still open in your 13:30 list. If the clock is the cause, they were finished at about 13:31 and 13:33. With a correct clock it would have been 13:27 and 13:29.`, "steps"),
  LI("**The manufacturer's technician, at the lift.** Only the manufacturer has the password, and his technician was nearby at 11:30. He puts the lift in manual or service mode (yellow lamp) and keeps everyone away. Then he reads the system time on the lift's PC and compares it with the laser's PC, which gets its time from the time server. I expect the lift to be 4:10 behind.", "steps"),
  LI("**Jens, in the network.** The service report says that only the connection to the FLS is open. Ask the technician what the time sync needs, and check that the new PC may get its time from srv-fls.", "steps"),
  LI("**The technician.** He switches on the time sync with srv-fls. Setting the clock by hand is only a stopgap, and never by the hall clock.", "steps"),
  LI("**Together.** Go back to automatic only when nobody is near the lift. Orders that are waiting become due at once, so it may start immediately.", "steps"),
  LI("**Jens, in the FLS.** Check the next orders. They should be finished about 1 minute after their start time again.", "steps"),
  LI("**Jens, in the hall.** Compare the hall clock with your PC. If it is about 4 minutes behind, the error came from there, and the hall clock needs correcting too.", "steps"),
  P("What will not help: switching the lift off and on, cleaning light barriers, taking back the FLS update.", { spacing: { before: 120, after: 120, line: 276 } }),

  H1("Causes I checked, most likely first"),
  P("The maintenance list has no order numbers, so I name its rows by date."),
  H2("1. The lift's clock is behind: very likely, not yet confirmed at the lift"),
  P(`**Evidence.** The FLS and the lift stamped the same ${n(F.orders_paired)} orders, and the gap appears with the first order after the swap. The clocks of the three stations agree with the FLS, not with the lift: the lift is ${rng(F.station_diff_new).replace(" s", " seconds")} behind them (${F.station_diff_new.n} trays). All ${F.late_start_new.n} trips since the swap started at least 4:10 after their start time. ${F.exact_on_lift_clock.n} of them started exactly at the start time on the lift's own clock. The other ${F.exact_on_lift_clock.later} first had to finish another trip or the move to the home position. Maintenance list, 23 November: [[“Steuerungs-PC getauscht”]].`),
  P("**First check.** Read the system time on the lift's PC (step 2). If it agrees with the laser's PC, this cause is out."),
  P("**Expected fix and repair path.** The manufacturer switches on the time sync. No part is needed."),
  H2("2. The FLS update of Monday, 22:15: ruled out"),
  P(`**Evidence.** For it: the shift suspected it this morning, and you asked about it. Against it: ${F.finished_before_update.n} orders were finished on the new PC before the update, and each one took ${F.finished_before_update.min} or longer from its start time. Tray, start time and places are the same in the FLS and in the lift for all ${n(F.same_order_data.n)} orders. No entry in the maintenance list points to it.`),
  P("**First check.** Done with the lists. Nothing is left to test."),
  P("**Expected fix and repair path.** None. Leave the update in place."),
  H2("3. Mechanics or light barriers: no sign of it"),
  P(`**Evidence.** For it: the red lamp on 18 November and the weak light barrier on 19 November, both in the maintenance list. Against it: a trip takes as long as before (median ${F.trip_duration.old_median} seconds, now ${F.trip_duration.new_median}). The lift's log has no fault line since the swap. In all ${F.cassette_there.n} pick-ups since then the tray was ready before the start time.`),
  P("**First check.** Maintenance did it this morning: [[“in Ordnung”]]."),
  P("**Expected fix and repair path.** None."),
  H2("4. The connection between the FLS and the lift: no sign of it"),
  P(`**Evidence.** The lift accepted every order within ${F.sent_to_accepted.max} seconds. The log has no E-131, the code for a lost connection. No entry in the maintenance list points to it.`),
  P("**First check.** Done with the lists."),
  P("**Expected fix and repair path.** None for the orders. The time sync may need a change in the network (step 3)."),
  P(`I also looked at the new colleague at the laser. On Monday, before the swap, all ${F.monday_before_swap.n} orders ran normally. Since the swap all three stations wait about equally long.`, { spacing: { before: 160, after: 120, line: 276 } }),

  H1("Why nobody saw the cause"),
  LI("The lamp turns red only for a fault. An order that waits for its start time is not a fault."),
  LI(`The FLS alarm comes after 10 minutes. The slowest order since the swap was finished ${F.finish_new.max} after its start time.`),
  LI("The test run on Monday was five trips in manual mode. Such trips have no start time."),
  LI("Before the swap the lift got its time from srv-fls. On a new LiftControl the time sync is off, and the service report does not mention it."),

  H1("So that it does not come back (draft)"),
  P("**For the maintenance planner.** The folder holds no maintenance plan. So first a question: what is checked today after work on the lift's PC? My proposal: accept such work only when the time sync is on, the lift and the FLS show the same time, and three orders in automatic mode were finished about 1 minute after their start time. Compare the two clocks again at every regular service."),
  P(`**For IT.** Let the FLS alarm come after 4 minutes instead of 10. On Monday it would have come at ${hm(F.alarm_4.first)}. In the week before, it would have come only for the ${F.alarm_4.before} orders on 18 November, when the lamp was red. Also update the PC list: its line for the lift is older than the swap.`),

  H1("What the files do not show"),
  LI("What the clock on the lift's PC shows. The gap is calculated from the lists."),
  LI("Which clock shows the true time. The FLS and the three stations agree with each other, and the PC list says that all four use the time server."),
  LI(`Whether the time sync is off. I conclude it: the gap stayed at ${g.min} to ${g.max} seconds for ${Math.floor(F.hours_constant)} hours, even through this morning's restart.`),
  LI("Whether the hall clock is wrong or was misread."),
  LI("Whether your network lets the new PC get its time."),
  LI("Whether anyone stood in the lift's area this morning."),
  P(`I read all ${F.files_in_folder} files in the folder. There are no photos, no motor or temperature data and no maintenance list for other lifts. The log lines of the new PC are 4:10 behind: add 4:10 if you use them later.`, { spacing: { before: 120, after: 120, line: 276 } }),
  P("The second file in this folder, downtime-record_PLB-21-0447_2026-11-23.yaml, is the entry for the next production report. It says that the stoppage is still open and the cause not confirmed."),
];

// ------------------------------------------------------------------ numbers
const S = k => F["station_" + k];
const O = "FLS lists, lift log";
const numbers = [
  ["Orders found in both lists", `${n(F.orders_paired)} of ${n(F.orders_fls)}`, O, "TA number = ID"],
  ["Lift behind the FLS, old PC", `${rng(a)}, ${n(a.n)} orders`, O, "[[Angenommen]] minus AUFTRAG_EIN"],
  ["Lift behind the FLS, new PC", `${rng(g)}, ${g.n} orders (${b.n} before the update, ${c.n} after it)`, O, "Same, from 23 Nov 17:05:42"],
  ["How long the gap has not changed", `${Math.floor(F.hours_constant)} hours`, O, "First to last order on the new PC"],
  ["Gap before and after today's restart", `${F.restart.before.join(" to ")} s (${F.restart.before_n} orders), ${F.restart.after.join(" to ")} s (${F.restart.after_n} orders)`, O, "Orders before line 123 and after line 125 of today's lift log"],
  ["Lift behind the three stations", `Old PC: at most ${Math.max(Math.abs(F.station_diff_old.min), Math.abs(F.station_diff_old.max))} s apart (${F.station_diff_old.n} trays). New PC: ${rng(F.station_diff_new)} behind (${F.station_diff_new.n} trays)`, "Station lists, lift log", "[[Kassette ausgeschoben]] minus PLATZ_BELEGT"],
  ["Check without the lift: from tray ready to order sent", `Always ${F.station_vs_fls.min} s, before and after the swap (${F.station_vs_fls.n} of ${F.station_vs_fls.of} orders). The FLS held the other ${F.station_vs_fls.of - F.station_vs_fls.n} back during the swap`, "FLS lists, press brake, welding", "[[Gesendet]] minus [[Kassette ausgeschoben]]"],
  ["Orders “received” before they were sent", `${F.received_before_sent_new.n} of ${F.received_before_sent_new.of} since the swap, ${F.received_before_sent_old.n} of ${n(F.received_before_sent_old.of)} before`, O, "AUFTRAG_EIN more than 1 s before [[Gesendet]]"],
  ["Trips that started 4:10 or more after their start time", `${F.late_start_new.n} of ${F.late_start_new.of} since the swap, ${F.late_start_old.n} of ${n(F.late_start_old.of)} before (all on 18 Nov)`, O, "FAHRT_START (new PC: plus 250 s) minus [[Start ab]]"],
  ["Trips that started exactly at the start time on the lift's clock", `${F.exact_on_lift_clock.n} of ${F.exact_on_lift_clock.of}. The other ${F.exact_on_lift_clock.later}: ${F.later_direct_after_trip} right after another trip, ${F.later_home_move.n} after the move to the home position`, "Lift log", "FAHRT_START compared with START"],
  ["From start time to finished", `Median ${F.finish_old.median} before the swap (${n(F.finish_old.n)} orders), ${F.finish_new.median} since (${F.finish_new.n} orders, ${F.finish_new.min} to ${F.finish_new.max})`, "FLS lists", "[[Fertig gemeldet]] minus [[Start ab]]"],
  ["The same by station, since the swap", `Laser ${F.finish_new_LASER1.median}, press brake ([[Kantbank]]) ${F.finish_new_KANT2.median}, welding ${F.finish_new_SCHWEISS1.median}`, "FLS lists", "Median of all orders from or to the station"],
  ["Orders finished between the swap and the FLS update", `${F.finished_before_update.n}, the quickest ${F.finished_before_update.min} after its start time`, "FLS lists", "[[Fertig gemeldet]] before 23 Nov 22:15"],
  ["Orders on Monday before the swap", `${F.monday_before_swap.n}, the slowest finished ${F.monday_before_swap.max} after its start time`, "FLS lists", "[[Start ab]] on 23 Nov, old PC"],
  ["Orders marked [[“ueberfaellig”]]", `${F.overdue_flag.n}, all on 18 Nov, ${F.overdue_flag.since_swap} since the swap`, "FLS lists", "Column [[Meldung]]"],
  ["Same tray, start time and places", `${n(F.same_order_data.n)} of ${n(F.same_order_data.of)} orders`, O, "All four values compared"],
  ["Length of a trip", `Median ${F.trip_duration.old_median} s before the swap, ${F.trip_duration.new_median} s since`, "Lift log", "FERTIG minus FAHRT_START"],
  ["Fault lines in the lift log", `${F.fault_lines.all} in seven days (18 Nov, E-117), ${F.fault_lines.since_swap} since the swap, E-131: ${F.fault_lines.e131}`, "Lift log", "STOERUNG; search for E-131"],
  ["From sent to accepted", `${rng(F.sent_to_accepted)}, all ${n(F.sent_to_accepted.n)} orders`, "FLS lists", "[[Angenommen]] minus [[Gesendet]]"],
  ["Tray ready before the start time", `${F.cassette_there.n} of ${F.cassette_there.of} pick-ups since the swap`, "FLS and station lists", "[[Kassette ausgeschoben]] before [[Start ab]]"],
  ["Time between two jobs at a station", `Laser ${S("LASER1").change_old}, now ${S("LASER1").change_new}. Press brake ${S("KANT2").change_old}, now ${S("KANT2").change_new}. Welding ${S("SCHWEISS1").change_old}, now ${S("SCHWEISS1").change_new}`, "Station lists", "Median from [[Fertig]] to the next [[Start]], same day"],
  ["Time lost at the stations (estimate)", `${F.station_loss.changes} changes, ${F.station_loss.minutes} minutes`, "Station lists", "Difference of the medians times the number of changes"],
  ["Alarm after 4 minutes instead of 10", `Before the swap: ${F.alarm_4.before} of ${n(F.alarm_4.before_of)} orders, all on 18 Nov. Since: ${F.alarm_4.after} of ${F.alarm_4.after_of}, the first on 23 Nov ${hms(F.alarm_4.first)}`, "FLS lists", "[[Fertig gemeldet]] later than [[Start ab]] plus 4:00"],
  ["Trips close to the work at the lift today", `${F.near_0841.n} (${F.near_0841.first} to ${F.near_0841.last}) and ${F.near_1005.n} (${F.near_1005.first} to ${F.near_1005.last})`, "Lift log", "FAHRT_START and FERTIG plus 250 s"],
  ["Tray 117: the lift drives off, in FLS time", F.tray117_start_fls, "Lift log", "FAHRT_START of ID 49552 plus 250 s"],
  ["Time sync in the service report", `${F.report_timesync_hits} mentions`, "[[Servicebericht]]", "Search for [[Zeitserver, Abgleich, synchron]], NTP"],
  ["Files in the folder", String(F.files_in_folder), "All folders", "Count without results"],
  ["Expected end of TA-49636 and TA-49637", `${F.open_49636.expect} and ${F.open_49637.expect}. With a correct clock ${F.open_49636.right_clock} and ${F.open_49637.right_clock}`, O, "Start time plus 250 s, plus the median trip on that route, plus 1 s for the report"],
  ["Maintenance list", `${F.maintenance.rows} rows, all for this lift. ${F.maintenance.same_text_twice} texts appear twice. ${F.maintenance.rows_24} rows are from today`, "[[Wartungsliste]]", "Column [[Anlage]]; same text in two rows"],
];
body.push(new D.Paragraph({ heading: D.HeadingLevel.HEADING_1, children: [new D.TextRun("Numbers I calculated")] }),
  P("Programs calculated each number from the lists. The median is the middle value: half of the orders lie below it, half above."),
  P("FLS lists: Transportauftraege_KW47.csv and _KW48.csv. Lift log: the seven files LiftControl_2026….log. Station lists: LASER1, KANT2 and SCHWEISS1, each _KW47.csv and _KW48.csv."),
  table([2350, 3250, 1500, 2538], ["Number", "Value", "Files", "How"], numbers, { size: 17 }));

// ------------------------------------------------------------------ evidence, last
const ev = []; let sec = null;
for (const r of E) { if (r.section !== sec) { sec = r.section; ev.push({ section: sec }); } ev.push([r.statement, [
  new D.Paragraph({ spacing: { after: 0, line: 252 }, children: [new D.TextRun({ text: r.file, size: 16, language: { value: "de-DE" } })] }),
  new D.Paragraph({ spacing: { after: 0, line: 252 }, children: [new D.TextRun({ text: r.where.replace("Arbeiten, ", "Arbeiten, item ").replace(/^(\d(\.\d)?)$/, "section $1"), size: 16, color: GREY })] })], r.words]); }
body.push(new D.Paragraph({ heading: D.HeadingLevel.HEADING_1, children: [new D.TextRun("Statements and where they stand")] }),
  P("The words are copied as they stand in the file. Line numbers count from the first line of the file, row numbers are those in Excel. Calculated statements are in the table before this one."),
  table([2900, 3060, 3678], ["Statement", "File", "What stands there"], ev, { size: 17, de: [2] }));

const h = (size, before, after, color) => ({ run: { font: FONT, size, bold: true, color }, paragraph: { spacing: { before, after }, keepNext: true, keepLines: true } });
const lvl = (format, text) => [{ level: 0, format, text, alignment: D.AlignmentType.LEFT, style: { paragraph: { indent: { left: 400, hanging: 400 } } } }];
const doc = new D.Document({
  title: "Why the lift waits", creator: "Claude", description: "Diagnosis, draft, 24 November 2026",
  styles: { default: { document: { run: { font: FONT, size: 21, color: INK, language: { value: "en-GB" } } }, title: h(40, 0, 80, INK), heading1: h(28, 320, 120, ACC), heading2: h(22, 200, 80, INK) }, paragraphStyles: [{ id: "Foot", name: "Foot", basedOn: "Normal", run: { font: FONT, size: 16, color: GREY } }] },
  numbering: { config: [{ reference: "dots", levels: lvl(D.LevelFormat.BULLET, "•") }, { reference: "steps", levels: lvl(D.LevelFormat.DECIMAL, "%1.") }] },
  sections: [{ properties: { page: { size: { width: 11906, height: 16838 }, margin: { top: 1134, bottom: 1134, left: 1134, right: 1134 } } },
    footers: { default: new D.Footer({ children: [new D.Paragraph({ style: "Foot", alignment: D.AlignmentType.RIGHT, children: ["Why the lift waits, draft of 24 November 2026, page ", D.PageNumber.CURRENT, " of ", D.PageNumber.TOTAL_PAGES].map(x => new D.TextRun({ size: 16, color: GREY, font: FONT, children: [x] })) })] }) },
    children: body }],
});
D.Packer.toBuffer(doc).then(buf => { fs.writeFileSync(OUT, buf); console.log("written", OUT, buf.length, "bytes; rows in tables:", numbers.length, E.length); });
