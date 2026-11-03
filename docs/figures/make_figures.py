"""Generate the proposal figures.

Run:  python docs/figures/make_figures.py
Outputs (docs/figures/):
  architecture.png    System Architecture, modules ①–⑧ (landscape; slides, README)
  architecture_tall.png  Same architecture, portrait (Word document)
  flowchart.png       Processing flowchart, portrait (Word document)
  flowchart_wide.png  Same flowchart, landscape snake layout (slides)

All drawing coordinates are in inches, so font sizes are real point sizes on the canvas.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon

plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "Noto Sans CJK TC", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

OUT = Path(__file__).resolve().parent
DPI = 200

GREEN = "#2C5F2D"
LIGHT = "#EAF3E0"
MID = "#D3E7C1"
SOIL = "#8B5E3C"
SOIL_BG = "#F3E9DF"
SKY = "#DCEBF5"
BLUE = "#1C6E8C"
AMBER = "#F2B134"
AMBER_BG = "#FCEBC4"
AMBER_EC = "#B07A10"
RED = "#B03A2E"
RED_BG = "#FBE3E0"
GREY = "#4A4A4A"
WHITE = "#FFFFFF"
INK = "#1E241E"

# stage colours for the flowcharts: (face, edge, text)
STAGE = {
    "input": (SKY, BLUE, INK),
    "proc": (LIGHT, GREEN, INK),
    "ai": (MID, GREEN, INK),
    "decision": (AMBER_BG, AMBER_EC, INK),
    "output": (SKY, BLUE, INK),
    "term": (GREEN, GREEN, WHITE),
    "side": (RED_BG, RED, INK),
}


def canvas(w, h):
    fig = plt.figure(figsize=(w, h), dpi=DPI)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, w)
    ax.set_ylim(0, h)
    ax.axis("off")
    return fig, ax


def text_block(ax, cx, cy, text, fs, color=INK, bold_first=True, ha="center", x_left=None):
    """Draw multi-line text centred on (cx, cy); first line bold."""
    lines = text.split("\n")
    lh = fs / 72 * 1.38
    top = cy + lh * (len(lines) - 1) / 2
    for k, ln in enumerate(lines):
        ax.text(cx if ha == "center" else x_left, top - k * lh, ln, ha=ha, va="center", fontsize=fs,
                color=color, fontweight="bold" if (bold_first and k == 0 and len(lines) > 1) else "normal")


def rbox(ax, cx, cy, w, h, text, fc, ec, tc=INK, fs=13, bold_first=True, lw=2.0, r=0.08):
    ax.add_patch(FancyBboxPatch((cx - w / 2, cy - h / 2), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                fc=fc, ec=ec, lw=lw))
    text_block(ax, cx, cy, text, fs, tc, bold_first)


def diamond(ax, cx, cy, w, h, text, fs=13):
    ax.add_patch(Polygon([(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)],
                         closed=True, fc=AMBER, ec=AMBER_EC, lw=2.0))
    text_block(ax, cx, cy, text, fs, "#3B2700", bold_first=False)


def arrow(ax, x1, y1, x2, y2, label=None, color=GREY, ls="-", lx=0.0, ly=0.0, fs=11, lw=2.0):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, ls=ls, mutation_scale=20,
                                shrinkA=0, shrinkB=0))
    if label:
        ax.text((x1 + x2) / 2 + lx, (y1 + y2) / 2 + ly, label, fontsize=fs, color=color, ha="center",
                va="center", bbox=dict(fc=WHITE, ec="none", pad=1.5))


def path(ax, xs, ys, color=GREY, ls="-", label=None, lpos=None, fs=11, lw=2.0):
    """Orthogonal poly-line ending in an arrow head. lpos=(x, y) places the label."""
    ax.plot(xs[:-1], ys[:-1], color=color, lw=lw, ls=ls, solid_capstyle="butt")
    arrow(ax, xs[-2], ys[-2], xs[-1], ys[-1], color=color, ls=ls, lw=lw)
    if label:
        ax.text(*lpos, label, fontsize=fs, color=color, ha="center", va="center",
                bbox=dict(fc=WHITE, ec="none", pad=1.5))


def module(ax, x, y, w, h, title, lines, fc, ec, tc, fs_t=15.5, fs=13.5, lc=INK, cols=1):
    """Architecture module: rounded box, bold title, left-aligned lines (optionally in columns)."""
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=0.12", fc=fc, ec=ec, lw=2.2))
    ax.text(x + w / 2, y + h - fs_t / 72 * 1.3, title, ha="center", va="center", fontsize=fs_t,
            fontweight="bold", color=tc)
    lh = fs / 72 * 1.55
    first = fs_t / 72 * 2.6 + fs / 72 * 0.5
    per_col = -(-len(lines) // cols)
    for k, ln in enumerate(lines):
        c, r = divmod(k, per_col)
        ax.text(x + 0.18 + c * (w / cols), y + h - first - r * lh, ln, ha="left", va="center", fontsize=fs, color=lc)


# ================================================================== architecture (portrait)
def architecture_tall():
    """Portrait version for the Word document: modules ①–⑧ flow top → bottom."""
    W, H = 12.0, 17.0
    fig, ax = canvas(W, H)
    ax.text(W / 2, H - 0.35, "AI Plant Doctor — System Architecture", ha="center", va="center",
            fontsize=24, fontweight="bold", color=GREEN)
    L, R, CW = 0.70, 6.40, 4.90                      # left / right column x, column width
    FT, FB = 18, 16                                  # title / body font size
    rows = {1: (13.80, 2.00), 2: (11.05, 2.00), 3: (7.25, 3.05), 4: (3.80, 2.70), 5: (0.35, 2.70)}
    y1, h1 = rows[1]; y2, h2 = rows[2]; y3, h3 = rows[3]; y4, h4 = rows[4]; y5, h5 = rows[5]

    module(ax, L, y1, CW, h1, "① User / Scenario", ["家庭園藝・溫室番茄農", "LINE Bot・Web 儀表板", "拍照提問・接收預警"],
           SKY, BLUE, BLUE, FT, FB)
    module(ax, R, y1, CW, h1, "② Query / Input", ["文字問題 Q・葉片影像 I", "植物 ID・位置", "感測串流 S(t)"],
           SKY, BLUE, BLUE, FT, FB)
    module(ax, L, y2, R + CW - L, h2, "③ Planner & Reasoning Agent (LLM)",
           ["意圖分類・任務分解", "ReAct 工具呼叫", "鑑別假說 H = {h1..hk}",
            "證據不足 → 追問 (Loop)", "Guardrail：無引用不談用藥", "可替換：雲端 / 本地 LLM"],
           GREEN, GREEN, WHITE, FT, FB, lc=WHITE, cols=2)
    module(ax, L, y3, CW, h3, "④ Data Acquisition / Retrieval",
           ["感測窗 → InfluxDB", "氣象署 Open Data API", "影像・照護紀錄", "知識庫向量檢索",
            "前處理：補值・去離群", "影像品質檢查 → 重拍"], LIGHT, GREEN, GREEN, FT, FB)
    iot_h = 2.40
    module(ax, R, y3 + h3 - iot_h, CW, iot_h, "IoT Sensor Node",
           ["ESP32 + SHT31 溫濕度", "土壤濕度・光照", "葉面濕潤感測器", "每 5 分鐘 → MQTT"], SOIL_BG, SOIL, SOIL, FT, FB)
    module(ax, L, y4, CW, h4, "⑤ Analytics Engine",
           ["5a 影像模型 ViT / CNN", "     溫度校準 + OOD 偵測", "5b VPD・葉濕時數", "5c TOMCAST DSV",
            "     灰黴病風險指數"], LIGHT, GREEN, GREEN, FT, FB)
    module(ax, R, y4, CW, h4, "⑥ Domain Knowledge",
           ["病害三角 寄主×病原×環境", "症狀→病因 鑑別知識圖譜", "生物性 vs 非生物性", "RAG：植保手冊・推廣文件",
            "IPM 分級防治規則"], SOIL_BG, SOIL, SOIL, FT, FB)
    module(ax, L, y5, CW, h5, "⑦ Decision / Recommendation",
           ["證據融合 P(h | I, S, K)", "鑑別診斷排序 + 信心值", "信心 < τ → 追問 / 轉介", "IPM：栽培→物理→生物",
            "        →化學 (最後手段)"], AMBER, AMBER_EC, "#4A3000", FT, FB)
    module(ax, R, y5, CW, h5, "⑧ Output & Interaction",
           ["診斷報告 + 信心值", "證據卡：熱圖・趨勢・引用", "照護排程・預警推播", "使用者回饋 → 寫回紀錄"],
           SKY, BLUE, BLUE, FT, FB)

    FS = 13
    lm, rm = L + CW / 2, R + CW / 2
    arrow(ax, L + CW, y1 + h1 / 2, R, y1 + h1 / 2, fs=FS)
    arrow(ax, rm, y1, rm, y2 + h2, "Q, I", lx=0.4, fs=FS)
    arrow(ax, lm - 0.9, y2, lm - 0.9, y3 + h3, "tool calls", lx=-0.75, fs=FS)
    arrow(ax, lm + 0.9, y3 + h3, lm + 0.9, y2, "observations", lx=0.95, fs=FS)
    arrow(ax, R, y3 + h3 - iot_h / 2, L + CW, y3 + h3 - iot_h / 2, "MQTT", color=SOIL, ly=0.22, fs=FS)
    arrow(ax, lm, y3, lm, y4 + h4, "clean data", lx=0.75, fs=FS)
    arrow(ax, L + CW - 0.3, y3, R + 0.5, y4 + h4, "query", color=SOIL, lx=0.35, ly=0.1, fs=FS)
    arrow(ax, R, y4 + h4 / 2, L + CW, y4 + h4 / 2, "priors", color=SOIL, ly=0.25, fs=FS)
    arrow(ax, lm, y4, lm, y5 + h5, "scores", lx=0.55, fs=FS)
    arrow(ax, R + 0.5, y4, L + CW - 0.3, y5 + h5, "citations", color=SOIL, lx=0.45, ly=-0.05, fs=FS)
    arrow(ax, L + CW, y5 + h5 / 2, R, y5 + h5 / 2, "R", ly=0.22, fs=FS)
    # ⑦ → ③ re-plan loop (left rail)
    path(ax, [L, 0.30, 0.30, L], [y5 + h5 / 2, y5 + h5 / 2, y2 + h2 / 2, y2 + h2 / 2], color=RED, ls="--")
    ax.text(0.30, (y4 + y3 + h3) / 2, "證據不足 → 重新規劃 / 追問 (Loop)", fontsize=FS, color=RED, rotation=90,
            ha="center", va="center", bbox=dict(fc=WHITE, ec="none", pad=2))
    # ⑧ → ① feedback loop (right rail + top)
    path(ax, [R + CW, 11.70, 11.70, lm, lm], [y5 + h5 / 2, y5 + h5 / 2, 16.2, 16.2, y1 + h1], color=BLUE, ls="--")
    ax.text(11.70, (y4 + y3 + h3) / 2, "回饋迴圈：報告・追問・推播回到使用者", fontsize=FS, color=BLUE, rotation=90,
            ha="center", va="center", bbox=dict(fc=WHITE, ec="none", pad=2))

    fig.savefig(OUT / "architecture_tall.png", facecolor=WHITE)
    plt.close(fig)


# ======================================================================= architecture
def architecture():
    W, H = 15.4, 7.7
    fig, ax = canvas(W, H)
    ax.text(W / 2, H - 0.25, "AI Plant Doctor — System Architecture", ha="center", va="center",
            fontsize=21, fontweight="bold", color=GREEN)

    c1, c2, c3, c4 = 0.25, 3.55, 7.75, 11.85          # column x
    w1, w2, w3, w4 = 2.55, 3.45, 3.35, 3.35           # column widths
    top_y, top_h = 3.95, 2.80                         # top row  (③ ⑤ ⑦)
    bot_y, bot_h = 0.45, 3.00                         # bottom row (④ ⑥ ⑧)

    module(ax, c1, 5.00, w1, 1.75, "① User / Scenario",
           ["家庭園藝・溫室番茄農", "LINE Bot・Web 儀表板", "拍照提問・接收預警"], SKY, BLUE, BLUE)
    module(ax, c1, 2.75, w1, 1.70, "② Query / Input",
           ["文字問題 Q・影像 I", "植物 ID・位置", "感測串流 S(t)"], SKY, BLUE, BLUE)
    module(ax, c1, 0.45, w1, 1.80, "IoT Sensor Node",
           ["ESP32 + SHT31 溫濕度", "土壤濕度・光照", "葉面濕潤感測器", "每 5 分鐘 → MQTT"], SOIL_BG, SOIL, SOIL,
           fs=12.5)

    module(ax, c2, top_y, w2, top_h, "③ Planner & Reasoning Agent",
           ["LLM：意圖分類・任務分解", "ReAct 工具呼叫", "鑑別假說 H = {h1..hk}", "證據不足 → 追問 (Loop)",
            "Guardrail：無引用不談用藥"], GREEN, GREEN, WHITE, lc=WHITE)
    module(ax, c2, bot_y, w2, bot_h, "④ Data Acquisition / Retrieval",
           ["感測窗 → InfluxDB", "氣象署 Open Data API", "影像・照護紀錄", "知識庫向量檢索",
            "前處理：補值・去離群", "影像品質檢查 → 重拍"], LIGHT, GREEN, GREEN)

    module(ax, c3, top_y, w3, top_h, "⑤ Analytics Engine",
           ["5a 影像模型 ViT / CNN", "     溫度校準 + OOD 偵測", "5b VPD・葉濕時數", "5c TOMCAST DSV",
            "     灰黴病風險指數"], LIGHT, GREEN, GREEN)
    module(ax, c3, bot_y, w3, bot_h, "⑥ Domain Knowledge",
           ["病害三角 寄主×病原×環境", "症狀→病因 鑑別知識圖譜", "生物性 vs 非生物性", "RAG：植保手冊・推廣文件",
            "IPM 分級防治規則"], SOIL_BG, SOIL, SOIL)

    module(ax, c4, top_y, w4, top_h, "⑦ Decision / Recommendation",
           ["證據融合 P(h | I, S, K)", "鑑別診斷排序 + 信心值", "信心 < τ → 追問 / 轉介", "IPM：栽培→物理→生物",
            "        →化學 (最後手段)"], AMBER, AMBER_EC, "#4A3000", fs_t=15)
    module(ax, c4, bot_y, w4, bot_h, "⑧ Output & Interaction",
           ["診斷報告 + 信心值", "證據卡：熱圖・趨勢", "引用來源", "照護排程・預警推播", "使用者回饋 → 寫回紀錄"],
           SKY, BLUE, BLUE)

    m1, m2, m3, m4 = c1 + w1 / 2, c2 + w2 / 2, c3 + w3 / 2, c4 + w4 / 2
    arrow(ax, m1, 5.00, m1, 4.45)
    arrow(ax, m1, 2.25, m1, 2.75, "sensor stream", color=SOIL, lx=0.62)
    arrow(ax, c1 + w1, 3.60, c2, 5.20, "Q, I", lx=-0.12, ly=0.12)
    arrow(ax, c1 + w1, 1.30, c2, 1.30, "MQTT", color=SOIL, ly=0.2)
    arrow(ax, m2, top_y, m2, bot_y + bot_h, "tool calls", lx=0.55)
    arrow(ax, c2 + w2, 2.70, c3, 4.55, "clean data", lx=0.05)
    arrow(ax, c3, 5.95, c2 + w2, 5.95, "回傳", ly=0.22)
    arrow(ax, c2 + w2, 1.20, c3, 1.20, "query", color=SOIL, ly=0.2)
    arrow(ax, m3, bot_y + bot_h, m3, top_y, "rules / priors", color=SOIL, lx=0.7)
    arrow(ax, c3 + w3, 5.35, c4, 5.35, "scores", ly=0.2)
    arrow(ax, c3 + w3, 2.40, c4, 4.40, "citations", color=SOIL, lx=0.02)
    arrow(ax, m4, top_y, m4, bot_y + bot_h, "R", lx=0.25)
    # ⑦ → ③ re-plan loop (top rail)
    path(ax, [m4, m4, m2, m2], [top_y + top_h, 7.05, 7.05, top_y + top_h], color=RED, ls="--",
         label="證據不足 → 重新規劃 / 追問 (Loop)", lpos=((m2 + m4) / 2, 7.05), fs=12)
    # ⑧ → ① feedback loop (bottom + left rail)
    path(ax, [m4, m4, 0.10, 0.10, c1], [bot_y, 0.18, 0.18, 5.85, 5.85], color=BLUE, ls="--",
         label="回饋迴圈：報告・追問・推播回到使用者，回饋寫回紀錄", lpos=(6.6, 0.18), fs=12)

    fig.savefig(OUT / "architecture.png", facecolor=WHITE)
    plt.close(fig)


# ================================================================ flowchart (portrait)
def flowchart():
    W, H = 12.0, 17.0
    fig, ax = canvas(W, H)
    ax.text(W / 2, H - 0.3, "AI Plant Doctor — Processing Flowchart", ha="center", va="center",
            fontsize=21, fontweight="bold", color=GREEN)
    X, MW, PH = 4.80, 5.3, 0.62          # main column centre / width / box height
    DW, DH = 3.9, 0.82                  # diamond
    RX, SW, SH = 9.25, 3.1, 0.80        # side column

    seq = [
        ("term", "START：收到使用者請求 / 定時觸發"),
        ("input", "Input：文字 Q、葉片影像 I、植物 ID、感測窗 S(t-72h..t)"),
        ("proc", "③ Planner：意圖分析 → 子任務分解 → 選擇工具"),
        ("dec", "有影像？"),
        ("dec", "影像品質 OK？"),
        ("proc", "④ 取得感測 + 氣象 API + 照護紀錄；前處理"),
        ("dec", "資料完整？"),
        ("ai", "⑤ 影像模型 → Top-k 病害機率 + OOD 分數"),
        ("ai", "⑤ 環境分析：VPD、葉濕時數、TOMCAST DSV"),
        ("ai", "⑥ RAG 檢索 + 鑑別知識圖譜 → 候選病因"),
        ("decision", "⑦ 證據融合 P(h | I, S, K) → 鑑別診斷排序"),
        ("dec", "信心 >= τ 且證據一致？"),
        ("decision", "⑦ 產生 IPM 分級建議 + 不確定性 + 引用"),
        ("output", "⑧ 輸出報告 / 推播；收集使用者回饋"),
        ("term", "END：寫回照護紀錄"),
    ]
    ys, y = [], H - 1.05
    for kind, text in seq:
        ys.append(y)
        if kind == "dec":
            diamond(ax, X, y, DW, DH, text, fs=14)
        elif kind == "term":
            rbox(ax, X, y, 4.4, PH, text, *STAGE["term"], fs=14, bold_first=False)
        else:
            rbox(ax, X, y, MW, PH, text, *STAGE[kind], fs=14, bold_first=False)
        y -= 1.06
    half = lambda k: DH / 2 if k == "dec" else PH / 2
    for i in range(len(seq) - 1):
        arrow(ax, X, ys[i] - half(seq[i][0]), X, ys[i + 1] + half(seq[i + 1][0]),
              "Yes" if seq[i][0] == "dec" else None, lx=0.35, fs=12)

    L, R = X - MW / 2, X + MW / 2
    # (a) no image → left rail → step ④
    path(ax, [X - DW / 2, 0.85, 0.85, L], [ys[3], ys[3], ys[5], ys[5]], color=BLUE)
    ax.text(1.02, (ys[3] + ys[5]) / 2, "No：\n無影像\n跳過影像\n分析", fontsize=12, color=BLUE, ha="left", va="center")
    # (b) poor photo → human retake → loop to Input
    rbox(ax, RX, ys[4], SW, SH, "Human：請使用者重拍\n(提示角度 / 光線 / 距離)", *STAGE["side"], fs=12.5)
    arrow(ax, X + DW / 2, ys[4], RX - SW / 2, ys[4], "No", color=RED, ly=0.2, fs=12)
    path(ax, [RX + SW / 2, 11.1, 11.1, R], [ys[4], ys[4], ys[1], ys[1]], color=RED, ls="--",
         label="Loop", lpos=(11.1, (ys[1] + ys[4]) / 2), fs=12)
    # (c) incomplete data → exception → continue
    rbox(ax, RX, ys[6], SW, SH, "Exception：缺值補值 / 標記\n降低環境證據權重", *STAGE["side"], fs=12.5)
    arrow(ax, X + DW / 2, ys[6], RX - SW / 2, ys[6], "No", color=RED, ly=0.2, fs=12)
    path(ax, [RX, RX, R], [ys[6] - SH / 2, ys[7], ys[7]], color=RED)
    # (d) low confidence → follow-up (loop to ③) or referral
    rbox(ax, RX, ys[11], SW, SH + 0.1, "追問：症狀位置、擴散速度、\n近期澆水 / 施肥（最多 2 輪）", *STAGE["side"], fs=12.5)
    arrow(ax, X + DW / 2, ys[11], RX - SW / 2, ys[11], "No", color=RED, ly=0.2, fs=12)
    path(ax, [RX + SW / 2, 11.5, 11.5, R], [ys[11], ys[11], ys[2], ys[2]], color=RED, ls="--")
    ax.text(11.5, (ys[7] + ys[9]) / 2, "Loop：追問後回到 ③", fontsize=12, color=RED, rotation=90,
            ha="center", va="center", bbox=dict(fc=WHITE, ec="none", pad=2))
    ref_y = (ys[12] + ys[13]) / 2
    rbox(ax, RX, ref_y, SW, SH + 0.1, "超過 2 輪仍不確定 →\n轉介植物醫師 (Human-in-the-loop)", *STAGE["side"], fs=12)
    arrow(ax, RX, ys[11] - (SH + 0.1) / 2, RX, ref_y + (SH + 0.1) / 2, None, color=RED)
    path(ax, [RX, RX, R], [ref_y - (SH + 0.1) / 2, ys[13], ys[13]], color=RED)

    for yy, s_ in [(ys[1], "INPUT"), (ys[5], "PROCESSING"), (ys[8], "AI / ANALYTICS"),
                   (ys[11], "DECISION"), (ys[13], "OUTPUT")]:
        ax.text(0.28, yy, s_, fontsize=13, fontweight="bold", color="#7FA650", rotation=90, va="center", ha="center")

    fig.savefig(OUT / "flowchart.png", facecolor=WHITE)
    plt.close(fig)


# ================================================================= flowchart (wide)
def flowchart_wide():
    W, H = 15.0, 7.7
    fig, ax = canvas(W, H)
    ax.text(W / 2, H - 0.25, "AI Plant Doctor — Processing Flowchart", ha="center", va="center",
            fontsize=21, fontweight="bold", color=GREEN)
    xs = [0.95 + i * 1.87 for i in range(8)]
    Y1, Y2 = 5.30, 2.35
    NW, NH, DW, DH = 1.60, 1.00, 1.66, 1.18
    FS = 14

    def node(kind, x, y, text):
        if kind == "dec":
            diamond(ax, x, y, DW, DH, text, fs=FS)
        else:
            rbox(ax, x, y, NW if kind != "term" else 1.42, NH, text, *STAGE[kind], fs=FS)

    row1 = [("term", "START\n使用者請求"), ("input", "Input\n文字・影像\n感測窗"), ("proc", "③ Planner\n意圖・分解"),
            ("dec", "有影像？"), ("dec", "影像品質\nOK？"), ("proc", "④ 取得資料\n感測・氣象\n前處理"),
            ("dec", "資料\n完整？"), ("ai", "⑤ 影像模型\n機率 + OOD")]
    row2 = [("ai", "⑤ 環境分析\nVPD・DSV"), ("ai", "⑥ 知識整合\nRAG + KG"), ("decision", "⑦ 證據融合\n鑑別排序"),
            ("dec", "信心 >= τ\n且一致？"), ("decision", "⑦ IPM 建議\n附引用"), ("output", "⑧ 輸出報告\n推播・回饋"),
            ("term", "END\n寫回紀錄")]
    for (k, t), x in zip(row1, xs):
        node(k, x, Y1, t)
    x2 = list(reversed(xs))[: len(row2)]           # row 2 runs right → left
    for (k, t), x in zip(row2, x2):
        node(k, x, Y2, t)

    hw = lambda k: (DW if k == "dec" else (1.42 if k == "term" else NW)) / 2
    for i in range(len(row1) - 1):
        arrow(ax, xs[i] + hw(row1[i][0]), Y1, xs[i + 1] - hw(row1[i + 1][0]), Y1,
              "Yes" if row1[i][0] == "dec" else None, lx=-0.2, ly=0.3, fs=12)
    arrow(ax, xs[7], Y1 - NH / 2, xs[7], Y2 + NH / 2)
    for i in range(len(row2) - 1):
        arrow(ax, x2[i] - hw(row2[i][0]), Y2, x2[i + 1] + hw(row2[i + 1][0]), Y2,
              "Yes" if row2[i][0] == "dec" else None, lx=0.2, ly=0.3, fs=12)

    # (a) no image → skip to ④ (above row 1)
    path(ax, [xs[3], xs[3], xs[5], xs[5]], [Y1 + DH / 2, 6.42, 6.42, Y1 + NH / 2], color=BLUE,
         label="No：無影像，跳過影像分析", lpos=((xs[3] + xs[5]) / 2, 6.42), fs=12)
    # (b) bad photo → human retake → loop to Input (middle band)
    rbox(ax, xs[4], 3.85, 2.3, 0.78, "Human：請使用者重拍\n(角度・光線・距離)", *STAGE["side"], fs=12.5)
    arrow(ax, xs[4], Y1 - DH / 2, xs[4], 3.85 + 0.39, "No", color=RED, lx=0.25, fs=12)
    path(ax, [xs[4] - 1.15, xs[1], xs[1]], [3.85, 3.85, Y1 - NH / 2], color=RED, ls="--",
         label="Loop", lpos=((xs[1] + xs[4]) / 2 - 0.4, 3.85), fs=12)
    # (c) incomplete data → exception → continue to ⑤
    rbox(ax, xs[6], 6.62, 2.3, 0.78, "Exception：缺值補值\n降低環境證據權重", *STAGE["side"], fs=12.5)
    arrow(ax, xs[6], Y1 + DH / 2, xs[6], 6.62 - 0.39, "No", color=RED, lx=0.25, fs=12)
    path(ax, [xs[6] + 1.15, xs[7], xs[7]], [6.62, 6.62, Y1 + NH / 2], color=RED)
    # (d) low confidence → follow-up (loop to ③) / referral
    qx, rx_ = xs[4], xs[2] + 0.75
    rbox(ax, qx, 0.95, 2.5, 0.80, "追問：症狀位置、擴散、\n近期澆水 / 施肥", *STAGE["side"], fs=12.5)
    arrow(ax, qx, Y2 - DH / 2, qx, 0.95 + 0.40, "No", color=RED, lx=0.25, fs=12)
    rbox(ax, rx_, 0.95, 2.3, 0.80, "轉介植物醫師\n(Human-in-the-loop)", *STAGE["side"], fs=12.5)
    arrow(ax, qx - 1.25, 0.95, rx_ + 1.15, 0.95, "> 2 輪", color=RED, ly=0.2, fs=11)
    arrow(ax, xs[2] + 0.2, 0.95 + 0.40, xs[2] + 0.2, Y2 - NH / 2, None, color=RED)
    path(ax, [qx, qx, 0.12, 0.12, xs[2], xs[2]], [0.55, 0.20, 0.20, 7.05, 7.05, Y1 + NH / 2], color=RED, ls="--",
         label="Loop：追問後回到 ③ 重新規劃", lpos=(3.9, 0.20), fs=12)

    # stage legend (two rows, bottom right)
    items = [("Input", "input"), ("Processing", "proc"), ("AI / Analytics", "ai"), ("Decision", "decision"), ("Output", "output")]
    for k, (name, key) in enumerate(items):
        fc, ec, _ = STAGE[key]
        lx, ly = 10.2 + (k % 3) * 1.6, 1.05 - (k // 3) * 0.42
        ax.add_patch(FancyBboxPatch((lx, ly - 0.13), 0.26, 0.26, boxstyle="round,pad=0,rounding_size=0.04",
                                    fc=AMBER if key == "decision" else fc, ec=ec, lw=1.5))
        ax.text(lx + 0.36, ly, name, fontsize=12, va="center", color=INK)

    fig.savefig(OUT / "flowchart_wide.png", facecolor=WHITE)
    plt.close(fig)


if __name__ == "__main__":
    architecture()
    architecture_tall()
    flowchart()
    flowchart_wide()
    print("figures written to", OUT)
