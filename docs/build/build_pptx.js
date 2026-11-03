// Build docs/Proposal.pptx. Usage: npm install pptxgenjs && node docs/build/build_pptx.js [path/to/apply_theme.js]
const path = require("path");
const pptxgen = require("pptxgenjs");

const DOCS = path.resolve(__dirname, "..");
const FIG = p => path.join(DOCS, "figures", p);
const OUT = path.join(DOCS, "Proposal.pptx");
const fs = require("fs");
// place a PNG as large as possible inside the slide body (below the title)
function bigFigure(slide, file, alt, name) {
  const buf = fs.readFileSync(FIG(file));
  const ar = buf.readUInt32BE(16) / buf.readUInt32BE(20);
  const maxW = 9.4, maxH = 4.3, top = 0.88;
  let w = maxW, h = w / ar;
  if (h > maxH) { h = maxH; w = h * ar; }
  slide.addImage({ path: FIG(file), x: (10 - w) / 2, y: top, w, h, objectName: name, altText: alt });
}

const THEME = {
  name: "Plant Doctor",
  headFontFace: "Microsoft JhengHei",
  bodyFontFace: "Microsoft JhengHei",
  colors: {
    dk1: "1E241E", lt1: "FFFFFF", dk2: "2C5F2D", lt2: "EEF4E6",
    accent1: "2C5F2D", accent2: "97BC62", accent3: "F2B134", accent4: "1C6E8C",
    accent5: "8B5E3C", accent6: "B03A2E", hlink: "1C6E8C", folHlink: "5A5A5A",
  },
};
const HEX = THEME.colors;

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10 x 5.625 in
pres.title = "AI Plant Doctor — Final Project Proposal";
pres.author = "AI Plant Doctor Team";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

// ---------------------------------------------------------------- layouts
pres.defineSlideMaster({
  title: "PD_TITLE",
  background: { color: C.accent1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.35, w: 8.8, h: 1.5, fontSize: 34, bold: true, color: C.background1, valign: "bottom", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 3.0, w: 8.8, h: 1.6, fontSize: 16, color: C.background2, valign: "top", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "PD_SECTION",
  background: { color: C.accent1 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.6, y: 1.9, w: 8.8, h: 1.0, fontSize: 34, bold: true, color: C.background1, margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: 0.6, y: 2.95, w: 8.8, h: 0.9, fontSize: 16, color: C.background2, margin: 0 }, text: "" } },
  ],
  slideNumber: { x: 9.2, y: 5.2, w: 0.5, h: 0.3, fontSize: 10, color: C.background2 },
});
pres.defineSlideMaster({
  title: "PD_CONTENT",
  background: { color: C.background1 },
  margin: [0.5, 0.5, 0.45, 0.5],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 0.5, y: 0.25, w: 9.0, h: 0.65, fontSize: 24, bold: true, color: C.text2, align: "left", valign: "middle", margin: 0 }, text: "" } },
    { text: { text: "AI Plant Doctor  |  Final Project Proposal", options: { x: 0.5, y: 5.25, w: 5, h: 0.25, fontSize: 9, color: C.accent5, margin: 0 } } },
  ],
  slideNumber: { x: 9.1, y: 5.22, w: 0.4, h: 0.3, fontSize: 10, color: C.accent5, align: "right" },
});

// ---------------------------------------------------------------- helpers
let objN = 0;
const oid = p => `${p}-${++objN}`;
function content(section, title) {
  const s = pres.addSlide({ masterName: "PD_CONTENT", sectionTitle: section });
  s.addText(title, { placeholder: "title" });
  return s;
}
function card(s, x, y, w, h, head, body, opt = {}) {
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w, h, rectRadius: 0.08, fill: { color: opt.fill || C.background2 }, line: { color: opt.fill || C.background2 }, objectName: oid("card") });
  const parts = [];
  if (head) parts.push({ text: head, options: { bold: true, fontSize: opt.hs || 15, color: opt.hc || C.text2, breakLine: true, paraSpaceAfter: 4 } });
  (Array.isArray(body) ? body : [body]).forEach((b, i, arr) => parts.push({ text: b, options: { fontSize: opt.bs || 14, color: opt.bc || C.text1, bullet: opt.bullet ? { indent: 12 } : false, breakLine: i < arr.length - 1, paraSpaceAfter: 3 } }));
  s.addText(parts, { x: x + 0.15, y: y + 0.1, w: w - 0.3, h: h - 0.2, valign: "top", margin: 0, isTextBox: true, objectName: oid("cardtext") });
}
function badge(s, x, y, label, color) {
  s.addShape(pres.shapes.OVAL, { x, y, w: 0.46, h: 0.46, fill: { color: color || C.accent1 }, line: { color: color || C.accent1 }, objectName: oid("badge") });
  s.addText(label, { x, y, w: 0.46, h: 0.46, align: "center", valign: "middle", fontSize: 14, bold: true, color: C.background1, margin: 0, isTextBox: true, objectName: oid("badgetext") });
}
function note(s, text, y = 4.95) {
  s.addText(text, { x: 0.5, y, w: 9.0, h: 0.28, fontSize: 10, color: C.accent5, italic: true, margin: 0, isTextBox: true, objectName: oid("src") });
}
function table(s, rows, opts) {
  const head = rows[0].map(t => ({ text: t, options: { bold: true, color: HEX.lt1, fill: { color: HEX.dk2 } } }));
  s.addTable([head, ...rows.slice(1)], { x: 0.5, y: 1.05, w: 9.0, fontSize: 11, fontFace: THEME.bodyFontFace, color: HEX.dk1, border: { type: "solid", pt: 0.5, color: "B9CFA8" }, fill: { color: HEX.lt1 }, valign: "middle", margin: 0.04, autoPage: false, ...opts });
}

// ================================================================= slides
// 1 Title
pres.addSection({ title: "Opening" });
let s = pres.addSlide({ masterName: "PD_TITLE", sectionTitle: "Opening" });
s.addText("AI Plant Doctor\n整合 IoT 感測、影像診斷與植物病理知識的領域智慧代理人", { placeholder: "title" });
s.addText("Final Project Proposal｜AIoT 期末專題\n第 __ 組｜組員：________、________｜2026-11-03", { placeholder: "body" });
s.addNotes("開場：本組提出 AI Plant Doctor，一個會看照片、讀感測器、查知識、會追問的植物醫師代理人。");

// 2 Motivation
pres.addSection({ title: "Introduction" });
s = content("Introduction", "為什麼現在要做：病害損失大、專家不夠");
const stats = [
  ["40%", "全球作物產量每年因病蟲害損失（上限）", "FAO 2021 [1]"],
  ["US$220B", "植物病害每年造成的全球經濟損失", "FAO 2021 [1]"],
  ["+65–71%", "2050 年番茄青枯病菌適生區擴張", "Hubab 2025 [4]"],
  ["64.4 歲", "台灣農業經營管理者平均年齡", "主計總處普查 [5]"],
];
stats.forEach(([n, l, src], i) => {
  const x = 0.5 + i * 2.3;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y: 1.15, w: 2.1, h: 2.3, rectRadius: 0.1, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: oid("stat") });
  s.addText(n, { x, y: 1.3, w: 2.1, h: 0.85, align: "center", fontSize: 30, bold: true, color: i === 2 ? C.accent6 : C.text2, margin: 0, isTextBox: true, objectName: oid("statnum") });
  s.addText(l, { x: x + 0.15, y: 2.2, w: 1.8, h: 0.8, align: "center", fontSize: 13, color: C.text1, margin: 0, isTextBox: true, objectName: oid("statlbl") });
  s.addText(src, { x, y: 3.05, w: 2.1, h: 0.3, align: "center", fontSize: 10, color: C.accent5, margin: 0, isTextBox: true, objectName: oid("statsrc") });
});
card(s, 0.5, 3.7, 9.0, 1.15, "AI 顧問已進入真實部署", "FarmerChat（LLM + RAG）2026 年突破 100 萬印度農民使用者，推廣成本由每人每年 3,300 降至 33 盧比 [8]；農業部宣布 2027 年邁向「AI 智農 2.0」[6]。", { bs: 13 });
s.addNotes("以公開數據引題：損失規模、氣候變遷、台灣農業人力老化，以及 LLM 農業顧問已真實部署。");

// 3 Challenge chart
s = content("Introduction", "But：實驗室 99%，到了田間就失準");
s.addChart(pres.charts.BAR, [
  { name: "實驗室 / 同分布", labels: ["CNN (Mohanty 2016)", "EfficientNet-B2 (Kajan 2026)", "ViT+MoE (Salman 2025)" ], values: [99.35, 99.61, 74] },
  { name: "田間 / 跨域", labels: ["CNN (Mohanty 2016)", "EfficientNet-B2 (Kajan 2026)", "ViT+MoE (Salman 2025)" ], values: [31.4, 66.8, 68] },
], {
  x: 0.5, y: 1.0, w: 5.6, h: 3.85, barDir: "col", barGrouping: "clustered",
  chartColors: [HEX.accent2, HEX.accent6], showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 10, dataLabelColor: HEX.dk1,
  dataLabelFontFace: "+mn-lt", catAxisLabelFontFace: "+mn-lt", valAxisLabelFontFace: "+mn-lt", legendFontFace: "+mn-lt",
  catAxisLabelFontSize: 10, valAxisLabelFontSize: 10, catAxisLabelColor: HEX.dk1, valAxisLabelColor: "5A5A5A",
  valAxisMaxVal: 110, valAxisMinVal: 0, valGridLine: { color: "E3E8DE", size: 0.5 }, catGridLine: { style: "none" },
  showLegend: true, legendPos: "b", legendFontSize: 11, showTitle: true, title: "準確率 (%)", titleFontSize: 12, titleColor: HEX.dk2, titleFontFace: "+mn-lt",
  objectName: "chart-domain-gap",
});
card(s, 6.35, 1.0, 3.15, 3.85, "三個根本限制", [
  "只看照片：違反病害三角（寄主×病原×環境）[20]",
  "不會說「不確定」，無法區分生物性 / 非生物性病因",
  "LLM 給出無地區依據的「情境幻覺」建議 [17]",
], { bullet: true, bs: 14 });
note(s, "ViT+MoE 左柱為 PlantDoc 同分布結果 [11]；Zero-shot VLM 在 27 個資料集上最佳選擇題準確率僅約 62% [15]。");
s.addNotes("強調 domain gap：Mohanty 從 99.35% 掉到 31.4%，2026 年的研究仍看到 99.61% 掉到 66.8%。");

// 4 Problem
s = content("Introduction", "Problem：我們真正要解決的問題");
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y: 1.05, w: 9.0, h: 1.05, rectRadius: 0.08, fill: { color: C.accent1 }, line: { color: C.accent1 }, objectName: "rq-box" });
s.addText("如何讓非專家在田間，以一張手機照片加上現場環境資料，得到「正確、可解釋、知道自己何時不確定」且符合 IPM 的診斷與照護建議？", { x: 0.7, y: 1.1, w: 8.6, h: 0.95, fontSize: 16, bold: true, color: C.background1, valign: "middle", margin: 0, isTextBox: true, objectName: "rq-text" });
[["P1", "跨域辨識", "實驗室訓練的模型在田間影像上失準（31%–68%）"], ["P2", "證據不足", "只看病徵無法區分早疫病 vs 葉斑病、缺水 vs 病害"], ["P3", "不可信建議", "LLM 給出無來源、甚至危險的用藥建議"]].forEach(([b, h, t], i) => {
  const x = 0.5 + i * 3.05;
  card(s, x, 2.35, 2.9, 2.45, null, [], {});
  badge(s, x + 0.2, 2.55, b, C.accent6);
  s.addText(h, { x: x + 0.8, y: 2.55, w: 1.95, h: 0.46, fontSize: 17, bold: true, color: C.text2, valign: "middle", margin: 0, isTextBox: true, objectName: oid("ph") });
  s.addText(t, { x: x + 0.2, y: 3.2, w: 2.5, h: 1.4, fontSize: 14, color: C.text1, valign: "top", margin: 0, isTextBox: true, objectName: oid("pt") });
});

// 5 Existing limitations
s = content("Introduction", "Existing Limitations：既有方法各缺一角");
table(s, [
  ["既有方法", "代表研究", "主要限制"],
  ["實驗室影像 CNN / ViT", "Mohanty 2016 [10]、Salman 2025 [11]", "跨域僅 31%–68%；單一輸出、不會拒答"],
  ["Zero-shot VLM", "Ranario & Earles 2025 [15]、AgroBench [14]", "選擇題最佳約 62%、開放式 < 25%；細粒度弱"],
  ["農業 LLM / RAG 聊天機器人", "AgriGPT [16]、ShizishanGPT [19]", "多為純文字；不讀現場感測；有情境幻覺 [17]"],
  ["IoT + ML 病害風險", "Ramesh Babu 2024 [18]", "僅 5 天資料；不看影像、不給建議"],
  ["規則式預警（Hutton / TOMCAST / SAS）", "[21][22][25]", "只能預警風險、不能確診；需在地校準 [24]"],
], { fontSize: 13, colW: [2.6, 3.0, 3.4], rowH: 0.62 });

// 6 Innovation & contributions
s = content("Introduction", "Innovation & Contributions");
const inno = [
  ["1", "病害三角證據融合", "影像 × 環境 × 知識，對數線性融合"],
  ["2", "會追問、會拒答", "信心 < τ 就追問，2 輪後轉介專家"],
  ["3", "先排除非生物性", "以 VPD、土壤水分檢查缺水、肥傷"],
  ["4", "IPM 分級 + 引用", "栽培→物理→生物→化學，逐項附來源"],
  ["5", "主動預警", "TOMCAST DSV 累積達門檻即推播"],
];
inno.forEach(([n, h, t], i) => {
  const y = 1.05 + i * 0.78;
  badge(s, 0.5, y + 0.08, n);
  s.addText([{ text: h, options: { bold: true, fontSize: 15, color: C.text2, breakLine: true } }, { text: t, options: { fontSize: 13, color: C.text1 } }], { x: 1.1, y, w: 3.9, h: 0.68, valign: "middle", margin: 0, isTextBox: true, objectName: oid("inno") });
});
card(s, 5.3, 1.05, 4.2, 3.8, "Contributions", [
  "C1 系統：開源 AIoT Domain AI Agent（感測→模型→RAG→Planner→LINE）",
  "C2 方法：病害三角融合 + 選擇性預測框架",
  "C3 資料：影像 + 感測時序 + 栽培紀錄同步資料集",
  "C4 評估：跨域、校準、反幻覺、專家評分協定",
  "C5 交付：GitHub + README + DESIGN.md",
], { bullet: true, bs: 14 });

// 7 Related work AI
pres.addSection({ title: "Related Work" });
s = pres.addSlide({ masterName: "PD_SECTION", sectionTitle: "Related Work" });
s.addText("Related Work", { placeholder: "title" });
s.addText("1/2 AI Technology + 1/2 Domain Know-how（植物病理）", { placeholder: "body" });

s = content("Related Work", "Related Work (1)：AI Technology");
[
  ["影像辨識與跨域", ["PlantVillage 99.35% → 外部 31.4% [10]", "ViT+MoE 跨域 0.68 vs 0.48 [11]", "2026：99.61% → 66.80% [12]"]],
  ["視覺語言模型 VLM", ["CDDM 微調 5.0% → 91.5% [13]", "AgroBench：細粒度辨識弱 [14]", "Zero-shot 最佳約 62% [15]"]],
  ["農業 LLM / RAG / Agent", ["AgriGPT：Tri-RAG [16]", "ShizishanGPT：工具 + KG agent [19]", "AgriRegion：幻覺 −10%–20% [17]"]],
  ["IoT + ML 病害預測", ["Arduino 感測 + KNN 報告 95% [18]", "但僅 5 天資料、數字不一致", "缺長期驗證"]],
].forEach(([h, b], i) => card(s, 0.5 + (i % 2) * 4.6, 1.05 + Math.floor(i / 2) * 1.95, 4.4, 1.8, h, b, { bullet: true, bs: 14 }));

// 8 Related work domain
s = content("Related Work", "Related Work (2)：Domain Know-how 植物病理");
[
  ["病害三角與鑑別診斷", ["寄主 × 病原 × 環境 × 時間 [20]", "病徵 vs 病兆；先判生物 / 非生物 [28]"]],
  ["天氣驅動預警模型", ["Hutton：2 天 ≥10°C 且 ≥6h RH≥90% [21]", "TOMCAST-15 減藥且有效 [22][36]"]],
  ["感測器實務", ["SAS 減藥 18%–55%，產量相近 [25]", "冠層 vs 邊緣擺放 → 風險不同 [24]"]],
  ["水分管理與 IPM", ["95%–100% 田間容水量：根腐指數 19.51 vs 8.44 [26]", "FAO IPM：農藥為最後手段 [27]"]],
].forEach(([h, b], i) => card(s, 0.5 + (i % 2) * 4.6, 1.05 + Math.floor(i / 2) * 1.95, 4.4, 1.8, h, b, { bullet: true, bs: 13, fill: "F3E9DF", hc: C.accent5 }));

// 9-10 Article summary table
const summary = [
  ["Ref.", "Year", "Problem", "AI Method", "Domain Knowledge", "Dataset", "Findings", "Limitation"],
  ["[10]", "2016", "影像辨識病害", "CNN", "葉片病徵", "PlantVillage", "99.35% / 外部 31.4%", "跨域失準"],
  ["[11]", "2025", "田間影像辨識", "ViT + MoE", "田間病徵變異", "PV → PlantDoc", "跨域 0.68", "延遲較高"],
  ["[12]", "2026", "量化實驗室-田間落差", "EfficientNet-B2", "葡萄病害", "PV vs 田間", "99.61% → 66.80%", "無改善法"],
  ["[13]", "2024", "VLM 不懂病害", "LoRA Qwen-VL", "防治知識 QA", "CDDM 137k", "5.0% → 91.5%", "集外病害差"],
  ["[14]", "2025", "缺專家級評測", "VLM 基準", "專家標註", "682 病害類", "細粒度弱", "僅評測"],
  ["[15]", "2025", "VLM 可否取代監督式", "Zero-shot VLM", "病蟲草害", "27 資料集", "最佳 ~62%", "預印本"],
  ["[16]", "2025", "LLM 缺農業知識", "Tri-RAG LLM", "農業教科書", "AgriBench-13K", "優於通用 LLM", "純文字"],
  ["[17]", "2025", "情境幻覺", "地區感知 RAG", "在地推廣資料", "160 題", "幻覺 −10–20%", "規模小"],
];
const summary2 = [
  summary[0],
  ["[18]", "2024", "感測預測番茄病害", "KNN + BO", "土壤/氣候閾值", "Arduino 5 天", "報告 95%", "資料過短"],
  ["[21]", "2017", "Smith 期漏報", "—（規則）", "溫度 × RH 時數", "英國通報", "Hutton Criteria", "需在地校準"],
  ["[22]", "2023", "日曆噴藥浪費", "—（TOMCAST）", "葉濕 × 溫度 DSV", "田間 2020–22", "減藥有效", "單一地區"],
  ["[23]", "2025", "溫室噴藥時機", "—（經驗模型）", "積溫 + 葉濕", "溫室 2022–24", "誤差 ≤ 5.5 天", "需更多試驗"],
  ["[24]", "2023", "感測器擺放", "—", "葉濕驅動模型", "4 地 6 場", "冠層風險較高", "僅草莓"],
  ["[25]", "2021", "預警實地效益", "—", "灰黴 / 炭疽模型", "13 場試驗", "減藥 18–55%", "依賴葉濕"],
  ["[26]", "2023", "過度灌溉與根腐", "—", "土壤水分 / 微生物", "田間試驗", "19.51 vs 8.44", "單一作物"],
];
const colW = [0.55, 0.55, 1.45, 1.25, 1.35, 1.25, 1.4, 1.2];
s = content("Related Work", "Article Summary Table (1/2)：AI Technology");
table(s, summary, { colW, fontSize: 11, rowH: 0.42 });
s = content("Related Work", "Article Summary Table (2/2)：IoT & Domain");
table(s, summary2, { colW, fontSize: 11, rowH: 0.47 });
note(s, "完整版（含文字描述）見 Proposal 文件 §3.3；[15][16][17] 為 arXiv 預印本。", 4.95);

// 11 Research gap
s = content("Related Work", "Research Gap：從既有研究到本專題");
[
  ["Existing Research", "影像 AI 高準確；VLM / LLM 可對話；預警模型能減藥", C.background2, C.text2, C.text1],
  ["Limitations", "跨域失準、不會拒答；不讀現場資料、會幻覺；只預警不確診", "FBE3E0", C.accent6, C.text1],
  ["Research Gap", "缺少「同時」整合影像 + 感測 + 病理知識、會追問 / 拒答、附引用並嚴謹驗證的代理人", "FDF0CF", "7A5200", C.text1],
  ["Our Project", "AI Plant Doctor：LLM Planner × 影像模型 × IoT 病害模型 × RAG，證據融合 + 選擇性預測", C.accent1, C.background1, C.background1],
].forEach(([h, t, f, hc, bc], i) => {
  const x = 0.5 + i * 2.3;
  card(s, x, 1.3, 2.05, 3.2, h, t, { fill: f, hc, bc, bs: 13, hs: 16 });
  if (i < 3) s.addShape(pres.shapes.RIGHT_ARROW, { x: x + 2.07, y: 2.75, w: 0.21, h: 0.3, fill: { color: C.accent2 }, line: { color: C.accent2 }, flipH: false, objectName: oid("arrow") });
});

// 12 Q1 mindsets
pres.addSection({ title: "Deep Research" });
s = pres.addSlide({ masterName: "PD_SECTION", sectionTitle: "Deep Research" });
s.addText("Deep Research", { placeholder: "title" });
s.addText("5 Mindsets · 3 Controversies · 10 Questions", { placeholder: "body" });

s = content("Deep Research", "Q1. 植物病理專家的五個核心思維模式");
[
  ["M1", "病害三角", "寄主×病原×環境缺一不可 [20]", "→ 影像只是證據之一，必讀感測"],
  ["M2", "病徵 ≠ 病因", "以排除法鑑別診斷 [28]", "→ 維護假說集合 H，逐步排除"],
  ["M3", "先分生物 / 非生物", "均勻、邊界清楚多為非生物 [28][26]", "→ H 永遠包含缺水、肥傷等"],
  ["M4", "預防重於治療 IPM", "農藥為最後手段 [27][25]", "→ 建議分級；無引用不談藥"],
  ["M5", "天氣 × 時間", "葉濕時數 × 溫度決定感染 [21][22]", "→ DSV 累積 + 主動預警"],
].forEach(([b, h, e, d], i) => {
  const x = 0.5 + i * 1.82;
  card(s, x, 1.05, 1.7, 3.8, null, []);
  badge(s, x + 0.62, 1.2, b);
  s.addText([{ text: h, options: { bold: true, fontSize: 14, color: C.text2, breakLine: true, paraSpaceAfter: 6 } },
    { text: e, options: { fontSize: 12, color: C.text1, breakLine: true, paraSpaceAfter: 6 } },
    { text: d, options: { fontSize: 12, color: C.accent4, bold: true } }],
  { x: x + 0.12, y: 1.8, w: 1.46, h: 2.95, valign: "top", align: "left", margin: 0, isTextBox: true, objectName: oid("mind") });
});

// 13 Q2 controversies
s = content("Deep Research", "Q2. 三個最重要的專業爭論");
[
  ["實驗室準確 ↔ 田間泛化", "A：PlantVillage 99.35%、CDDM 91.5%", "B：外部 31.4%、2026 年 66.8%、VLM ~62%", "共識：報告跨域結果；影像僅為一項證據", "未解：多重感染、早期無症狀、長尾"],
  ["LLM 可及性 ↔ 幻覺安全", "A：FarmerChat 百萬用戶、成本降 99%", "B：情境幻覺 [17]、VLM 不宜獨立診斷", "共識：在地 RAG + 專家審核 + 人在迴圈", "未解：責任歸屬、安全性量化"],
  ["感測模型 ↔ 專家巡田", "A：SAS 減藥 18–55%；946 農場研究 [33]", "B：Smith 期失效、擺放敏感、採用率低", "共識：模型輔助巡田，須在地校準", "未解：台灣高溫多濕門檻、小農成本"],
].forEach(([h, a, b, c, u], i) => {
  const x = 0.5 + i * 3.05;
  card(s, x, 1.05, 2.9, 3.8, h, [a, b, c, u], { bs: 12, hs: 15 });
});
note(s, "結構：觀點 A ↔ 觀點 B → Evidence → Consensus → Unresolved Problems（詳見 Proposal §4.2）");

// 14 Q3 questions
s = content("Deep Research", "Q3. 十個深度理解問題");
const qs = [
  "Why｜為何 PlantVillage 99% 到田間可能 < 50%？",
  "What-if｜影像判晚疫病但 72h RH 都 < 70%？",
  "Trade-off｜提高拒答門檻 τ 的好處與代價？",
  "Failure｜整排均勻葉緣焦枯卻判細菌病？",
  "Evidence｜如何證明 TOMCAST 在台灣有效？",
  "Comparison｜葉濕感測器 vs RH≥90% 代理？",
  "Design｜為何用對數線性融合而非 LLM 直判？",
  "Real-world｜只說「葉子黃了」沒照片怎麼辦？",
  "Why｜為何過度澆水會讓「病害」變多？",
  "Ethics｜系統該直接推薦藥名與稀釋倍數嗎？",
];
qs.forEach((q, i) => {
  const x = 0.5 + Math.floor(i / 5) * 4.6, y = 1.05 + (i % 5) * 0.76;
  badge(s, x, y + 0.08, String(i + 1), i % 2 ? C.accent4 : C.accent1);
  const [t, body] = q.split("｜");
  s.addText([{ text: t + "  ", options: { bold: true, color: C.accent5, fontSize: 12 } }, { text: body, options: { color: C.text1, fontSize: 14 } }], { x: x + 0.6, y, w: 3.85, h: 0.62, valign: "middle", margin: 0, isTextBox: true, objectName: oid("q") });
});

// 15 Agent design
pres.addSection({ title: "Proposed Scheme" });
s = pres.addSlide({ masterName: "PD_SECTION", sectionTitle: "Proposed Scheme" });
s.addText("Proposed Scheme", { placeholder: "title" });
s.addText("Agent Design · Architecture · Flowchart · Pseudocode", { placeholder: "body" });

s = content("Proposed Scheme", "Cure：會「看、量、查、問、想」的植物醫師");
[
  ["看", "影像模型", "校準機率 + OOD 偵測"],
  ["量", "IoT 感測", "溫濕度、土壤、光照、葉濕"],
  ["查", "知識庫", "RAG + 鑑別知識圖譜"],
  ["問", "追問", "信心不足時主動問診"],
  ["想", "推理決策", "證據融合 + IPM 建議"],
].forEach(([k, h, t], i) => {
  const x = 0.5 + i * 1.82;
  s.addShape(pres.shapes.OVAL, { x: x + 0.35, y: 1.15, w: 1.0, h: 1.0, fill: { color: i === 3 ? C.accent3 : C.accent1 }, line: { color: i === 3 ? C.accent3 : C.accent1 }, objectName: oid("verb") });
  s.addText(k, { x: x + 0.35, y: 1.15, w: 1.0, h: 1.0, align: "center", valign: "middle", fontSize: 28, bold: true, color: C.background1, margin: 0, isTextBox: true, objectName: oid("verbt") });
  s.addText([{ text: h, options: { bold: true, fontSize: 15, color: C.text2, breakLine: true } }, { text: t, options: { fontSize: 12, color: C.text1 } }], { x, y: 2.3, w: 1.7, h: 0.9, align: "center", valign: "top", margin: 0, isTextBox: true, objectName: oid("verbd") });
});
card(s, 0.5, 3.4, 9.0, 1.45, "情境範例", "溫室番茄出現褐色輪紋病斑 → 使用者用 LINE 拍照 → 代理人讀取 72 小時感測（14 小時葉濕、22°C）→ 影像 0.85 早疫病、TOMCAST DSV=3 支持 → 給出「摘除病葉、改善通風、降低葉面濕潤」等 IPM 建議與引用。", { bs: 13 });

// 16 Architecture
s = content("Proposed Scheme", "System Architecture（模組 ①–⑧）");
bigFigure(s, "architecture.png", "AI Plant Doctor system architecture with modules 1 to 8", "fig-architecture");

// 17 Modules
s = content("Proposed Scheme", "模組說明");
[
  ["①", "User / Scenario", "家庭園藝、溫室番茄農；LINE Bot / Web"],
  ["②", "Query / Input", "文字、葉片影像、植物 ID、5 分鐘感測串流"],
  ["③", "Planner Agent", "意圖、任務分解、ReAct 工具呼叫、Guardrail"],
  ["④", "Data Acquisition", "InfluxDB、氣象署 API、影像、紀錄、向量檢索"],
  ["⑤", "Analytics Engine", "影像模型 + VPD / 葉濕 + TOMCAST 風險"],
  ["⑥", "Domain Knowledge", "病害三角、鑑別 KG、RAG、IPM 規則"],
  ["⑦", "Decision", "證據融合、τ 門檻、追問 / 轉介、IPM 建議"],
  ["⑧", "Output", "報告、證據卡、預警推播、使用者回饋"],
].forEach(([b, h, t], i) => {
  const x = 0.5 + (i % 2) * 4.6, y = 1.0 + Math.floor(i / 2) * 0.98;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x, y, w: 4.4, h: 0.86, rectRadius: 0.08, fill: { color: C.background2 }, line: { color: C.background2 }, objectName: oid("mod") });
  badge(s, x + 0.15, y + 0.2, b);
  s.addText([{ text: h, options: { bold: true, fontSize: 14, color: C.text2, breakLine: true } }, { text: t, options: { fontSize: 12, color: C.text1 } }], { x: x + 0.75, y: y + 0.05, w: 3.55, h: 0.76, valign: "middle", margin: 0, isTextBox: true, objectName: oid("modt") });
});

// 18 Flowchart
s = content("Proposed Scheme", "Flowchart：完整處理流程");
bigFigure(s, "flowchart_wide.png", "Processing flowchart with decisions, loops, exceptions and human-in-the-loop", "fig-flowchart");
s.addNotes("流程由上排左至右、再由下排右至左。紅色為 Exception / Human / Loop，藍色為無影像分支。");
s = content("Proposed Scheme", "Flowchart：關鍵分支說明");
card(s, 0.5, 1.0, 9.0, 3.85, "Decision · Loop · Exception · Human-in-the-loop", [
  "Decision：有無影像？影像品質？資料完整？信心 ≥ τ？",
  "Loop：品質差 → 請使用者重拍；信心不足 → 追問後回到 ③ 重新規劃",
  "Exception：感測缺值 → 補值並降低環境證據權重",
  "Human-in-the-loop：追問 2 輪仍不確定 → 轉介植物醫師",
  "Output：報告 + 證據卡 + 回饋寫回紀錄",
], { bullet: true, bs: 14 });

// 19 Pseudocode
s = content("Proposed Scheme", "Pseudocode：Algorithm 1（Agent 鑑別診斷迴圈）");
const algo = [
  "Algorithm 1: AI Plant Doctor Agent",
  "Input : query Q, image I (optional), plant p, answers A",
  "Output: report R (status, diagnosis D, advice, evidence, citations)",
  "01: intent ← LLM.classify(Q); tasks ← LLM.decompose(Q)",
  "02: if I ≠ ∅: if not QualityOK(I): return RETAKE_PHOTO",
  "03:     (P_img, ood) ← ImageModel.predict_calibrated(I)",
  "04: S ← Preprocess(get_sensor_window(p, 72h)), W ← get_weather(p)",
  "05: if Missing(S) > 30%: w_env ← w_env / 2          ▷ exception",
  "06: P_env ← EnvironmentalPrior(S, W)                ▷ Algorithm 2",
  "07: docs ← search_kb(Q ⊕ A); P_kb ← KG.prior(symptoms)",
  "08: H ← Candidates(P_img, P_env, P_kb) ∪ AbioticCauses",
  "09: D ← Fuse(P_img, P_env, P_kb, ood); (h*, c) ← top(D)",
  "10: if c < τ or argmax(P_img) ≠ h*:",
  "11:     if |A| ≥ 2: return REFER_EXPERT(D)",
  "12:     return FOLLOW_UP(D, LLM.questions(H))       ▷ loop",
  "13: rec ← LLM.generate(h*, docs, 'IPM tiers; cite all')",
  "14: rec ← RemoveUncited(rec, docs); SaveHistory(p, R)",
  "15: return R = (OK, D, rec, evidence, docs)",
];
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 0.5, y: 0.98, w: 9.0, h: 3.95, rectRadius: 0.06, fill: { color: "1E2B1F" }, line: { color: "1E2B1F" }, objectName: "code-bg" });
s.addText(algo.map((l, i) => ({ text: l, options: { breakLine: i < algo.length - 1, color: i < 3 ? "F2B134" : "E8F0E0", bold: i === 0 } })), { x: 0.7, y: 1.05, w: 8.6, h: 3.8, fontFace: "Consolas", fontSize: 11, valign: "top", margin: 0, isTextBox: true, objectName: "code-text" });
s.addNotes("完整 24 行版本與 Algorithm 2 見 Proposal §5.3；兩者已在 src/plant_doctor 實作並通過 7 項測試。");

// 20 Fusion and risk model
s = content("Proposed Scheme", "核心方法：證據融合 + 病害風險模型（Algorithm 2）");
card(s, 0.5, 1.0, 4.4, 3.85, "⑦ 對數線性證據融合", [
  "score(h) ∝ P_img(h|I)^w1 · P_env(h|S)^w2 · P_kb(h|K)^w3",
  "初始權重 w = (1.0, 0.6, 0.4)，以驗證集調整",
  "任一證據強烈矛盾即可「否決」假說",
  "OOD 影像 → w1 = 0，只用環境與知識",
  "Top-1 < τ 或影像與環境衝突 → 追問",
], { bullet: true, bs: 14 });
card(s, 5.1, 1.0, 4.4, 3.85, "⑤ 環境先驗（已實作）", [
  "VPD = SVP(T)·(1 − RH/100)，FAO-56 [37]",
  "葉濕時數：感測器，或以 RH ≥ 90% 代理",
  "TOMCAST DSV(葉濕時數, 溫度) ∈ 0..4 [36]",
  "累積 DSV ≥ 15 → 主動推播預警 [22]",
  "範例：14h 葉濕 @22°C → DSV 3 → 早疫病先驗 0.75",
], { bullet: true, bs: 13, fill: "F3E9DF", hc: C.accent5 });

// 21 Experiments
pres.addSection({ title: "Evaluation" });
s = content("Evaluation", "Experiments：資料、基準與指標");
card(s, 0.5, 1.0, 2.9, 3.85, "Dataset / Case", [
  "PlantVillage 番茄 10 類（訓練）",
  "PlantDoc、TOM2024（跨域測試）",
  "自收溫室影像約 300 張 + 同步感測",
  "4–6 週溫室 / 陽台個案部署",
], { bullet: true, bs: 13 });
card(s, 3.55, 1.0, 2.9, 3.85, "Baselines / Ablation", [
  "B1 純影像 EfficientNet",
  "B2 Zero-shot VLM",
  "B3 無工具 LLM 聊天機器人",
  "B4 純規則 TOMCAST",
  "消融：−感測、−RAG、−追問、−非生物",
], { bullet: true, bs: 13 });
card(s, 6.6, 1.0, 2.9, 3.85, "Metrics", [
  "Macro-F1、ECE、coverage–risk / AURC",
  "建議引用支持率（反幻覺）",
  "專家評分：正確 / 安全 / 可行",
  "預警 precision / recall、提前天數",
  "延遲 < 10 s、SUS（n ≥ 10）",
], { bullet: true, bs: 13 });

// 22 Expected outcomes + timeline
s = content("Evaluation", "Expected Outcomes & Timeline");
card(s, 0.5, 1.0, 4.2, 3.85, "Expected Outcomes（尚未實驗）", [
  "加入環境先驗與追問後，田間 Macro-F1 高於純影像基準",
  "能正確拒答不確定案例：同覆蓋率下風險更低",
  "引用約束降低無依據建議的比例",
  "交付可重現的開源 AIoT 代理人與 DESIGN.md",
], { bullet: true, bs: 14 });
[["W1–2", "Proposal、Repo、硬體"], ["W3–4", "IoT 管線、風險模型"], ["W5–7", "影像模型、OOD、校準"], ["W8–9", "RAG、KG、Planner"], ["W10–11", "LINE/Web、個案部署"], ["W12–13", "實驗、專家評分"], ["W14–15", "Final PPT、影片、交付"]].forEach(([w, t], i) => {
  const y = 1.0 + i * 0.55;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 4.95, y, w: 1.05, h: 0.45, rectRadius: 0.06, fill: { color: i === 0 ? C.accent3 : C.accent1 }, line: { color: i === 0 ? C.accent3 : C.accent1 }, objectName: oid("wk") });
  s.addText(w, { x: 4.95, y, w: 1.05, h: 0.45, align: "center", valign: "middle", fontSize: 12, bold: true, color: C.background1, margin: 0, isTextBox: true, objectName: oid("wkt") });
  s.addText(t, { x: 6.15, y, w: 3.35, h: 0.45, valign: "middle", fontSize: 13, color: C.text1, margin: 0, isTextBox: true, objectName: oid("wkd") });
});

// 23 GitHub & close
pres.addSection({ title: "Closing" });
s = content("Closing", "GitHub Repository & DESIGN.md");
card(s, 0.5, 1.0, 4.4, 3.85, "Repository 結構", [
  "README.md：介紹、安裝、執行",
  "DESIGN.md：需求→架構→元件→資料→演算法→實作對照",
  "docs/：Proposal（md / docx / pptx）、架構圖、流程圖",
  "src/plant_doctor/：風險模型、證據融合、Agent 骨架",
  "tests/：7 項測試全數通過",
], { bullet: true, bs: 14 });
s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: 5.1, y: 1.0, w: 4.4, h: 3.85, rectRadius: 0.08, fill: { color: "1E2B1F" }, line: { color: "1E2B1F" }, objectName: "run-bg" });
s.addText([
  { text: "$ pip install -r requirements.txt", options: { breakLine: true } },
  { text: "$ python -m pytest", options: { breakLine: true } },
  { text: ".......  7 passed", options: { color: "97BC62", breakLine: true } },
  { text: " ", options: { breakLine: true } },
  { text: ">>> environmental_prior(", options: { breakLine: true } },
  { text: "...   [22]*24, [95]*14+[70]*10)", options: { breakLine: true } },
  { text: "{'early_blight': 0.75,", options: { color: "F2B134", breakLine: true } },
  { text: " 'gray_mold': 0.58, ...}", options: { color: "F2B134" } },
], { x: 5.3, y: 1.15, w: 4.0, h: 3.6, fontFace: "Consolas", fontSize: 12, color: "E8F0E0", valign: "top", margin: 0, isTextBox: true, objectName: "run-text" });

s = pres.addSlide({ masterName: "PD_TITLE", sectionTitle: "Closing" });
s.addText("Thank You · Q&A", { placeholder: "title" });
s.addText("AI Plant Doctor：不只是一個模型，也不只是聊天機器人——\n而是懂病理、會取得資料、會推理、知道自己何時不確定的 Domain AI Agent。", { placeholder: "body" });

pres.writeFile({ fileName: OUT }).then(async () => {
  const themePath = process.argv[2];
  if (themePath) {
    const { applyTheme } = require(themePath);
    await applyTheme(OUT, THEME);
  }
  console.log("wrote", OUT);
});
