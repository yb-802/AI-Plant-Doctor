// Build docs/Proposal.docx from docs/Proposal.md (subset of Markdown).
// Usage: npm install docx && node docs/build/build_docx.js
const fs = require("fs");
const path = require("path");
const {
  Document, Packer, Paragraph, TextRun, HeadingLevel, Table, TableRow, TableCell, WidthType,
  ShadingType, ImageRun, AlignmentType, LevelFormat, BorderStyle, TableOfContents, PageBreak,
  Footer, PageNumber, PageOrientation,
} = require("docx");

const DOCS = path.resolve(__dirname, "..");
const md = fs.readFileSync(path.join(DOCS, "Proposal.md"), "utf8").replace(/\r/g, "").split("\n");

const FONT = { ascii: "Calibri", hAnsi: "Calibri", eastAsia: "Microsoft JhengHei", cs: "Calibri" };
const MONO = { ascii: "Consolas", hAnsi: "Consolas", eastAsia: "Microsoft JhengHei", cs: "Consolas" };
const GREEN = "2C5F2D";
const PAGE_W = 11906, MARGIN = 1134, CONTENT_W = PAGE_W - 2 * MARGIN;

// inline: **bold**, *italic*, `code`
function runs(text, base = {}) {
  const out = [];
  const re = /(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)/g;
  let last = 0, m;
  while ((m = re.exec(text))) {
    if (m.index > last) out.push(new TextRun({ text: text.slice(last, m.index), font: FONT, ...base }));
    const t = m[0];
    if (t.startsWith("**")) out.push(new TextRun({ text: t.slice(2, -2), bold: true, font: FONT, ...base }));
    else if (t.startsWith("`")) out.push(new TextRun({ text: t.slice(1, -1), font: MONO, size: 18, ...base }));
    else out.push(new TextRun({ text: t.slice(1, -1), italics: true, font: FONT, ...base }));
    last = m.index + t.length;
  }
  if (last < text.length) out.push(new TextRun({ text: text.slice(last), font: FONT, ...base }));
  return out;
}

const cellBorder = { style: BorderStyle.SINGLE, size: 4, color: "9DB89A" };
function table(rows) {
  const cells = rows.map(r => r.replace(/^\||\|$/g, "").split("|").map(c => c.trim()));
  const header = cells[0], body = cells.slice(2);
  const n = header.length;
  const len = s => [...s].reduce((a, ch) => a + (ch.charCodeAt(0) > 255 ? 2 : 1), 0);
  const weight = header.map((h, i) => Math.max(6, Math.min(60, Math.max(len(h), ...body.map(r => len(r[i] || ""))))));
  const sum = weight.reduce((a, b) => a + b, 0);
  const widths = weight.map(w => Math.floor((w / sum) * CONTENT_W));
  widths[n - 1] += CONTENT_W - widths.reduce((a, b) => a + b, 0);
  const fs = n >= 7 ? 15 : 18;
  const mk = (txt, i, isHead) => new TableCell({
    width: { size: widths[i], type: WidthType.DXA },
    shading: isHead ? { type: ShadingType.CLEAR, fill: GREEN, color: "auto" } : undefined,
    borders: { top: cellBorder, bottom: cellBorder, left: cellBorder, right: cellBorder },
    margins: { top: 40, bottom: 40, left: 70, right: 70 },
    children: [new Paragraph({ children: runs(txt, { size: fs, ...(isHead ? { bold: true, color: "FFFFFF" } : {}) }) })],
  });
  return new Table({
    width: { size: CONTENT_W, type: WidthType.DXA },
    columnWidths: widths,
    rows: [
      new TableRow({ tableHeader: true, children: header.map((h, i) => mk(h, i, true)) }),
      ...body.map(r => new TableRow({ children: header.map((_, i) => mk(r[i] || "", i, false)) })),
    ],
  });
}

function image(rel, landscape) {
  const p = path.join(DOCS, rel);
  const buf = fs.readFileSync(p);
  const w = buf.readUInt32BE(16), h = buf.readUInt32BE(20); // PNG IHDR
  const maxW = landscape ? 965 : 640, maxH = landscape ? 520 : 880;
  let dw = maxW, dh = Math.round((h / w) * maxW);
  if (dh > maxH) { dh = maxH; dw = Math.round((w / h) * maxH); }
  return new Paragraph({ alignment: AlignmentType.CENTER, children: [new ImageRun({ type: "png", data: buf, transformation: { width: dw, height: dh } })] });
}

// sections: portrait by default; the architecture figure gets its own landscape page
const sections = [];
let children = [];
let landscape = false;
let lastH1 = -1;
const footer = () => new Footer({ children: [new Paragraph({ alignment: AlignmentType.CENTER,
  children: [new TextRun({ children: ["AI Plant Doctor — Proposal  |  ", PageNumber.CURRENT], font: FONT, size: 18, color: "777777" })] })] });
function flush(nextLandscape) {
  const size = landscape
    ? { width: PAGE_W, height: 16838, orientation: PageOrientation.LANDSCAPE }
    : { width: PAGE_W, height: 16838 };
  sections.push({ properties: { page: { size, margin: { top: 1134, bottom: 1134, left: MARGIN, right: MARGIN } } },
    footers: { default: footer() }, children });
  children = [];
  landscape = nextLandscape;
}
const nextNonBlank = k => { k++; while (k < md.length && !md[k].trim()) k++; return md[k] || ""; };
let i = 0;
let firstH2 = true;
let numInst = 0, prevNum = false;
while (i < md.length) {
  const line = md[i];
  if (line.startsWith("```")) {
    const code = [];
    i++;
    while (i < md.length && !md[i].startsWith("```")) code.push(md[i++]);
    i++;
    code.forEach((c, k) => children.push(new Paragraph({
      shading: { type: ShadingType.CLEAR, fill: "F2F5EF", color: "auto" },
      spacing: { before: k === 0 ? 120 : 0, after: k === code.length - 1 ? 120 : 0, line: 260 },
      children: [new TextRun({ text: c || " ", font: MONO, size: 17 })],
    })));
    continue;
  }
  if (line.startsWith("|")) {
    const rows = [];
    while (i < md.length && md[i].startsWith("|")) rows.push(md[i++]);
    children.push(table(rows));
    children.push(new Paragraph({ children: [] }));
    continue;
  }
  if (line.startsWith("# ")) {
    children.push(new Paragraph({ heading: HeadingLevel.TITLE, alignment: AlignmentType.CENTER, children: runs(line.slice(2)) }));
    // English subtitle and meta lines follow
    i++;
    while (i < md.length && !md[i].startsWith("## ")) {
      if (md[i].trim()) children.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 160 },
        children: runs(md[i], { size: 22, color: "444444" }) }));
      i++;
    }
    children.push(new Paragraph({ children: [new TextRun({ text: "目錄 Table of Contents", bold: true, font: FONT, size: 26, color: GREEN })] }));
    children.push(new TableOfContents("TOC", { hyperlink: true, headingStyleRange: "1-2" }));
    continue;
  }
  if (line.startsWith("## ")) {
    if (!firstH2 || true) children.push(new Paragraph({ children: [new PageBreak()] }));
    firstH2 = false;
    children.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: runs(line.slice(3)) }));
    lastH1 = children.length - 1;
  } else if (line.startsWith("### ")) {
    if (/architecture\.png/.test(nextNonBlank(i))) {
      // move a just-written chapter heading (and its page break) onto the landscape page
      const carry = lastH1 === children.length - 1 ? children.splice(lastH1 - 1, 2).slice(1) : [];
      flush(true);
      children.push(...carry);
    }
    children.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: runs(line.slice(4)) }));
  } else if (/^!\[.*\]\((.+)\)/.test(line)) {
    children.push(image(line.match(/^!\[.*\]\((.+)\)/)[1], landscape));
  } else if (line.startsWith("> ")) {
    children.push(new Paragraph({ indent: { left: 567 }, spacing: { before: 120, after: 120 },
      border: { left: { style: BorderStyle.SINGLE, size: 18, color: "97BC62", space: 8 } },
      children: runs(line.slice(2), { italics: true }) }));
  } else if (/^\d+\. /.test(line)) {
    if (!prevNum) numInst++;
    children.push(new Paragraph({ numbering: { reference: "num", level: 0, instance: numInst }, children: runs(line.replace(/^\d+\. /, "")) }));
  } else if (/^\s*- /.test(line)) {
    const lvl = line.match(/^\s*/)[0].length >= 2 ? 1 : 0;
    children.push(new Paragraph({ numbering: { reference: "bul", level: lvl }, children: runs(line.replace(/^\s*- /, "")) }));
  } else if (/^\*圖/.test(line)) {
    children.push(new Paragraph({ alignment: AlignmentType.CENTER, spacing: { after: 200 }, children: runs(line.slice(1, -1), { size: 19, color: "555555" }) }));
    if (landscape) flush(false);
  } else if (/^\[\d+\]/.test(line)) {
    children.push(new Paragraph({ indent: { left: 567, hanging: 567 }, spacing: { after: 80 }, children: runs(line, { size: 19 }) }));
  } else if (line.trim()) {
    children.push(new Paragraph({ children: runs(line) }));
  }
  prevNum = /^\d+\. /.test(line);
  i++;
}
flush(false);

const doc = new Document({
  creator: "AI Plant Doctor Team",
  title: "AI Plant Doctor — Final Project Proposal",
  features: { updateFields: true },
  styles: {
    default: { document: { run: { font: FONT, size: 22 }, paragraph: { spacing: { after: 120, line: 320 } } } },
    paragraphStyles: [
      { id: "Title", name: "Title", basedOn: "Normal", next: "Normal",
        run: { font: FONT, size: 40, bold: true, color: GREEN }, paragraph: { spacing: { before: 1800, after: 300 }, keepNext: true } },
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 32, bold: true, color: GREEN }, paragraph: { spacing: { before: 240, after: 200 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", quickFormat: true,
        run: { font: FONT, size: 26, bold: true, color: "3E7A3F" }, paragraph: { spacing: { before: 240, after: 120 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: {
    config: [
      { reference: "bul", levels: [
        { level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 567, hanging: 283 } } } },
        { level: 1, format: LevelFormat.BULLET, text: "◦", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 1134, hanging: 283 } } } }] },
      { reference: "num", levels: [
        { level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 567, hanging: 283 } } } }] },
    ],
  },
  sections,
});

Packer.toBuffer(doc).then(buf => {
  fs.writeFileSync(path.join(DOCS, "Proposal.docx"), buf);
  console.log("wrote", path.join(DOCS, "Proposal.docx"));
});
