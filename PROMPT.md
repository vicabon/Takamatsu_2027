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

<!-- 後續若有新 Prompt，請依序新增 Prompt #3 ... -->
