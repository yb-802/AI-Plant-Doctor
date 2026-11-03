"""Generate the proposal figures (System Architecture + Flowchart).

Run:  python docs/figures/make_figures.py
Outputs: docs/figures/architecture.png, docs/figures/flowchart.png
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Polygon

plt.rcParams["font.sans-serif"] = ["Microsoft JhengHei", "Noto Sans CJK TC", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

OUT = Path(__file__).resolve().parent

GREEN = "#2C5F2D"
MOSS = "#97BC62"
LIGHT = "#EAF3E0"
SOIL = "#8B5E3C"
SKY = "#DCEBF5"
BLUE = "#1C6E8C"
AMBER = "#F2B134"
GREY = "#5A5A5A"
WHITE = "#FFFFFF"


def box(ax, x, y, w, h, title, lines=(), fc=LIGHT, ec=GREEN, tc=GREEN, fs=12, lfs=9.5, r=0.02):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={r}",
                                fc=fc, ec=ec, lw=1.6))
    ax.text(x + w / 2, y + h - 0.022, title, ha="center", va="top", fontsize=fs,
            fontweight="bold", color=tc)
    for i, ln in enumerate(lines):
        ax.text(x + 0.012, y + h - 0.062 - i * 0.032, ln, ha="left", va="top", fontsize=lfs, color="#222")


def arrow(ax, x1, y1, x2, y2, label=None, color=GREY, ls="-", lx=0, ly=0, fs=8.5):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=1.6, ls=ls, mutation_scale=14))
    if label:
        ax.text((x1 + x2) / 2 + lx, (y1 + y2) / 2 + ly, label, fontsize=fs, color=color,
                ha="center", va="center", bbox=dict(fc=WHITE, ec="none", pad=1))


# ---------------------------------------------------------------- architecture
def architecture():
    fig = plt.figure(figsize=(16, 10), dpi=150)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    ax.text(0.5, 0.995, "AI Plant Doctor — System Architecture", ha="center", va="top",
            fontsize=19, fontweight="bold", color=GREEN)
    ax.set_ylim(0, 1.0)

    # ① user
    box(ax, 0.02, 0.70, 0.17, 0.22, "① User / Scenario",
        ["家庭園藝者、溫室番茄農", "• LINE Bot / Web App", "• 拍葉片照片 + 提問", "• 接收警示與報告"],
        fc=SKY, ec=BLUE, tc=BLUE)
    # ② input
    box(ax, 0.02, 0.40, 0.17, 0.25, "② Query / Input",
        ["• 文字問題 Q", "• 葉片影像 I", "• 植物 ID / 位置", "• 感測串流 S(t)", "  (MQTT, 每 5 分鐘)"],
        fc=SKY, ec=BLUE, tc=BLUE)
    # IoT node
    box(ax, 0.02, 0.07, 0.17, 0.28, "IoT Sensor Node",
        ["ESP32 + SHT31 溫濕度", "電容式土壤濕度", "BH1750 光照", "葉面濕潤感測器", "→ MQTT Broker"],
        fc="#F3E9DF", ec=SOIL, tc=SOIL)

    # ③ planner
    box(ax, 0.24, 0.62, 0.30, 0.30, "③ Planner & Reasoning Agent (LLM)",
        ["• Intent 分類：診斷 / 照護 / 預警 / 問答", "• 任務分解 → 子任務 DAG",
         "• ReAct 工具呼叫 (function calling)", "• 鑑別診斷假說管理 H={h1..hk}",
         "• 證據不足 → 追問使用者 (Loop)", "• Guardrail：不得給出未經佐證的用藥"],
        fc=GREEN, ec=GREEN, tc=WHITE, lfs=9.5)
    for t in ax.texts[-6:]:
        t.set_color(WHITE)

    # ④ data acquisition
    box(ax, 0.24, 0.07, 0.30, 0.50, "④ Data Acquisition / Retrieval",
        ["Tools (MCP / function calling)：", "• get_sensor_window(plant, Δt)",
         "   InfluxDB 時序資料庫", "• get_weather(lat, lon)",
         "   中央氣象署 CWA Open Data API", "• get_image(plant_id)  物件儲存",
         "• get_history(plant_id)  照護紀錄", "• search_kb(query)  向量檢索",
         "", "前處理：缺值補值、離群值剔除、", "感測器漂移校正、影像品質檢查",
         "(模糊 / 過曝 / 非葉片 → 重拍)"])

    # ⑤ analytics
    box(ax, 0.58, 0.47, 0.20, 0.45, "⑤ Analytics Engine",
        ["5a 影像診斷模型", " EfficientNet-B3 / ViT", " PlantVillage+PlantDoc", " + 溫度校準 + OOD 偵測",
         "5b 環境分析", " VPD、葉濕時數 LWD", " 異常偵測、土壤水分趨勢",
         "5c 病害風險模型", " TOMCAST DSV、灰黴病", " 溫濕度風險指數"],
        lfs=9.2)
    # ⑥ domain knowledge
    box(ax, 0.58, 0.07, 0.20, 0.36, "⑥ Domain Knowledge",
        ["• 病害三角 (寄主×病原×環境)", "• 症狀→病因 鑑別知識圖譜",
         "  (生物性 vs 非生物性)", "• RAG 向量庫：植物保護手冊、",
         "  農改場/推廣文件、論文", "• IPM 分級防治規則",
         "• 作物生理閾值表"],
        fc="#F3E9DF", ec=SOIL, tc=SOIL, lfs=9.2)

    # ⑦ decision
    box(ax, 0.82, 0.47, 0.16, 0.45, "⑦ Decision / Rec.",
        ["• 證據融合", "  P(h|I,S,K)", "• 鑑別診斷排序", "• 不確定性評估",
         "• IPM 建議：", "  栽培→物理→生物", "  →化學 (最後)", "• 信心低 → 轉介", "  植物醫師"],
        fc=AMBER, ec="#B07A10", tc="#5B3D00", lfs=9.2)
    # ⑧ output
    box(ax, 0.82, 0.07, 0.16, 0.36, "⑧ Output & Interaction",
        ["• 診斷報告+信心值", "• 證據卡 (影像熱圖、", "  感測趨勢、引用來源)",
         "• 照護排程/警示推播", "• 使用者回饋 (有用/無用)", "  → 回寫紀錄"],
        fc=SKY, ec=BLUE, tc=BLUE, lfs=9.2)

    # arrows
    arrow(ax, 0.105, 0.70, 0.105, 0.65)
    arrow(ax, 0.105, 0.35, 0.105, 0.40, "sensor stream", color=SOIL, lx=0.045)
    arrow(ax, 0.19, 0.54, 0.24, 0.72, "Q, I")
    arrow(ax, 0.39, 0.62, 0.39, 0.57, "plan / tool calls", lx=0.07)
    arrow(ax, 0.19, 0.20, 0.24, 0.20, "MQTT", color=SOIL)
    arrow(ax, 0.54, 0.40, 0.58, 0.62, "clean data", ly=0.02)
    arrow(ax, 0.54, 0.22, 0.58, 0.22, "retrieved docs", color=SOIL, ly=0.02)
    arrow(ax, 0.68, 0.43, 0.68, 0.47, "rules / priors", color=SOIL, lx=0.05)
    arrow(ax, 0.78, 0.70, 0.82, 0.70, "scores")
    arrow(ax, 0.78, 0.25, 0.82, 0.55, "citations", color=SOIL)
    arrow(ax, 0.90, 0.47, 0.90, 0.43, "R")
    arrow(ax, 0.58, 0.85, 0.54, 0.85, "observations", ly=0.02)
    ax.plot([0.90, 0.90, 0.45], [0.92, 0.945, 0.945], color="#B03A2E", lw=1.6, ls="--")
    arrow(ax, 0.45, 0.945, 0.45, 0.92, None, color="#B03A2E", ls="--")
    ax.text(0.68, 0.945, "證據不足 → 重新規劃 / 追問 (Loop)", fontsize=9, color="#B03A2E",
            ha="center", va="center", bbox=dict(fc=WHITE, ec="none", pad=1))
    ax.text(0.50, 0.035, "⑧ → ① 回饋迴圈：報告、追問與推播回到使用者；使用者回饋寫回照護紀錄供持續改進",
            ha="center", fontsize=10, color=BLUE)

    fig.savefig(OUT / "architecture.png", bbox_inches="tight", facecolor=WHITE)
    plt.close(fig)


# ---------------------------------------------------------------- flowchart
def flowchart():
    fig = plt.figure(figsize=(12, 17), dpi=150)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.text(0.5, 0.988, "AI Plant Doctor — Processing Flowchart", ha="center", va="top",
            fontsize=18, fontweight="bold", color=GREEN)
    RED = "#B03A2E"
    X, MW = 0.40, 0.48          # main column centre / width
    RX, SW = 0.80, 0.26         # side column centre / width
    DW, DH = 0.28, 0.046        # diamond size
    PH = 0.036

    def proc(x, y, text, w=MW, h=PH, fc=LIGHT, ec=GREEN, tc="#111", fs=10.5):
        ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                    boxstyle="round,pad=0,rounding_size=0.008", fc=fc, ec=ec, lw=1.5))
        ax.text(x, y, text, ha="center", va="center", fontsize=fs, color=tc)

    def dec(x, y, text):
        ax.add_patch(Polygon([(x, y + DH / 2), (x + DW / 2, y), (x, y - DH / 2), (x - DW / 2, y)],
                             closed=True, fc=AMBER, ec="#B07A10", lw=1.5))
        ax.text(x, y, text, ha="center", va="center", fontsize=10, color="#3B2700")

    def poly(xs, ys_, color, ls="-"):
        ax.plot(xs[:-1], ys_[:-1], color=color, lw=1.5, ls=ls)
        arrow(ax, xs[-2], ys_[-2], xs[-1], ys_[-1], None, color=color, ls=ls)

    seq = [
        ("term", "START：收到使用者請求 / 定時觸發"),
        ("proc", "Input：文字 Q、葉片影像 I、植物 ID、感測窗 S(t-72h..t)"),
        ("proc", "③ Planner：意圖分析 → 子任務分解 → 選擇工具"),
        ("dec", "有影像？"),
        ("dec", "影像品質 OK？"),
        ("proc", "④ 取得感測資料 + 氣象 API + 照護紀錄；前處理"),
        ("dec", "資料完整？"),
        ("proc", "⑤ 影像模型 → Top-k 病害機率 + OOD 分數"),
        ("proc", "⑤ 環境分析：VPD、葉濕時數、TOMCAST DSV、異常"),
        ("proc", "⑥ RAG 檢索 + 鑑別知識圖譜 → 候選病因 (含非生物性)"),
        ("proc", "⑦ 證據融合 P(h | I, S, K) → 鑑別診斷排序"),
        ("dec", "信心 >= τ 且證據一致？"),
        ("proc", "⑦ 產生 IPM 分級建議 + 不確定性說明 + 引用"),
        ("proc", "⑧ 輸出報告 / 推播；收集使用者回饋"),
        ("term", "END：寫回照護紀錄"),
    ]
    ys = []
    y = 0.945
    for kind, text in seq:
        ys.append(y)
        if kind == "term":
            proc(X, y, text, w=0.30, fc=GREEN, ec=GREEN, tc=WHITE)
        elif kind == "dec":
            dec(X, y, text)
        else:
            proc(X, y, text)
        y -= 0.062
    half = lambda k: DH / 2 if k == "dec" else PH / 2
    for i in range(len(seq) - 1):
        arrow(ax, X, ys[i] - half(seq[i][0]), X, ys[i + 1] + half(seq[i + 1][0]),
              "Yes" if seq[i][0] == "dec" else None, lx=0.03)

    L, R = X - MW / 2, X + MW / 2
    # (a) no image -> left rail straight to step 4
    poly([X - DW / 2, 0.09, 0.09, L], [ys[3], ys[3], ys[5], ys[5]], BLUE)
    ax.text(0.10, (ys[3] + ys[5]) / 2, "No：僅文字/感測\n跳過影像分析", fontsize=9, color=BLUE,
            ha="left", va="center")
    # (b) poor image -> human retake -> loop to Input
    proc(RX, ys[4], "Human：請使用者重拍\n(提示角度 / 光線 / 距離)", w=SW, h=0.042, fc="#FBE3E0", ec=RED, fs=9.5)
    arrow(ax, X + DW / 2, ys[4], RX - SW / 2, ys[4], "No", color=RED, ly=0.01)
    poly([RX + SW / 2, 0.955, 0.955, R], [ys[4], ys[4], ys[1], ys[1]], RED, ls="--")
    ax.text(0.962, (ys[1] + ys[4]) / 2, "Loop", fontsize=9, color=RED, rotation=90, va="center")
    # (c) incomplete data -> exception -> continue
    proc(RX, ys[6], "Exception：缺值補值 / 標記\n降低環境證據權重", w=SW, h=0.042, fc="#FBE3E0", ec=RED, fs=9.5)
    arrow(ax, X + DW / 2, ys[6], RX - SW / 2, ys[6], "No", color=RED, ly=0.01)
    poly([RX, RX, R], [ys[6] - 0.021, ys[7], ys[7]], RED)
    # (d) low confidence -> ask follow-up (loop to planner) or escalate
    proc(RX, ys[11], "追問 (症狀位置、擴散速度、\n近期施肥/澆水)，最多 2 輪", w=SW, h=0.046, fc="#FBE3E0", ec=RED, fs=9.5)
    arrow(ax, X + DW / 2, ys[11], RX - SW / 2, ys[11], "No", color=RED, ly=0.01)
    poly([RX + SW / 2, 0.98, 0.98, R], [ys[11], ys[11], ys[2], ys[2]], RED, ls="--")
    ax.text(0.987, (ys[2] + ys[11]) / 2, "Loop：回到 ③ 重新規劃", fontsize=9, color=RED, rotation=90, va="center")
    proc(RX, ys[12] - 0.031, "超過 2 輪仍不確定 →\n轉介植物醫師 (Human-in-the-loop)", w=SW, h=0.046,
         fc="#FBE3E0", ec=RED, fs=9.5)
    arrow(ax, RX, ys[11] - 0.023, RX, ys[12] - 0.008, None, color=RED)
    poly([RX - SW / 2, R + 0.03, R + 0.03, R], [ys[12] - 0.031, ys[12] - 0.031, ys[13], ys[13]], RED)

    for yy, s_ in [(ys[1], "INPUT"), (ys[5], "PROCESSING"), (ys[8], "AI / ANALYTICS"),
                   (ys[11], "DECISION"), (ys[13], "OUTPUT")]:
        ax.text(0.015, yy, s_, fontsize=10, fontweight="bold", color=MOSS, rotation=90, va="center")

    fig.savefig(OUT / "flowchart.png", bbox_inches="tight", facecolor=WHITE)
    plt.close(fig)


if __name__ == "__main__":
    architecture()
    flowchart()
    print("figures written to", OUT)
