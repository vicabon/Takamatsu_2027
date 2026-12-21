# PROMPT.md — 2027 東四國高松旅行規劃指令紀錄

> 嚴格遵循 `GEMINI.md` 規則 A：「將所有的 prompts 從頭到尾以及未來出現過的都記錄在 PROMPT.md 裡」。  
> 本檔案採時間序追加記錄（Append-only Log），完整保存使用者原始指令與系統解析摘要。

---

## Prompt #1
- **時間（Local Time）**：`2026-12-21 15:36:57 +08:00`
- **來源**：User Initial Request
- **原始 Prompt 原文**：
```text
詳細嚴格遵循GEMINI.md和TAKAMATSU.md 安排2027年2/27-3/7間去日本東四國旅行
旅遊天數不限定 要包含分數高的景點地區
住宿盡量不要換飯店
行程以chill悠閒愜意為主
機票以華航直飛但最便宜的日期為主
```
- **關聯規範檔案**：
  - [GEMINI.md](file:///home/hp/workspace/agy/Takamatsu_2027/GEMINI.md)（規則 A–E：PROMPT.md 紀錄、AI 六層驗證框架、Android/iPhone 手機友善設計、HTML+MD 雙格式產出、暫不 git add/commit/push）
  - [TAKAMATSU.md](file:///home/hp/workspace/agy/Takamatsu_2027/TAKAMATSU.md)（提問四象限、2027 高通特殊假日 3/5、7 天內避開台日國定假日、避開惡劣氣候、華航直飛與 09:00 後起飛規則、全組合機票與飯店房價表、多平台社群評價交叉比對、大眾運輸單程 ≤2h / 當日長途 ≤4h、Uber/GO 計程車、世界遺產檢核、景點評分排名、米其林與 Tabelog 百名店與社群美食檢核、避開休館與非營業時間、HTML/CSS/JS/Python 響應式產出）
- **核心解析條件**：
  1. 旅遊期間區間：`2027/02/27 (六) – 2027/03/07 (日)`
  2. 區域：日本東四國（香川縣高松／琴平／小豆島／屋島／丸龜＋德島縣鳴門）
  3. 天數彈性：依「華航直飛最便宜日期 × 避開 228 連假 (2/27–3/1) × 善用 3/5 高通特殊假日 × 避開週六飯店暴漲與週五 CI278 07:00 早班機 × Chill 步調」計算最佳組合，並列出全日期組合票價與房價矩陣
  4. 住宿：單一飯店連住不換宿（高松站／中央公園周邊 3 星以上、交通據點 1km 內）
  5. 風格：Chill、悠閒、愜意、高評分景點與美食、避開長期維護休館（地中美術館 2027/1/12–3/19、MIMOCA 2026/6/29–2027/3/31）與各店公休日
- **對應產出檔案**：
  - `data/takamatsu_2027_data.json`（單一真實資料來源）
  - `build_itinerary.py`（HTML / CSS / JS / MD 生成器）
  - `verify_plan.py`（AI 六層驗證框架自動化驗證引擎）
  - `verification_report.json`（六層驗證實測數據）
  - `takamatsu_2027_itinerary.md`（完整 Markdown 版行程與研究報告）
  - `takamatsu_2027_itinerary.html`（手機 Android / iPhone 與電腦雙棲互動式 HTML 行程App）

---

## Prompt #2
- **時間（Local Time）**：`2026-12-21 16:12:31 +08:00`
- **來源**：User Follow-up Request
- **原始 Prompt 原文**：
```text
將必要檔案 git add/commit/push 到 https://github.com/vicabon/Takamatsu_2027.git 並設定成電腦和手機能瀏覽
```
- **執行動作與產出**：
  1. 依 `GEMINI.md` 規則 A 與 D 追加本 Prompt 紀錄，並同步更新 HTML（含入口 `index.html`）與 Markdown 檔案納入線上瀏覽網址與部署資訊。
  2. 新增 `.nojekyll`、`.gitignore`、`README.md` 與 `index.html`（與 `takamatsu_2027_itinerary.html` 同步生成，支援 Android / iPhone 瀏覽器與「加入主畫面」全螢幕閱讀）。
  3. 重新執行 `build_itinerary.py` 與 `verify_plan.py` 確認 AI 六層驗證 6/6 全數通過。
  4. 初始化 Git 儲存庫，設定遠端 `https://github.com/vicabon/Takamatsu_2027.git`（透過已授權 SSH 推送），將必要檔案 `git add` / `git commit` / `git push` 至 `main` 與 `gh-pages` 分支，啟用 GitHub Pages（`https://vicabon.github.io/Takamatsu_2027/`）供電腦與手機直接瀏覽。

---

## Prompt #3
- **時間（Local Time）**：`2026-12-21 18:23:37 +08:00`
- **來源**：User Follow-up Request
- **原始 Prompt 原文**：
```text
六日遊: 2/28-3/5, 3/1-3/6, 3/2-3/7
```

---

## Prompt #4
- **時間（Local Time）**：`2026-12-21 18:25:37 +08:00`
- **來源**：User Follow-up Request
- **原始 Prompt 原文**：
```text
六日遊: 2/28-3/5, 3/1-3/6, 3/2-3/7
七日遊: 2/28-3/6, 3/1-3/7
八日遊: 2/28-3/7
根據上面的不同日遊排列組合 再配合機票票價, 飯店房價, 景點開放時段與美食營業時間綜合考量比較
```
- **執行動作與產出**：
  1. 補齊 `2/28–3/5`（CI178 14:30 去 / CI279 11:20 午回）於全組合機票與房價矩陣中，涵蓋全部 6 組指定方案。
  2. 新增 `six_seven_eight_day_comparison` 結構化評分與比較資料集（含機票 25 分、飯店性價比 20 分、景點開放與潮汐/夜景 25 分、美食營業覆蓋與避休 15 分、假期合規與 Chill 節奏 15 分，共 100 分綜合排名）。
  3. 建立 `2027/2/28 (日) ～ 3/7 (日)` 逐日景點與美食營業／公休熱力對照表（特別標示 3/7 為 3 月第 1 個週日「寄鳥味鳥」等 5 家公休雷區，以及 3/5 週五 CI279 11:20 午回損失整整 1 天行程之影響）。
  4. 為 6 組方案各自產出 0 公休衝突的專屬逐日路線配置，同步寫入 [takamatsu_2027_itinerary.md](file:///home/hp/workspace/agy/Takamatsu_2027/takamatsu_2027_itinerary.md)、[takamatsu_2027_itinerary.html](file:///home/hp/workspace/agy/Takamatsu_2027/takamatsu_2027_itinerary.html) 與 [index.html](file:///home/hp/workspace/agy/Takamatsu_2027/index.html)，並重跑 AI 六層驗證（依 `GEMINI.md` 規則 E 暫不執行 `git add/commit/push`）。

---

## Prompt #5
- **時間（Local Time）**：`2026-12-21 18:55:08 +08:00`
- **來源**：User Follow-up Request
- **原始 Prompt 原文**：
```text
六日遊: 3/2-3/7
七日遊: 2/28-3/6
根據上面的不同日遊排列組合 再配合機票票價, 飯店房價, 景點開放時段與美食營業時間綜合考量比較
```

---

## Prompt #6
- **時間（Local Time）**：`2026-12-21 19:03:59 +08:00`
- **來源**：User Follow-up Request
- **原始 Prompt 原文**：
```text
好 請推送到github上
```
- **執行動作與產出**：
  1. 依 `GEMINI.md` 規則 A 記錄 Prompt #5 與 Prompt #6。
  2. 新增 `final_two_showdown` 終極二選一決選模組（六日遊 `3/2–3/7` vs 七日遊 `2/28–3/6`），完整對決機票價差（NT$4,550/人）、飯店奇蹟打平（多住 1 晚僅多 NT$104/人因避開週六 1.8x 暴漲）、有效遊玩天數（5.0 vs 6.0 天）、3/7 第 1 週日 5 家美食公休、國定假日合規與週日 3/7 收心體力，並附上即時搶票翻轉門檻（若 2/28 與 3/2 機票價差 ≤ NT$2,500 則 `2/28–3/6` 成為神單）。
  3. 同步更新 [takamatsu_2027_itinerary.md](file:///home/hp/workspace/agy/Takamatsu_2027/takamatsu_2027_itinerary.md)、[takamatsu_2027_itinerary.html](file:///home/hp/workspace/agy/Takamatsu_2027/takamatsu_2027_itinerary.html)、[index.html](file:///home/hp/workspace/agy/Takamatsu_2027/index.html) 並通過 AI 六層驗證（6/6 PASS）。
  4. 依使用者指令執行 `git add`、`git commit` 與 `git push` 至 `https://github.com/vicabon/Takamatsu_2027.git`（同步推送 `main` 與 `gh-pages` 更新 GitHub Pages 線上網頁）。

---

## Prompt #7
- **時間（Local Time）**：`2026-12-21 19:21:16 +08:00`
- **來源**：User Follow-up Request（提供 Skyscanner 即時實查浮動票價）
- **原始 Prompt 原文**：
```text
六日遊: 2/28-3/5 = ~19629, 3/1-3/6 = ~15090, 3/2-3/7 = ~12453
七日遊: 2/28-3/6 = ~14637, 3/1-3/7 = ~12955
八日遊: 2/28-3/7 = ~12503
機票票價為浮動價格 上面票價為剛剛skyscanner搜尋到的 加入評比考量
```
- **執行動作與產出**：
  1. 依 `GEMINI.md` 規則 A 記錄 Prompt #7，並將 6 組 Skyscanner 即時實查票價（2026/12/21 19:21，註明浮動價格）寫入 `data/takamatsu_2027_data.json` 與全組合機酒矩陣。
  2. 以即時票價重算 4 大飯店雙人房均攤總價與「每日有效遊玩成本（NT$/有效天）」，並重排 6 組 100 分綜合評比（黑馬翻盤：八日遊 `2/28–3/7` 因機票僅 NT$12,503 衝上 #1 95 分、六日遊 `3/2–3/7` NT$12,453 居 #2 94 分、七日遊 `2/28–3/6` NT$14,637 觸發神單門檻衝上 #3 91 分、`2/28–3/5` 因高達 NT$19,629 墊底 58 分）。
  3. 同步更新 [takamatsu_2027_itinerary.md](file:///home/hp/workspace/agy/Takamatsu_2027/takamatsu_2027_itinerary.md)、[takamatsu_2027_itinerary.html](file:///home/hp/workspace/agy/Takamatsu_2027/takamatsu_2027_itinerary.html)、[index.html](file:///home/hp/workspace/agy/Takamatsu_2027/index.html) 與 [README.md](file:///home/hp/workspace/agy/Takamatsu_2027/README.md)，並執行 AI 六層驗證（依 `GEMINI.md` 規則 E 暫不 `git add/commit/push`，等候使用者指令）。

---

## Prompt #8
- **時間（Local Time）**：`2026-12-21 19:28:18 +08:00`
- **來源**：User Follow-up Request
- **原始 Prompt 原文**：
```text
好 請推送到github上
```
- **執行動作與產出**：
  1. 依 `GEMINI.md` 規則 A 記錄 Prompt #8，並重跑 `build_itinerary.py` 與 `verify_plan.py` 確認 AI 六層驗證 6/6 PASS。
  2. 將納入 Skyscanner 即時實查票價（`2/28–3/7` NT$12,503 逆襲奪冠等 6 組實價大洗牌評比）之全部更新檔 `git add` / `git commit` / `git push` 至 `https://github.com/vicabon/Takamatsu_2027.git`（同步更新 `main` 與 `gh-pages` 分支），並實測驗證 GitHub Pages（`https://vicabon.github.io/Takamatsu_2027/`）生效。

---

## Prompt #9
- **時間（Local Time）**：`2026-12-21 19:51:17 +08:00`
- **來源**：User Follow-up Request
- **原始 Prompt 原文**：
```text
"主推黃金方案"請變更成最優三組行程 "每日行程"也可分成最優三組行程
```
- **執行動作與產出**：
  1. 依 `GEMINI.md` 規則 A 記錄 Prompt #9。
  2. 將總覽首頁「主推黃金方案」全面升級為 **「最優三組黃金方案」**：
     - 👑 **方案一（95 分・CP 值全制霸王）**：八日遊 `2027/2/28 (日) ～ 3/7 (日)`（8 天 7 夜・Skyscanner ~NT$12,503）
     - 🥈 **方案二（94 分・總價最省＆唯一避 228）**：六日遊 `2027/3/2 (二) ～ 3/7 (日)`（6 天 5 夜・Skyscanner ~NT$12,453）
     - 🥉 **方案三（91 分・週日收心養生神單）**：七日遊 `2027/2/28 (日) ～ 3/6 (六)`（7 天 6 夜・Skyscanner ~NT$14,637・0 週六貴房）
  3. 建置 **最優三組完整逐日行程（共 21 天：8 天＋6 天＋7 天）**，每站皆經營業時間／公休日／休館日／交通時長（≤2h / ≤4h）與雨備實查，並於 HTML「每日行程」分頁與預算試算器提供一鍵切換三組方案（Android / iPhone 單手好點），同步完整寫入 [takamatsu_2027_itinerary.md](file:///home/hp/workspace/agy/Takamatsu_2027/takamatsu_2027_itinerary.md)、[takamatsu_2027_itinerary.html](file:///home/hp/workspace/agy/Takamatsu_2027/takamatsu_2027_itinerary.html) 與 [index.html](file:///home/hp/workspace/agy/Takamatsu_2027/index.html)。
  4. 擴充 `verify_plan.py` 自動化稽核全部 3 組行程（共 21 天）零休館／零公休／零交通超時衝突，依 `GEMINI.md` 規則 E 暫不 `git add/commit/push`。

---

## Prompt #10
- **時間（Local Time）**：`2026-12-21 19:56:14 +08:00`
- **來源**：User Follow-up Request
- **原始 Prompt 原文**：
```text
同步 git add/commit/push 到 GitHub
```
- **執行動作與產出**：
  1. 依 `GEMINI.md` 規則 A 記錄 Prompt #10，重跑 `build_itinerary.py` 與 `verify_plan.py` 確認 AI 六層驗證 6/6 PASS（含最優三組 21 天零衝突自動化稽核）。
  2. 執行 `git add` / `git commit` / `git push` 至 `https://github.com/vicabon/Takamatsu_2027.git`（同步更新 `main` 與 `gh-pages`），並實測驗證 GitHub Pages（`https://vicabon.github.io/Takamatsu_2027/`）最新版上線。

---

<!-- 後續若有新 Prompt，請依序新增 Prompt #11 ... -->
