// Visual system of the team's Week 8 deck (docs/progress_week8.pptx), rebuilt for pptxgenjs.
// 13.33" x 7.5", Arial, white slides, numbered header + rule, bordered cards with a top strip.
const COL = {
  navy: "10243E", ink: "172033", muted: "5C6678", bg: "F6F8FB", rule: "DCEBFA", track: "D9DFE8",
  blue: "2F67C7", steel: "587FB8", green: "2E7D6A", red: "C85656", gold: "D8A33A", tint: "EEF4FC",
  white: "FFFFFF",
};
const FONT = "Arial";

function header(slide, num, title, subtitle) {
  slide.addText(String(num).padStart(2, "0"), { x: 0.56, y: 0.35, w: 0.6, h: 0.35, fontFace: FONT,
    fontSize: 11.25, bold: true, color: COL.blue, margin: 0, isTextBox: true });
  slide.addText(title, { x: 1.17, y: 0.27, w: 11.4, h: 0.6, fontFace: FONT, fontSize: 24, bold: true,
    color: COL.navy, margin: 0, valign: "middle", isTextBox: true });
  if (subtitle) slide.addText(subtitle, { x: 1.17, y: 0.83, w: 11.4, h: 0.3, fontFace: FONT,
    fontSize: 11, color: COL.muted, margin: 0, isTextBox: true });
  slide.addShape("rect", { x: 0.56, y: 1.17, w: 12.21, h: 0.02, fill: { color: COL.rule }, line: { color: COL.rule, width: 0 } });
}

function footer(slide, text) {
  slide.addText(text, { x: 0.56, y: 7.02, w: 12.2, h: 0.3, fontFace: FONT, fontSize: 9,
    color: COL.muted, margin: 0, isTextBox: true });
}

// Bordered card with a coloured top strip, a small caps label and body text
function card(slide, { x, y, w, h, color, label, body, bodySize = 12.5, title, titleSize = 16 }) {
  slide.addShape("roundRect", { x, y, w, h, rectRadius: 0.08, fill: { color: COL.bg }, line: { color, width: 1 } });
  slide.addShape("roundRect", { x, y, w, h: 0.08, rectRadius: 0.04, fill: { color }, line: { color, width: 0 } });
  let cy = y + 0.2;
  if (label) {
    slide.addText(label, { x: x + 0.2, y: cy, w: w - 0.4, h: 0.3, fontFace: FONT, fontSize: 10.5,
      bold: true, color, margin: 0, isTextBox: true });
    cy += 0.32;
  }
  if (title) {
    slide.addText(title, { x: x + 0.2, y: cy, w: w - 0.4, h: 0.5, fontFace: FONT, fontSize: titleSize,
      bold: true, color: COL.navy, margin: 0, valign: "top", isTextBox: true });
    cy += 0.55;
  }
  if (body) slide.addText(body, { x: x + 0.2, y: cy, w: w - 0.4, h: y + h - cy - 0.12, fontFace: FONT,
    fontSize: bodySize, color: COL.ink, margin: 0, valign: "top", paraSpaceAfter: 4, isTextBox: true });
}

// Big-number tile
function stat(slide, { x, y, w, h, color, value, caption, valueSize = 30 }) {
  card(slide, { x, y, w, h, color });
  slide.addText(value, { x: x + 0.2, y: y + 0.25, w: w - 0.4, h: 0.75, fontFace: FONT, fontSize: valueSize,
    bold: true, color, margin: 0, valign: "middle", isTextBox: true });
  slide.addText(caption, { x: x + 0.2, y: y + 1.05, w: w - 0.4, h: h - 1.15, fontFace: FONT, fontSize: 12,
    color: COL.ink, margin: 0, valign: "top", isTextBox: true });
}

// Bullet list as runs
function bullets(items, size = 13) {
  return items.map((t, i) => ({ text: t, options: { bullet: { indent: 14 }, breakLine: i < items.length - 1,
    fontSize: size, paraSpaceAfter: 5 } }));
}

// Simple table with the deck's look; rows[0] is the header
function table(slide, rows, { x, y, w, colW, fontSize = 12, highlightCol, rowH = 0.36 } = {}) {
  const data = rows.map((r, i) => r.map((c, j) => ({
    text: String(c),
    options: {
      bold: i === 0 || j === 0, color: i === 0 ? COL.white : COL.ink, fontFace: FONT, fontSize,
      fill: { color: i === 0 ? COL.navy : (j === highlightCol ? COL.tint : (i % 2 ? COL.white : COL.bg)) },
      align: j === 0 ? "left" : "center", valign: "middle", margin: [3, 6, 3, 6],
    },
  })));
  slide.addTable(data, { x, y, w, colW, border: { type: "solid", pt: 0.5, color: COL.track }, rowH });
}

module.exports = { COL, FONT, header, footer, card, stat, bullets, table };
