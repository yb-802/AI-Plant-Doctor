# AI Plant Doctor：整合 IoT 環境感測、影像診斷與植物病理知識的領域智慧代理人

AI Plant Doctor: A Domain AI Agent Integrating IoT Sensing, Image Diagnosis and Plant-Pathology Knowledge for Evidence-Based Crop Health Management

課程：AIoT 期末專題｜階段：Final Project Proposal｜組別：第 __ 組｜組員：________（學號）、________（學號）｜日期：2026-11-03

## 1. Abstract 摘要

**A. Attention Getter — Motivation.** 聯合國糧農組織（FAO）估計全球每年高達 40% 的作物產量因病蟲害而損失，植物病害每年造成全球經濟超過 2,200 億美元損失 [1]；Savary 等人彙整 67 國、219 位專家的調查，指出番茄所屬的主要糧食作物因病原與害蟲造成的產量損失介於 17%–30% [3]。氣候變遷正擴大病原分布，2025 年的研究預測至 2050 年番茄青枯病菌（*Ralstonia solanacearum*）的適生區將增加 65%–71% [4]。在台灣，農業經營管理者平均年齡已達 64.4 歲，以農牧業為主的工作者 54.0% 已滿 65 歲 [5]，而農業部正推動「AI 智農 2.0」[6]。病害需要專家及早診斷，但專家人力不足以覆蓋每一塊田。

**B. But — Challenge.** 現有的 AI 植物病害辨識在實驗室資料集（PlantVillage）上準確率可達 99%，移到田間影像時卻大幅下降：Mohanty 等人的模型從 99.35% 降到 31.4% [10]，EfficientNet-B2 從 99.61% 降到 66.80% [12]。通用的視覺語言模型（VLM）在 zero-shot 條件下最佳僅約 62% [15]。更根本的問題是，這些系統「只看照片」，違反植物病理學的病害三角原則（寄主 × 病原 × 環境）[20]。它們無法區分外觀相似的生物性與非生物性病因，也無法說明不確定性。另一方面，LLM 農業聊天機器人容易給出缺乏地區依據的「情境幻覺」建議 [17]。

**C. Cure — Proposed Solution.** 為解決上述問題，本專題提出 **AI Plant Doctor**，這是一個能「看、量、查、問、想」的植物健康領域智慧代理人（Domain AI Agent）。它模仿植物醫師的鑑別診斷流程，同時考慮影像、環境與栽培紀錄，提出有證據、有信心值，且符合整合性害物管理（IPM）的診斷與照護建議。

**D. Development — Method.** 系統以 LLM Planner 為核心，透過工具呼叫整合四類資源：(1) ESP32 IoT 節點收集的溫濕度、土壤濕度、光照與葉面濕潤資料，經 MQTT 寫入時序資料庫；(2) 以 PlantVillage + PlantDoc 微調的影像模型，加上溫度校準與分布外（OOD）偵測；(3) 病害風險模型，包括 VPD、葉濕時數與 TOMCAST 病害嚴重度值 [22][36]；(4) 以植物保護手冊與推廣文件建立的 RAG 知識庫及症狀–病因鑑別知識圖譜。三種證據以對數線性融合得到鑑別診斷排序。信心不足時，代理人會主動追問，必要時轉介真人植物醫師（human-in-the-loop）。

**E. Experiments — Evaluation.** 評估使用四組資料：PlantVillage 番茄子集（訓練）、PlantDoc 與 TOM2024 田間影像（跨域測試）[30][31]、自行收集的溫室葉片影像與同步感測紀錄，以及 4–6 週的實地個案研究。比較基準（baseline）有四個：純影像 CNN、zero-shot VLM、無工具的 LLM 聊天機器人、純規則的 TOMCAST 系統。評估指標涵蓋 Macro-F1、校準誤差（ECE）、選擇性預測的 coverage–risk、建議的引用支持率（反幻覺）、專家評分，以及使用者 SUS 量表。

**F. Findings — Expected Outcomes.** 本提案尚未進行實驗，以下皆為預期成果。我們預期：(1) 加入環境先驗與追問機制後，田間影像的 Macro-F1 高於純影像基準，且能正確「拒答」不確定案例；(2) 以 RAG 與引用約束降低無依據建議的比例；(3) 交付一套可重現的開源 AIoT 代理人系統，包括硬體、資料流程、程式碼與 DESIGN.md。

## 2. Introduction 緒論

### 2.1 A. Attention Getter

- **損失規模：** FAO 估計全球每年高達 40% 作物產量因病蟲害損失，植物病害每年使全球經濟損失逾 2,200 億美元 [1]。
- **氣候變遷加速：** IPPC 2021 年的科學評估指出，氣候變遷已擴大部分有害生物的寄主範圍與地理分布 [2]。2025 年的研究預測，至 2050 年番茄、馬鈴薯青枯病菌的適生區將增加 65.34%–71.32% [4]。
- **台灣農業人力：** 109 年農林漁牧業普查顯示，農業經營管理者平均 64.4 歲 [5]；智慧農業設備導入率僅由 2023 年的 22% 提升到 2025 年的 25%，農業部宣布 2027 年邁向「AI 智農 2.0」[6]。
- **AI 顧問已進入真實部署：** Digital Green 的 FarmerChat（LLM + RAG）在 2026 年突破 100 萬名印度農民使用者，每位農民的年度推廣成本由 3,300 盧比降到 33 盧比 [8]。市場研究估計，全球 AI 農業市場將由 2025 年的 28 億美元成長至 2030 年的 85 億美元（CAGR 25.1%）[7]。

### 2.2 B. Background

本專題的應用場景是台灣中部的小型番茄溫室與家庭園藝。使用者多半沒有植物病理背景：他們看到葉片出現斑點時，通常只能上網搜尋或詢問農藥行，常誤把缺水、肥傷等非生物性問題當成病害而用藥。技術背景方面，有三條路線已經成熟：(1) 深度學習影像分類（CNN、ViT）[10][11]；(2) 多模態 LLM 與農業 RAG [13][16]；(3) 低成本 IoT 感測（ESP32、MQTT）與病害預警模型 [21][22][25]。但這三條路線大多各自發展，很少整合在一起。

### 2.3 C. Problem

我們要解決的核心問題是：

> 如何讓非專家使用者在田間，以一張手機照片加上現場環境資料，得到**正確、可解釋、知道自己何時不確定**，且符合 IPM 原則的植物健康診斷與照護建議？

這個問題可拆成三個子問題：
1. **P1 跨域辨識：** 實驗室訓練的模型在田間影像上失準。
2. **P2 證據不足：** 只看症狀無法區分外觀相似的病因，例如早疫病與葉斑病、缺水與病害。
3. **P3 不可信建議：** LLM 會給出缺乏地區依據、甚至危險的用藥建議。

### 2.4 D. Existing Limitations

| 既有方法 | 代表研究 | 主要限制 |
|---|---|---|
| 實驗室影像 CNN/ViT | Mohanty 2016 [10]、Salman 2025 [11] | 跨域準確率僅 31%–68% [10][11][12]；只輸出單一類別，不會說「不確定」 |
| Zero-shot VLM | Ranario & Earles 2025 [15]、AgroBench [14] | 選擇題最佳約 62%，開放式作答低於 25% [15]；細粒度辨識弱 [14] |
| 農業 LLM / RAG 聊天機器人 | AgriGPT [16]、ShizishanGPT [19] | 多為純文字；不讀取現場感測資料；有情境幻覺 [17] |
| IoT + ML 病害風險 | Ramesh Babu 2024 [18] | 只用 5 天資料；不看影像、不提供建議 |
| 規則式預警（Hutton、TOMCAST、SAS） | [21][22][25] | 只能預警「風險」，無法確診；需在地校準 [24] |

### 2.5 E. Innovation

1. **病害三角驅動的多源證據融合：** 影像機率 × 環境先驗（感測 + 病害模型）× 知識先驗（RAG + 鑑別知識圖譜），以對數線性池化融合，讓每一種證據都能否決與其強烈矛盾的假說。
2. **會追問、會拒答的鑑別診斷代理人：** 信心不足或證據衝突時，代理人模仿植物醫師的問診流程主動追問；追問兩輪仍不確定，就轉介真人專家。
3. **先排除非生物性病因：** 依照推廣診斷實務 [28]，先檢查 VPD 與土壤水分等非生物因子，避免誤判後過度用藥。
4. **IPM 分級且有引用的建議：** 建議依照「栽培 → 物理 → 生物 → 化學」的順序提出 [27]，每項建議都必須引用知識庫來源。
5. **主動預警：** 依 TOMCAST 累積病害嚴重度值主動推播，從「事後診斷」延伸到「事前預防」。

### 2.6 F. Contributions

- **C1（系統）：** 一套開源的 AIoT Domain AI Agent，涵蓋感測節點、資料管線、影像模型、病害模型、RAG、Planner 與 LINE/Web 介面。
- **C2（方法）：** 一個病害三角證據融合與選擇性預測（selective prediction）框架，可量化「何時該追問、何時該拒答」。
- **C3（資料）：** 一組同步標註「葉片影像 + 感測時序 + 栽培紀錄」的小型田間資料集與收集協定。
- **C4（評估）：** 一套同時涵蓋跨域辨識、校準、反幻覺與專家評分的評估協定，並與四種基準方法比較。
- **C5（交付）：** 完整的 GitHub、README.md 與 DESIGN.md，讓下一位開發者能理解、執行並延續本專題。

## 3. Related Work 相關研究

### 3.1 AI Technology（AI 技術面）

**(1) 影像病害辨識與跨域問題。** Mohanty 等人 [10] 以 CNN 在 PlantVillage [29] 上達到 99.35%，但換成其他來源的影像只剩 31.4%，揭示了實驗室與田間的落差。PlantDoc [30] 提供 2,598 張田間影像，以它微調可提升最多 31%。Salman 等人 [11] 以 ViT + Mixture-of-Experts，把 PlantVillage → PlantDoc 的跨域準確率由 ViT-Base 的 0.48 提升到 0.68。Kajan 等人 [12] 在 2026 年重新驗證這個落差：EfficientNet-B2 由 99.61% 降到 66.80%。

**(2) 視覺語言模型（VLM）。** CDDM [13] 建立 13.7 萬張影像、超過 100 萬組問答，LoRA 微調使 Qwen-VL 的病害準確率由 5.0% 提升到 91.5%，但對資料集外的病害效果差。AgroBench [14] 由農藝專家標註 682 種病害類別，發現 VLM 細粒度辨識能力弱。Ranario 與 Earles [15] 在 27 個資料集、約 24.8 萬張影像上比較，發現 zero-shot VLM 最佳約 62%，遠低於監督式 YOLO11，因此認為 VLM「尚不適合作為獨立診斷工具」。

**(3) 農業 LLM、RAG 與 Agent。** AgriGPT [16] 以 Tri-RAG（稠密檢索 + BM25 + 知識圖譜）建立農業 LLM 生態系。ShizishanGPT [19] 整合 GPT-4、搜尋、知識圖譜、RAG 與呼叫專用模型的 agent。AgriRegion [17] 把檢索限制在在地推廣資料，使幻覺降低 10%–20%。部署面的證據是 FarmerChat [8]，它以 LLM + RAG + 農藝師審核服務超過 100 萬人。

**(4) IoT + ML 病害預測。** Ramesh Babu 等人 [18] 以 Arduino 感測土壤與溫濕度，搭配 KNN 預測番茄病害風險，報告 95% 準確率，但只用了 5 天資料，且混淆矩陣與摘要數字不一致。這顯示 IoT 與 ML 的整合仍缺乏長期、嚴謹的驗證。

### 3.2 Domain Know-how（植物病理領域面）

**(1) 病害三角與鑑別診斷。** 病害發生需要感病寄主、具致病力的病原與有利環境同時存在，並隨時間發展 [20]。推廣診斷實務強調以下幾點 [28]：區分「病徵（symptom）」與「病兆（sign）」；先判斷生物性或非生物性病因（非生物性傷害通常均勻、邊界清楚、跨多種植物）；檢視整株植物、根部與栽培紀錄；最後才送樣化驗。

**(2) 天氣驅動的病害預警模型。** 英國以 Hutton Criteria 取代 1956 年的 Smith Period，條件為連續 2 天最低溫 ≥ 10°C，且每天 RH ≥ 90% 的時數 ≥ 6 小時 [21]。TOMCAST 由 FAST 模型 [36] 發展而來，以葉濕時數 × 溫度計算每日病害嚴重度值（DSV），累積達門檻時噴藥。Li 等人 [22] 驗證 TOMCAST-15 能減少用藥並維持防治效果。Son 等人 [23] 以積溫與葉濕時數預測溫室胡瓜白粉病的發病日，誤差在 5.5 天內。

**(3) 感測器實務與驗證。** Hu 等人 [25] 在 13 場試驗中驗證草莓預警系統（SAS），各年減少 55% / 18% / 31% 的用藥，產量與發病程度維持相近。Cosseboom 等人 [24] 發現，感測器放在冠層內與放在邊緣會得到不同的風險判斷，代表感測器的擺放位置本身就是領域知識。

**(4) 水分管理與 IPM。** Yang 等人 [26] 發現土壤含水量達田間容水量 95%–100% 時，根腐病指數為 19.51，65%–70% 時為 8.44，顯示過度灌溉本身就是誘發因子。FAO 定義 IPM 為整合所有可行防治技術，並把農藥使用控制在經濟上合理的水準 [27]。

### 3.3 Article Summary Table

| Ref. | Year | Problem | AI Method | Domain Knowledge | Dataset | Findings | Limitation |
|---|---|---|---|---|---|---|---|
| [10] | 2016 | 以影像辨識植物病害 | CNN（AlexNet、GoogLeNet） | 葉片病徵外觀 | PlantVillage 54,306 張 | 實驗室 99.35%，其他來源 31.4% | 實驗室背景，跨域失準 |
| [11] | 2025 | 田間影像辨識 | ViT + Mixture-of-Experts | 田間病徵變異 | PlantVillage → PlantDoc | 跨域 0.68，ViT-Base 0.48 | 單標籤、延遲較高 |
| [12] | 2026 | 量化實驗室與田間落差 | EfficientNet-B2 | 葡萄園病害 | PlantVillage vs 田間影像 | 99.61% 降至 66.80% | 未提出改善方法 |
| [13] | 2024 | 通用 VLM 不懂作物病害 | LoRA 微調 Qwen-VL / LLaVA | 病害與防治知識問答 | CDDM：13.7 萬張、100 萬+ QA | 準確率 5.0% → 91.5% | 對資料集外病害效果差 |
| [14] | 2025 | 缺乏專家級農業 VLM 評測 | VLM 基準測試 | 農藝專家標註 7 主題 | 682 種病害類別 | 細粒度辨識弱 | 僅評測，無解法 |
| [15] | 2025 | VLM 能否取代監督式模型 | Zero-shot VLM vs YOLO11 | 病害、蟲害、雜草 | 27 資料集約 24.8 萬張 | 選擇題最佳約 62%，開放式 < 25% | 預印本 |
| [16] | 2025 | 通用 LLM 缺農業知識 | 領域 LLM + Tri-RAG | 農業教科書與論文 | Agri-342K、AgriBench-13K | 優於通用 LLM | 純文字、預印本 |
| [17] | 2025 | LLM 情境幻覺 | 地區感知 RAG | 在地推廣資料 | 160 題基準 | 幻覺降低 10%–20% | 預印本、規模小 |
| [18] | 2024 | 以感測器早期預測番茄病害 | KNN + 貝氏最佳化 | 土壤與氣候風險閾值 | Arduino 感測 5 天 | 報告 95% | 資料極短、數據不一致 |
| [21] | 2017 | Smith Period 在乾燥條件漏報 | —（規則） | 溫度 × RH 時數 | 英國晚疫病通報紀錄 | Hutton：2 天 ≥ 10°C 且 ≥ 6 h RH ≥ 90% | 需在地重新校準 |
| [22] | 2023 | 依日曆噴藥浪費 | —（TOMCAST） | 葉濕時數 × 溫度 → DSV | 2020–2022 田間試驗 | TOMCAST-15 減藥且有效 | 馬鈴薯、單一地區 |
| [23] | 2025 | 溫室首次噴藥時機 | —（經驗模型） | 積溫 + 葉濕時數 | 溫室試驗 2022–2024 | 發病日誤差 ≤ 5.5 天 | 需更多試驗 |
| [24] | 2023 | 感測器位置影響風險判斷 | — | 葉濕、溫度驅動的病害模型 | 4 地點 6 場試驗 | 冠層感測器判斷的風險較高 | 僅草莓 |
| [25] | 2021 | 預警系統的實地效益 | — | 灰黴病、炭疽病感染模型 | 13 場試驗 | 減藥 18%–55%，產量相近 | 依賴可靠的葉濕資料 |
| [26] | 2023 | 過度灌溉與根腐 | — | 土壤含水量與根圈微生物 | 林下田間試驗 | 根腐指數 19.51 vs 8.44 | 單一作物 |

### 3.4 Existing Research → Limitations → Research Gap → Our Project

- **Existing Research：** 影像 AI 在實驗室資料集上準確率高；VLM 與農業 LLM 讓自然語言問答成為可能；規則式預警模型已證明能減少用藥。
- **Limitations：** 影像 AI 跨域失準且不會說「不確定」[10][12][15]；LLM 不讀現場資料，會產生情境幻覺 [17]；預警模型只給風險、不能確診 [21][22]；IoT + ML 研究缺乏長期驗證 [18]。
- **Research Gap：** 目前缺少一個能依病害三角**同時**整合影像、即時環境感測與植物病理知識，**會追問與拒答**、能給出**有引用的 IPM 建議**，並以跨域資料與專家評分**嚴謹驗證**的代理人系統。
- **Our Project：** AI Plant Doctor 以 LLM Planner 協調影像模型、IoT 感測、病害模型與 RAG 知識庫，透過證據融合與選擇性預測填補上述缺口。

## 4. Deep Research：三大核心問題

### 4.1 Q1. 五個核心思維模式（Five Core Mindsets）

| # | 思維模式 | 意義 | 證據 | 對系統設計的影響 |
|---|---|---|---|---|
| M1 | 病害三角（Disease Triangle） | 寄主、病原、環境三者缺一不可，且隨時間發展 | Francl [20]（APS） | 影像只是「病原」證據；必須同時讀取感測資料（環境）與植物品種、生育期（寄主）→ 模組 ④⑤ 的環境先驗 |
| M2 | 病徵 ≠ 病因：以排除法做鑑別診斷 | 不同病因可能有相似的病徵；病兆（如孢子、菌絲）比病徵更可靠 | Penn State 等推廣診斷實務 [28] | 代理人維護一組假說 H = {h1..hk} 並逐步排除，不直接輸出 Top-1 → 演算法 1 第 14–20 行 |
| M3 | 先區分生物性與非生物性 | 均勻分布、邊界清楚、跨植物出現的傷害多為非生物性 | [28]；過度灌溉會誘發根腐 [26] | 鑑別知識圖譜包含缺水、肥傷、日燒等非生物性病因，並以 VPD 與土壤水分驗證 |
| M4 | 預防重於治療（IPM） | 整合各種防治手段，農藥是最後手段 | FAO IPM [27]；預警系統可減藥 18%–55% [25] | 建議依「栽培 → 物理 → 生物 → 化學」排序；系統禁止在無引用的情況下推薦藥劑 |
| M5 | 流行病學：天氣 × 時間 | 感染取決於葉濕時數與溫度門檻，病害是一個累積過程 | Hutton [21]、TOMCAST [22][36]、Son [23] | 實作 DSV 累積與主動預警；感測頻率為每 5 分鐘一筆，資料窗口 24–72 小時 |

補充（M6）：**田間脈絡與取樣。** 專家會檢查整株植物與田間分布，連感測器的擺放位置都會影響判斷 [24]。因此系統要求使用者拍攝病斑的正、背面與整株照片，並記錄感測器擺放在冠層內或邊緣。

### 4.2 Q2. 三個最重要的專業爭論

**爭論 1：實驗室高準確率 ↔ 田間泛化能力**
- **觀點 A（AI 已可診斷）：** PlantVillage 上準確率 99.35% [10]；CDDM 微調後的 VLM 達 91.5% [13]。
- **觀點 B（田間不可靠）：** 換成其他來源影像降到 31.4% [10]，EfficientNet-B2 由 99.61% 降到 66.80% [12]；最佳跨域 ViT 只有 0.68 [11]；zero-shot VLM 最佳約 62% [15]。
- **共識：** 必須報告跨域或田間測試結果，並以田間資料（PlantDoc、TOM2024）訓練；影像輸出只應視為「一項證據」。
- **未解問題：** 多病害同時感染、早期無症狀感染、少見病害的長尾問題，以及模型更新後的再驗證。
- **本專題立場：** 以 PlantDoc 與自行收集的影像做跨域測試，並以 OOD 偵測、證據融合與拒答因應。

**爭論 2：LLM 顧問的可及性 ↔ 幻覺與安全**
- **觀點 A（可及性）：** FarmerChat 服務超過 100 萬人，成本降為 1%，約 60% 的使用者採取了建議 [8]。
- **觀點 B（可靠性）：** LLM 會給出在 A 地正確、在 B 地錯誤的情境幻覺 [17]；VLM 不適合作為獨立診斷工具 [15]。
- **共識：** 以在地、經審核的語料做 RAG，搭配專家審核迴圈、標準問答評測集，不確定的案例由人類介入 [35]。
- **未解問題：** 錯誤用藥建議的責任歸屬、地區語料不足，以及如何自動量化建議的安全性。
- **本專題立場：** 建議必須引用知識庫來源，並以「引用支持率」作為評估指標；信心低於門檻時轉介專家。

**爭論 3：感測模型驅動 ↔ 專家巡田（及化學防治 ↔ IPM）**
- **觀點 A（模型可取代日曆噴藥）：** SAS 減藥 18%–55% [25]；TOMCAST-15 減藥 [22]；法國 946 個農場的研究顯示，77% 的農場減少農藥不會損害產量或獲利 [33]。
- **觀點 B（模型不可靠、難推廣）：** Smith Period 在部分地區失效而被取代 [21]；結果會隨感測器擺放位置改變 [24]；決策支援工具的採用率偏低 [34]；部分作物的獲利仍仰賴農藥 [33]。
- **共識：** 模型應**輔助而非取代**巡田；必須在地驗證、感測器放在冠層內，並依 IPM 行動閾值決定是否用藥。
- **未解問題：** 台灣高溫多濕環境下的門檻校準、小農的感測器成本，以及使用者對建議的信任與實際採納。
- **本專題立場：** TOMCAST 門檻設為可調參數，並以個案研究的發病紀錄回推校準；系統要求使用者回報巡田觀察。

### 4.3 Q3. 十個深度理解問題

| # | 類型 | 問題 | 深度理解者會怎麼回答（評分重點） |
|---|---|---|---|
| 1 | Why | 為什麼一個在 PlantVillage 上 99% 準確的模型，到田間可能低於 50%？ | 背景單純、光線一致、單葉置中造成捷徑學習與分布偏移；會引用跨域數據 [10][12] |
| 2 | What-if | 如果影像模型判斷為晚疫病，但過去 72 小時的 RH 都低於 70%，應該怎麼辦？ | 依病害三角，環境不支持此假說；應降低其機率，改考慮非生物性傷害或其他病害，並追問或要求拍攝背面病兆 |
| 3 | Trade-off | 提高拒答門檻 τ 有什麼好處與代價？ | 誤診率下降，但覆蓋率下降、轉介成本上升；應以 coverage–risk 曲線選擇 τ，並考慮誤診的代價不對稱 |
| 4 | Failure Case | 葉緣均勻焦枯、整排植株同時出現，AI 卻判斷為細菌性病害，可能錯在哪裡？ | 均勻且同時出現是非生物性的特徵（缺水、肥傷、鹽害）；應檢查 VPD、土壤水分與施肥紀錄 |
| 5 | Evidence | 如何證明系統的 TOMCAST 預警在台灣有效？ | 比較預警日與實際發病日（precision/recall、提前天數），並與日曆噴藥比較用藥次數；需要多季、多地點資料 |
| 6 | Comparison | 葉濕感測器與「RH ≥ 90%」代理指標各有什麼優缺點？ | 感測器直接但需校準、易受擺放位置影響 [24]；RH 代理便宜但會高估或低估；應比較兩者的一致性 |
| 7 | Design Decision | 為什麼用對數線性融合，而不是讓 LLM 直接看全部資料後下判斷？ | 可解釋、可校準、可做消融實驗，且每個來源都能否決假說；LLM 直接判斷難以量化，且易幻覺 |
| 8 | Real-world | 使用者說「葉子黃了」，沒有照片，代理人應該如何處理？ | 黃化有缺氮、過濕根傷、病毒、自然老化等多種原因；應追問發生位置（老葉或新葉）、分布與澆水情況，並檢查土壤濕度 |
| 9 | Why / Domain | 為什麼過度澆水會使「病害」變多？ | 根部缺氧，水分有利卵菌（如腐霉、疫病菌），葉面濕潤時間也拉長；有研究證據 [26] |
| 10 | Trade-off / Ethics | 系統是否應該直接推薦農藥名稱與稀釋倍數？ | 涉及法規（登記用藥）、抗藥性與安全問題；應只引用官方植物保護資訊，並提示遵循標示與專家確認 |

## 5. Proposed Scheme / Proposed Design

### 5.1 System Architecture

![System Architecture](figures/architecture_tall.png)

*圖 1：AI Plant Doctor 系統架構（模組 ①–⑧）*

**① User / Application Scenario。** 目標使用者是家庭園藝者與小型溫室番茄農。互動介面為 LINE Bot（低使用門檻）與 Web 儀表板（看趨勢）。使用情境有四種：(a) 發現病斑時拍照詢問；(b) 詢問照護問題（澆水、施肥）；(c) 接收系統主動推播的病害風險預警；(d) 回報處置結果。

**② Query / Input。** 輸入包括：文字問題 Q、葉片影像 I（病斑正面、背面、整株）、植物 ID 與位置，以及感測串流 S(t)。IoT 節點採用 ESP32 + SHT31（溫濕度）、電容式土壤濕度計、BH1750（光照）與葉面濕潤感測器，每 5 分鐘透過 MQTT 上傳一筆資料。

**③ Planner & Reasoning Agent。** 以支援 function calling 的 LLM 為核心（雲端 LLM 或本地 Qwen 系列可替換），負責以下工作：
- 意圖分類：診斷、照護、預警或問答。
- 把問題分解成子任務，並以 ReAct 迴圈呼叫工具。
- 維護鑑別診斷假說集合 H。
- 證據不足時產生追問。
- 執行 Guardrail：禁止輸出沒有引用的用藥建議，禁止捏造數值。

**④ Data Acquisition / Retrieval。** 以工具介面（可封裝為 MCP server）提供以下資料：
- `get_sensor_window`：InfluxDB 時序資料。
- `get_weather`：中央氣象署開放資料 API。
- `get_image`、`get_history`：影像與照護紀錄。
- `search_kb`：向量檢索。

前處理包括缺值補值、離群值剔除、感測器漂移校正，以及影像品質檢查（模糊、過曝、非葉片時要求重拍）。

**⑤ Analytics Engine。**
- **5a 影像診斷：** EfficientNet-B3 / ViT-S 先以 PlantVillage 番茄 10 類預訓練，再以 PlantDoc 與自行收集的影像微調；以溫度校準（temperature scaling）輸出經校準的機率，並以能量分數（energy score）偵測分布外影像。
- **5b 環境分析：** 計算 VPD、葉濕時數與土壤水分趨勢，並做異常偵測。
- **5c 病害風險模型：** TOMCAST DSV 累積、灰黴病溫濕度風險指數，並輸出每種病害的環境先驗。

**⑥ Domain Knowledge Integration。**
- 病害三角規則。
- 症狀–病因鑑別知識圖譜，包含生物性與非生物性病因。
- RAG 向量庫（Chroma），收錄植物保護手冊、農業改良場推廣文件與本提案引用的論文。
- IPM 分級防治規則。
- 作物生理閾值表（如番茄適溫、VPD 範圍）。

**⑦ Decision / Recommendation。** 以對數線性池化融合三種證據：

score(h) ∝ P_img(h|I)^w1 · P_env(h|S)^w2 · P_kb(h|K)^w3

融合後得到鑑別診斷排序與信心值。若 Top-1 信心 < τ，或影像與環境證據衝突，就進入追問迴圈；追問超過 2 輪仍不確定，則轉介植物醫師。信心足夠時，產生 IPM 分級建議並附上引用。

**⑧ Output & Interaction。** 輸出內容包括：
- 診斷報告：病因排序與信心值。
- 證據卡：影像熱圖（Grad-CAM）、感測趨勢圖、引用來源。
- 照護排程與預警推播。

使用者回饋（有用或無用、實際處置結果）會寫回照護紀錄，供後續評估與持續改進。

**技術選型：** Python 3.12、FastAPI、paho-mqtt、InfluxDB、PyTorch / timm、Chroma + 多語嵌入模型、LINE Messaging API。硬體成本約 NT$1,500 / 節點（ESP32、SHT31、土壤濕度計、BH1750、葉濕感測器）。

### 5.2 Flowchart

![Flowchart](figures/flowchart.png)

*圖 2：處理流程（Input → Processing → AI/Analytics → Decision → Output），包含 Decision、Loop、Exception 與 Human Interaction 節點*

流程中的關鍵分支：
- **有無影像：** 沒有影像時直接進入感測分析。
- **影像品質：** 品質不合格時請使用者重拍（Human，Loop 回到 Input）。
- **資料完整性：** 資料不完整時補值，並降低環境證據的權重（Exception）。
- **信心門檻：** 低於門檻時追問，並回到 ③ 重新規劃（Loop）；超過 2 輪就轉介專家（Human-in-the-loop）。

### 5.3 Pseudocode

```
Algorithm 1: AI Plant Doctor Agent (Differential Diagnosis Loop)
Input : user query Q, optional leaf image I, plant id p, answers A (initially ∅)
Output: report R = (status, ranked diagnosis D, recommendations, evidence, citations)

01: intent ← LLM.classify_intent(Q)                  ▷ diagnose / care / alert / qa
02: tasks  ← LLM.decompose(Q, intent)                ▷ sub-task plan
03: if I ≠ ∅ then
04:     if not QualityCheck(I) then
05:         return R(status = RETAKE_PHOTO, guidance)  ▷ human interaction
06:     (P_img, ood) ← ImageModel.predict_calibrated(I)
07: else
08:     P_img ← ∅ ; ood ← 1
09: S ← get_sensor_window(p, 72h) ; W ← get_weather(p)
10: S ← Preprocess(S)                                ▷ impute, de-spike, drift-correct
11: if Missing(S) > 30% then mark w_env ← w_env / 2   ▷ exception handling
12: P_env ← EnvironmentalPrior(S, W)                 ▷ Algorithm 2
13: docs  ← search_kb(Q ⊕ A) ; P_kb ← KG.prior(symptoms(Q, A))
14: H ← Candidates(P_img ∪ P_env ∪ P_kb) ∪ AbioticCauses   ▷ include abiotic causes
15: D ← Fuse(P_img, P_env, P_kb, ood)                ▷ log-linear pooling, ranked
16: (h*, c) ← top(D)
17: conflict ← argmax(P_img) ≠ h*
18: if c < τ or conflict then
19:     if |A| ≥ 2 then return R(REFER_EXPERT, D, evidence)
20:     q ← LLM.follow_up_questions(H, D) ; return R(FOLLOW_UP, D, q)   ▷ loop to 01
21: rec ← LLM.generate(h*, docs, rule = "IPM tiers; cite every claim")
22: if not AllClaimsCited(rec, docs) then rec ← RemoveUncited(rec)
23: R ← (OK, D, rec, evidence = {P_img, P_env, Grad-CAM, trends}, citations = docs)
24: SaveHistory(p, R) ; return R
```

```
Algorithm 2: Environmental Prior from IoT Sensors (Disease Triangle)
Input : hourly series T[1..24], RH[1..24], optional wetness sensor LW[1..24]
Output: prior P_env(h) ∈ [0,1] for each hypothesis h

01: wet_h ← if LW given then Σ LW[i] else Σ [RH[i] ≥ 90%]      ▷ leaf-wetness duration
02: T_wet ← mean{ T[i] | hour i is wet }
03: DSV   ← TOMCAST_TABLE(wet_h, T_wet)                       ▷ 0..4
04: VPD   ← mean_i 0.6108·exp(17.27·T[i]/(T[i]+237.3))·(1 − RH[i]/100)
05: P_env(early_blight) ← DSV / 4 ; P_env(septoria) ← DSV / 4
06: P_env(gray_mold)    ← fraction of hours with 15 ≤ T ≤ 25 °C and RH ≥ 90%
07: P_env(powdery_mildew) ← 1.0 if wet_h < 4 and 0.4 ≤ VPD ≤ 1.2 else 0.3
08: P_env(abiotic_water_stress) ← clip((VPD − 1.5) / 1.5, 0, 1)
09: Acc ← Acc + DSV ; if Acc ≥ threshold (15) then push ALERT and reset Acc
10: return P_env
```

上述兩個演算法已在 Repository 中以 Python 原型實作（`src/plant_doctor/`），並通過 7 項單元測試，證明核心邏輯可行。

### 5.4 Experiments Plan 實驗設計

| 項目 | 設計 |
|---|---|
| 資料集 | PlantVillage 番茄 10 類（訓練）[29]；PlantDoc 番茄子集與 TOM2024 番茄子集（跨域測試）[30][31]；自行收集的溫室影像（目標 300 張）與同步感測資料；WUR Autonomous Greenhouse 公開資料（感測管線測試）[32] |
| 個案研究 | 在 1 處小型番茄溫室或陽台部署 1–2 個感測節點，運行 4–6 週，記錄巡田觀察與發病日 |
| 基準方法 | B1：純影像 EfficientNet；B2：zero-shot VLM；B3：無工具、無 RAG 的 LLM 聊天機器人；B4：純規則 TOMCAST（只預警） |
| 消融實驗 | 移除感測、移除 RAG、移除追問、移除非生物性病因 |
| 診斷指標 | Top-1 Accuracy、Macro-F1、ECE（校準誤差）、coverage–risk 曲線與 AURC |
| 建議品質 | 引用支持率（每項主張是否有來源）；專家依正確性、安全性、可行性評分（1–5 分，邀請具植物保護背景的專家，洽詢中） |
| 預警指標 | 預警 precision / recall、提前天數、與日曆噴藥相比的建議用藥次數 |
| 系統指標 | 回應延遲（目標 < 10 秒）、每次查詢成本、感測資料完整率 |
| 使用者測試 | 至少 10 位使用者，進行任務測試並填寫 SUS 量表 |

### 5.5 Technical Feasibility 與時程

- **可行性：** 硬體成本低、模組化；所需資料集皆公開；核心演算法已有可執行的原型與測試。
- **風險與對策：**
  - 田間樣本不足：結合 PlantDoc 與 TOM2024，並使用資料增強。
  - 感測器故障：設計 exception 流程，並在資料缺失時降低環境證據權重。
  - LLM 成本：改用本地模型，或快取常見問題。
  - 專家評分難以安排：備案是由兩位組員依推廣文件盲評，並計算評分一致性（Cohen's κ）。

| 週次 | 工作 |
|---|---|
| W1–W2 | Proposal、Repository、DESIGN.md；採購硬體 |
| W3–W4 | IoT 節點、MQTT、InfluxDB 管線；病害風險模型 |
| W5–W7 | 影像模型訓練與跨域評估；OOD 偵測與溫度校準 |
| W8–W9 | RAG 知識庫、鑑別知識圖譜、Planner 與工具串接 |
| W10–W11 | LINE / Web 介面；個案部署與資料收集 |
| W12–W13 | 實驗、消融、專家評分、使用者測試 |
| W14–W15 | Final PPT（> 20 頁）、影片（> 10 分鐘）、Final Handover |

## 6. References

[1] FAO, "Climate change fans spread of pests and threatens plants and crops, new FAO study," FAO Newsroom, 2 Jun. 2021. https://www.fao.org/newsroom/detail/Climate-change-fans-spread-of-pests-and-threatens-plants-and-crops-new-FAO-study/en

[2] IPPC Secretariat (M. L. Gullino et al.), *Scientific review of the impact of climate change on plant pests*. Rome: FAO, 2021. doi:10.4060/cb4769en

[3] S. Savary, L. Willocquet, S. J. Pethybridge, P. Esker, N. McRoberts, A. Nelson, "The global burden of pathogens and pests on major food crops," *Nature Ecology & Evolution*, 3, 430–439, 2019. doi:10.1038/s41559-018-0793-y

[4] M. Hubab, N. Lorestani, R. A. M. Al-Awabdeh, F. Shabani, "Climate change-driven shifts in the global distribution of tomato and potato crops and their associated bacterial pathogens," *Frontiers in Microbiology*, 16:1520104, 2025. doi:10.3389/fmicb.2025.1520104

[5] 行政院主計總處，〈109年農林漁牧業普查初步統計結果〉，2022-06-20；〈109年農林漁牧業普查總報告統計結果〉，2023-05-09。https://www.dgbas.gov.tw/News_Content.aspx?n=3602&s=226901

[6] 農業部，〈114年年報：推動智慧農業〉，2026-09-18。https://www.moa.gov.tw/ws.php?id=2517541 ；聯合新聞網，〈智慧農業成果發表 陳駿季：明年邁向AI智農2.0〉，2026-06-16。https://udn.com/news/story/7266/9570035

[7] BCC Research, "AI in Agriculture Market to Reach $8.5 Billion by 2030," press release, 20 Jan. 2026. https://www.bccresearch.com/pressroom/ait/ai-in-agriculture-market-to-reach-$85-billion-by-2030

[8] Rural Voice, "Digital Green's AI Farming Assistant Crosses 10 Lakh Users," 3 Aug. 2026. https://eng.ruralvoice.in/digital-green-ai-farming-assistant-crosses-10-lakh-users

[9] 國家災害防救科技中心、農業部動植物防疫檢疫署，「植物疫病蟲害長期觀測儀表板」，NCDR 2024 成果發表。https://www.ncdr.nat.gov.tw/

[10] S. P. Mohanty, D. P. Hughes, M. Salathé, "Using deep learning for image-based plant disease detection," *Frontiers in Plant Science*, 7:1419, 2016. doi:10.3389/fpls.2016.01419

[11] Z. Salman, A. Muhammad, D. Han, "Plant disease classification in the wild using vision transformers and mixture of experts," *Frontiers in Plant Science*, 16, 2025. doi:10.3389/fpls.2025.1522985

[12] S. Kajan et al., "Automatic vineyard health control: A review of existing systems and datasets for disease identification," *Journal of Electrical Engineering*, 77(4), 444–459, 2026. doi:10.2478/jee-2026-0043

[13] X. Liu, Z. Liu, H. Hu, Z. Chen, K. Wang, K. Wang, S. Lian, "A multimodal benchmark dataset and model for crop disease diagnosis," in *ECCV 2024*, LNCS. doi:10.1007/978-3-031-73016-0_10

[14] R. Shinoda, N. Inoue, H. Kataoka, M. Onishi, Y. Ushiku, "AgroBench: Vision-language model benchmark in agriculture," in *ICCV 2025*, pp. 7634–7644. arXiv:2507.20519

[15] E. Ranario, J. M. Earles, "Are vision-language models ready to zero-shot replace supervised classification models in agriculture?" arXiv:2512.15977 (preprint), 2025.

[16] B. Yang et al., "AgriGPT: A large language model ecosystem for agriculture," arXiv:2508.08632 (preprint), 2025.

[17] M. Fanuel et al., "AgriRegion: Region-aware retrieval for high-fidelity agricultural advice," arXiv:2512.10114 (preprint), 2025.

[18] G. Ramesh Babu, M. Gokuldhev, P. S. Brahmanandam, "Integrating IoT for soil monitoring and hybrid machine learning in predicting tomato crop disease in a typical South India station," *Sensors*, 24(19):6177, 2024. doi:10.3390/s24196177

[19] S. Yang, Z. Liu, W. Mayer, "ShizishanGPT: An agricultural large language model integrating tools and resources," in *WISE 2024*. arXiv:2409.13537

[20] L. J. Francl, "The disease triangle: A plant pathological paradigm revisited," *The Plant Health Instructor*, APS, 2001. doi:10.1094/PHI-T-2001-0517-01

[21] AHDB / James Hutton Institute, "Development and implementation of a new national warning system for potato late blight in Great Britain (Hutton Criteria)," Project 11120018, 2017.

[22] Q. Li, X. Zhang, X. Ma, H. Li, "Evaluating the applicability of the TOMCAST model for the control of potato early blight in China," *Plants*, 12(8):1634, 2023. doi:10.3390/plants12081634

[23] M. Son et al., "Predicting the onset date of cucumber powdery mildew based on growing degree days and leaf wetness duration in greenhouse environment," *Plant Pathology Journal*, 41(3), 419–424, 2025. doi:10.5423/PPJ.FT.01.2025.0010

[24] S. D. Cosseboom, A. Schoeneberg, J. D. Lea-Cox, J. Samtani, C. S. Johnson, M. Hu, "Impact of floating row cover and sensor placement on strawberry anthracnose and Botrytis fruit rot risk assessment," *Plant Pathology*, 72(4), 819–828, 2023. doi:10.1111/ppa.13695

[25] M. Hu, S. D. Cosseboom, A. Schoeneberg, C. S. Johnson, N. A. Peres, J. Lea-Cox, "Validation of the Strawberry Advisory System in the Mid-Atlantic region," *Plant Disease*, 105(9), 2670–2679, 2021. doi:10.1094/PDIS-10-20-2162-RE

[26] K. Yang et al., "Effects of different soil moisture on the growth, quality, and root rot disease of organic *Panax notoginseng* cultivated under pine forests," *Journal of Environmental Management*, 329:117069, 2023. doi:10.1016/j.jenvman.2022.117069

[27] FAO, "Integrated Pest Management." https://www.fao.org/agriculture/crops/core-themes/theme/pests/ipm

[28] Penn State Extension, "Overview of Plant Diagnostics," https://extension.psu.edu/overview-of-plant-diagnostics ; Colorado State University Extension, "Plant Diagnostic Process" (CMG handout), 2021.

[29] D. P. Hughes, M. Salathé, "An open access repository of images on plant health to enable the development of mobile disease diagnostics," arXiv:1511.08060, 2015.

[30] D. Singh, N. Jain, P. Jain, P. Kayal, S. Kumawat, N. Batra, "PlantDoc: A dataset for visual plant disease detection," in *CoDS-COMAD 2020*, pp. 249–253. doi:10.1145/3371158.3371196

[31] O. Appiah et al., "TOM2024: Datasets of tomato, onion, and maize images for developing pests and diseases AI-based classification models," *Data in Brief*, 59:111357, 2025. doi:10.1016/j.dib.2025.111357

[32] Wageningen University & Research, "4th Autonomous Greenhouse Challenge dataset," 4TU.ResearchData. doi:10.4121/fa102772-32db-4b30-bace-12f2016722ce.v1

[33] M. Lechenet, F. Dessaint, G. Py, D. Makowski, N. Munier-Jolain, "Reducing pesticide use while preserving crop productivity and profitability on arable farms," *Nature Plants*, 3, 17008, 2017. doi:10.1038/nplants.2017.8

[34] D. C. Rose et al., "Decision support tools for agriculture: Towards effective design and delivery," *Agricultural Systems*, 149, 165–174, 2016. doi:10.1016/j.agsy.2016.09.009

[35] N. Rai, D. Choi, N. S. Boyd, A. W. Schumann, "Advancing site-specific disease and pest management in precision agriculture: From reasoning-driven foundation models to adaptive, feedback-based learning," arXiv:2510.24650 (preprint), 2025.

[36] L. V. Madden, S. P. Pennypacker, A. A. MacNab, "FAST, a forecast system for *Alternaria solani* on tomato," *Phytopathology*, 68, 1354–1358, 1978.

[37] R. G. Allen, L. S. Pereira, D. Raes, M. Smith, *Crop Evapotranspiration — Guidelines for Computing Crop Water Requirements*, FAO Irrigation and Drainage Paper 56, Rome: FAO, 1998.

*AI 使用聲明：本提案使用 Claude 協助文獻搜尋、草稿撰寫、架構圖與原型程式碼。所有引用來源已由 AI 工具查證存在，組員仍需逐一閱讀原文並確認內容，並能說明每項設計決策。*
