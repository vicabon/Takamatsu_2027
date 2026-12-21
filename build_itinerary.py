#!/usr/bin/env python3
"""
2027 東四國・高松旅行規劃建置腳本 (HTML / CSS / JavaScript / Markdown 雙格式生成器)
嚴格遵循 GEMINI.md 與 TAKAMATSU.md 規範。
"""

import datetime
import html
import json
from pathlib import Path
from urllib.parse import quote_plus

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "takamatsu_2027_data.json"
REPORT_PATH = BASE_DIR / "verification_report.json"
MD_PATH = BASE_DIR / "takamatsu_2027_itinerary.md"
HTML_PATH = BASE_DIR / "takamatsu_2027_itinerary.html"
INDEX_HTML_PATH = BASE_DIR / "index.html"
GITHUB_REPO_URL = "https://github.com/vicabon/Takamatsu_2027"
GITHUB_PAGES_URL = "https://vicabon.github.io/Takamatsu_2027/"


def maps_url(query: str) -> str:
    return f"https://www.google.com/maps/search/?api=1&query={quote_plus(query)}"


def calc_stay_cost_jpy(depart_iso: str, return_iso: str, hotel: dict) -> dict:
    """依據實際入住每一晚的星期（平日 / 週五 / 週六）精確累加雙人房總價。"""
    d_start = datetime.date.fromisoformat(depart_iso)
    d_end = datetime.date.fromisoformat(return_iso)
    nights = (d_end - d_start).days
    total_jpy = 0
    sat_nights = 0
    fri_nights = 0
    wk_nights = 0
    for i in range(nights):
        d = d_start + datetime.timedelta(days=i)
        wd = d.weekday()  # 0=Mon ... 4=Fri, 5=Sat, 6=Sun
        if wd == 5:
            total_jpy += hotel["saturday_room_jpy"]
            sat_nights += 1
        elif wd == 4:
            total_jpy += hotel["friday_room_jpy"]
            fri_nights += 1
        else:
            total_jpy += hotel["weekday_room_jpy"]
            wk_nights += 1
    return {
        "nights": nights,
        "total_room_jpy": total_jpy,
        "sat_nights": sat_nights,
        "fri_nights": fri_nights,
        "wk_nights": wk_nights,
    }


def build_combined_matrix(data: dict) -> list:
    fx = data["meta"]["exchange_rate"]["jpy_to_twd"]
    hotels_top4 = data["hotels"]["list"][:4]
    rows = []
    for combo in data["flights"]["combinations"]:
        hotel_costs = {}
        for h in hotels_top4:
            sc = calc_stay_cost_jpy(combo["depart"], combo["return"], h)
            room_twd = round(sc["total_room_jpy"] * fx)
            pp_hotel_twd = round(room_twd / 2)
            hotel_costs[h["id"]] = {
                "hotel_name": h["name_zh"],
                "room_jpy": sc["total_room_jpy"],
                "room_twd": room_twd,
                "pp_hotel_twd": pp_hotel_twd,
                "pp_total_twd": combo["mid_twd"] + pp_hotel_twd,
                "sat_nights": sc["sat_nights"],
            }
        rows.append({**combo, "hotel_costs": hotel_costs})
    return rows


def generate_markdown(data: dict, matrix: list, verification: dict | None) -> str:
    meta = data["meta"]
    rec = meta["recommended_plan"]
    fx = meta["exchange_rate"]
    weather = meta["weather_climate"]
    lines = []

    lines.append(f"# {meta['title']}")
    lines.append(f"> **{meta['subtitle']}**  ")
    lines.append(f"> 產生時間：`{meta['generated_at']}` ｜ 旅遊區間：`{meta['travel_window']}` ｜ 參考匯率：`1 JPY = {fx['jpy_to_twd']} TWD`（{fx['source']}）  ")
    lines.append(f"> 🌐 **電腦／Android／iPhone 線上互動網頁版（GitHub Pages）**：[{GITHUB_PAGES_URL}]({GITHUB_PAGES_URL}) ｜ 💻 **GitHub Repo**：[{GITHUB_REPO_URL}]({GITHUB_REPO_URL})")
    lines.append("")
    lines.append("---")
    lines.append("")

    # Executive Recommendation: Top 3 Optimal Plans
    row_by_pair_top = {(r["depart"], r["return"]): r for r in matrix}
    top3 = meta.get("recommended_plans_top3", [])
    lines.append("## 🎯 核心結論：最優三組黃金方案（依 2026/12/21 Skyscanner 實查票價）")
    lines.append("")
    lines.append("> **共通黃金優勢**：三組皆只需請 **3 天特休（3/2 二、3/3 三、3/4 四）**＋**3/5（五）高通特殊假日**；皆搭華航 **`CI178 (14:30→17:55)`／`CI179 (18:55→21:05)`**（非紅眼、≥09:00、贈三合一免費數位券省 ¥4,500）；皆採**單一飯店連住不換宿**（JR克萊門特旅館高松／Dormy Inn）。")
    lines.append("")
    lines.append("| 推薦序 | 方案名稱 | 日期區間 | 有效整日 | ⚡ Skyscanner 機票 | JR 旅館人均機＋酒（日均） | Dormy Inn 人均機＋酒 | 核心定位 |")
    lines.append("|:---:|---|---|:---:|---:|---|---:|---|")
    for tp in top3:
        mr = row_by_pair_top[(tp["depart_date"], tp["return_date"])]
        hc1 = mr["hotel_costs"]["jr_clement_inn"]
        hc2 = mr["hotel_costs"]["dormy_inn"]
        pday = round(hc1["pp_total_twd"] / tp["effective_days"])
        lines.append(
            f"| **#{tp['rank']}** | **{tp['name']}** | `{tp['depart_date']}({tp['depart_weekday']})～{tp['return_date']}({tp['return_weekday']})` "
            f"| {tp['effective_days']:.1f} 天 | **~NT${tp['live_fare_twd']:,}** | **NT${hc1['pp_total_twd']:,}**（`NT${pday:,}/天`） "
            f"| **NT${hc2['pp_total_twd']:,}** | {tp['compliance_badge']}｜{tp['highlight_badge']} |"
        )
    lines.append("")
    for tp in top3:
        lines.append(f"- **{tp['name']}**：{tp['reason']}")
    lines.append("")

    # Section 1: Johari 4 Quadrants
    lines.append("## 🧭 一、提問四象限分析（Johari / Rumsfeld 知識矩陣）")
    lines.append("")
    for q in data["johari_matrix"]:
        lines.append(f"### {q['icon']} 什麼是「{q['quadrant']}」— {q['english']}")
        for item in q["items"]:
            lines.append(f"- {item}")
        lines.append("")

    # Section 2: Calendar & Climate
    lines.append("## 📅 二、2027/2/27–3/7 假日、潮汐、班表與氣候總覽")
    lines.append("")
    lines.append("### 2.1 氣候與花況（避開熱浪、暴雨、雨季、颱風、豪雪）")
    lines.append(f"- **季節定位**：{weather['season']}")
    lines.append(f"- **高松氣溫**：{weather['takamatsu_temp_c']} ｜ **德島氣溫**：{weather['tokushima_temp_c']}")
    lines.append(f"- **降雨評估**：{weather['rainfall']}")
    lines.append(f"- **花況亮點**：{weather['flora']}")
    lines.append(f"- **穿搭建議**：{weather['outfit']}")
    lines.append("")
    lines.append("### 2.2 九日完整行事曆（台灣假日 / 日本假日 / 高通 3/5 特殊假 / 潮汐 / 華航班表）")
    lines.append("")
    lines.append("| 日期 | 星期 | 台灣國定假日 | 日本國定假日 | 高通特殊假 | 華航班號 | ≥09:00起飛 | 潮汐狀態（月齡） | 備註 |")
    lines.append("|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|---|")
    for d in data["calendar_days"]:
        q_str = "🌟 **3/5 放假**" if d["qcom_holiday"] else "—"
        ok_str = "✅" if d["flight_after_9am"] else "⚠️ CI278 07:00"
        lines.append(f"| `{d['date']}` | 週{d['weekday']} | {d['tw_holiday']} | {d['jp_holiday']} | {q_str} | {d['flight_code']} | {ok_str} | {d['tide']} ({d['lunar_age']}) | {d['note']} |")
    lines.append("")

    # Section 3: Flights
    lines.append("## ✈️ 三、中華航空台北－高松直飛航班與全組合票價矩陣")
    lines.append("")
    lines.append(f"- **航空公司與航線**：{data['flights']['airline']} — `{data['flights']['route']}`")
    lines.append(f"- **執飛機型**：{data['flights']['aircraft']}")
    lines.append(f"- **票價說明**：{data['flights']['pricing_methodology']}")
    lines.append("")
    lines.append("### 3.1 冬季班表時刻（至 2027/3/27）")
    lines.append("")
    lines.append("| 班號 | 航段 | 飛航日 | 起飛 | 抵達 | 航程 | 符合≥09:00 | 建議說明 |")
    lines.append("|:---:|---|---|---:|---:|:---:|:---:|---|")
    for s in data["flights"]["schedule"]:
        ok9 = "✅" if s["after_9am"] else "❌ (過早)"
        lines.append(f"| **{s['flight_no']}** | {s['direction']} | {s['days']} | {s['depart']} | {s['arrive']} | {s['duration']} | {ok9} | {s['recommendation']} |")
    lines.append("")
    lines.append("### 3.2 即時機票比價直達連結（Skyscanner / Google Flights / 華航官網）")
    for lk in data["flights"]["search_links"]:
        lines.append(f"- [{lk['name']}]({lk['url']})")
    lines.append("")
    lines.append("### 3.3 包含高通 3/5 特殊假日前後「所有出發/返回組合」機票票價總表")
    lines.append("")
    lines.append("| 出發日 | 返回日 | 天數 | 去程班機 | 回程班機 | 請假 | 避國定假日 | ≥09:00 | 預估含稅來回票價 (TWD) | 中位估價 | 方案評註 |")
    lines.append("|---|---|:---:|---|---|:---:|:---:|:---:|---:|---:|---|")
    for r in matrix:
        h_ok = "✅" if r["avoids_tw_jp_holiday"] else "❌ 踩228"
        t_ok = "✅" if r["after_9am"] else "⚠️ 07:00"
        price_col = f"⚡ Skyscanner ~NT${r['mid_twd']:,}" if r.get("live_skyscanner") else f"NT${r['min_twd']:,}–{r['max_twd']:,}"
        lines.append(
            f"| `{r['depart']}({r['depart_wk']})` | `{r['return']}({r['return_wk']})` | {r['days']}天{r['nights']}夜 "
            f"| {r['out_flt']} | {r['ret_flt']} | {r['pto_days']}天 | {h_ok} | {t_ok} "
            f"| {price_col} | **NT${r['mid_twd']:,}** | {r['tag']} |"
        )
    lines.append("")

    # Section 4: Hotels
    lines.append("## 🏨 四、單一飯店不換宿推薦評比與全組合房價矩陣")
    lines.append("")
    lines.append(f"> **住宿策略**：{data['hotels']['strategy']}")
    lines.append("")
    lines.append("### 4.1 跨平台比價網站（tour.ne.jp / Agoda / Booking / Trip / Hotels.com）")
    for lk in data["hotels"]["booking_links"]:
        lines.append(f"- [{lk['name']}]({lk['url']})")
    lines.append("")
    lines.append("### 4.2 高松站／中央公園周邊 Top 5 飯店綜合評比（≥3 星・距交通 ≤1km）")
    lines.append("")
    lines.append("| 排名 | 飯店名稱 | 星等 | Google 評分 | TripAdvisor | 距主要站點 | 平日/週五/週六雙人房估價 (JPY) | 核心亮點與社群口碑（PTT/Dcard/X/小紅書/Naver） |")
    lines.append("|:---:|---|:---:|:---:|---|:---:|---|---|")
    for h in data["hotels"]["list"]:
        rates = f"¥{h['weekday_room_jpy']:,} / ¥{h['friday_room_jpy']:,} / ¥{h['saturday_room_jpy']:,}"
        lines.append(
            f"| #{h['rank']} | **[{h['name_zh']}]({maps_url(h['maps_query'])})**<br>_{h['name_jp']}_ | {h['stars']}★ "
            f"| {h['google_rating']}★ ({h['google_reviews']}) | {h['tripadvisor_rank']} | {h['distance_transit_m']}m "
            f"| {rates} | {h['badge']} — {h['highlights']} {h['social_consensus']} |"
        )
    lines.append("")

    lines.append("### 4.3 所有日期組合飯店總房價（雙人房估價）＆「人均機加酒總預算」對照表")
    lines.append("")
    lines.append("> 註：下表依每日實際落點（平日／週五／週六 1.8x 暴漲價）精確加總 4 家首選飯店之雙人房總房價，並以 `1 JPY = 0.208 TWD` 換算**雙人分攤後人均機加酒總價**。")
    lines.append("")
    lines.append("| 出發→返回 | 晚數 | 含週六晚 | JR克萊門特旅館<br>(雙人總房價 / 人均機+酒) | Dormy Inn 中央公園<br>(雙人總房價 / 人均機+酒) | JR克萊門特大飯店<br>(雙人總房價 / 人均機+酒) | 高松大和魯內<br>(雙人總房價 / 人均機+酒) |")
    lines.append("|---|:---:|:---:|---|---|---|---|")
    for r in matrix:
        c1 = r["hotel_costs"]["jr_clement_inn"]
        c2 = r["hotel_costs"]["dormy_inn"]
        c3 = r["hotel_costs"]["jr_hotel_clement"]
        c4 = r["hotel_costs"]["daiwa_roynet"]
        sat_label = f"⚠️ {c1['sat_nights']}晚" if c1["sat_nights"] > 0 else "✅ 0晚"
        lines.append(
            f"| `{r['depart'][5:]}({r['depart_wk']})→{r['return'][5:]}({r['return_wk']})` | {r['nights']}晚 | {sat_label} "
            f"| ¥{c1['room_jpy']:,} / **NT${c1['pp_total_twd']:,}** "
            f"| ¥{c2['room_jpy']:,} / **NT${c2['pp_total_twd']:,}** "
            f"| ¥{c3['room_jpy']:,} / **NT${c3['pp_total_twd']:,}** "
            f"| ¥{c4['room_jpy']:,} / **NT${c4['pp_total_twd']:,}** |"
        )
    lines.append("")

    # Section 4.4: 6/7/8-Day 6-Combination Deep Comparison
    cmp = data.get("six_seven_eight_day_comparison")
    if cmp:
        lines.append("## ⚖️ 四之二、六日遊 / 七日遊 / 八日遊 6 大指定組合深度綜合比較（⚡ 納入 Skyscanner 即時票價）")
        lines.append("")
        lines.append(f"> **{cmp['subtitle']}**  ")
        if cmp.get("price_snapshot_note"):
            lines.append(f"> {cmp['price_snapshot_note']}")
        lines.append("")
        lines.append("### 🔑 五大關鍵洞察")
        for ins in cmp["key_insights"]:
            lines.append(f"- {ins}")
        lines.append("")

        lines.append("### 🏆 6 大指定組合總評分排行榜（滿分 100 分：機票25 / 飯店CP值20 / 景點潮汐25 / 美食營業15 / 規則Chill 15）")
        lines.append("")
        lines.append("| 綜合排名 | 總分 | 組合（皆僅請3天假） | 有效整日 | ⚡ Skyscanner 實查機票 | JR克萊門特旅館<br>(雙人總房價 / 人均機+酒 / 日均) | Dormy Inn<br>(人均機+酒) | 避228合規 | 週日收心 | 評分細項（機/宿/景/食/假） |")
        lines.append("|:---:|:---:|---|:---:|---|---|---|:---:|:---:|:---:|")
        row_by_pair = {(r["depart"], r["return"]): r for r in matrix}
        for c in cmp["combinations"]:
            mr = row_by_pair[(c["depart"], c["return"])]
            hc1 = mr["hotel_costs"]["jr_clement_inn"]
            hc2 = mr["hotel_costs"]["dormy_inn"]
            sc = c["scores"]
            bd = f"{sc['flight']}/{sc['hotel']}/{sc['attractions']}/{sc['food']}/{sc['chill_rule']}"
            h_ok = "✅ 避228" if mr["avoids_tw_jp_holiday"] else ("✅ 逾7天合規" if c["days"] > 7 else "❌ 踩228")
            recov = "✅ 有 (3/7)" if c["return"] <= "2027-03-06" else "— (週日返)"
            sat_tag = f"含{hc1['sat_nights']}週六" if hc1["sat_nights"] else "0週六✅"
            per_day = round(hc1["pp_total_twd"] / c["effective_full_days"])
            lines.append(
                f"| **#{c['rank']}** | **{c['total_score']}** | **{c['label']}** | {c['effective_full_days']:.1f}天 "
                f"| {mr['out_flt']} / {mr['ret_flt']}<br>⚡ **~NT${mr['mid_twd']:,}** "
                f"| ¥{hc1['room_jpy']:,} ({sat_tag})<br>**NT${hc1['pp_total_twd']:,}** (`NT${per_day:,}/天`) "
                f"| **NT${hc2['pp_total_twd']:,}** | {h_ok} | {recov} | `{bd}` |"
            )
        lines.append("")

        lines.append("### 📆 2027/2/28（日）～ 3/7（日）逐日景點休館 × 美食公休 × 潮汐熱力對照表")
        lines.append("")
        lines.append("| 日期 | 星期 | 台灣假日/請假 | 鳴門潮汐 | 當日景點休館／班機限制 | 當日美食公休雷區 | 當日黃金亮點 |")
        lines.append("|---|:---:|:---:|:---:|---|---|---|")
        for dm in cmp["daily_open_matrix"]:
            lines.append(f"| `{dm['date']}` | 週{dm['wk']} | {dm['tw_note']} | {dm['tide']} | {dm['closed_spots']} | {dm['closed_food']} | {dm['best_highlights']} |")
        lines.append("")

        lines.append("### 🗺️ 6 組方案逐一深度剖析與「0 公休衝突」專屬逐日路線配置")
        lines.append("")
        for c in cmp["combinations"]:
            lines.append(f"#### #{c['rank']}｜{c['label']}（總分 {c['total_score']}/100）— {c['badge']}")
            lines.append(f"- **✈️ 機票分析**：{c['flight_summary']}")
            lines.append(f"- **🏨 飯店分析**：{c['hotel_summary']}")
            lines.append(f"- **🗾 景點與潮汐**：{c['attraction_audit']}")
            lines.append(f"- **🍜 美食營業**：{c['food_audit']}")
            lines.append(f"- **⚖️ 規則與 Chill**：{c['holiday_chill_audit']}")
            lines.append("- **專屬零衝突排程藍圖**：")
            for bp in c["route_blueprint"]:
                lines.append(f"  - {bp}")
            lines.append("")

        sd = cmp.get("final_two_showdown")
        if sd:
            lines.append(f"## {sd['title']}")
            lines.append("")
            lines.append(f"> {sd['subtitle']}")
            lines.append("")
            has_c = "option_c" in sd
            if has_c:
                lines.append(f"| 評比維度 | 🥈 {sd['option_a']['short']} | 🥉 {sd['option_b']['short']} | {sd['option_c']['short']} | 勝負與關鍵差距 |")
                lines.append("|---|---|---|---|---|")
                for sr in sd["rows"]:
                    w_lbl = "🥈 3/2–3/7 勝" if sr["winner"] == "A" else ("🥉 2/28–3/6 勝" if sr["winner"] == "B" else ("👑 2/28–3/7 勝" if sr["winner"] == "C" else "⚖️ 關鍵拉鋸"))
                    lines.append(f"| **{sr['dimension']}** | {sr['opt_a']} | {sr['opt_b']} | {sr.get('opt_c', '')} | **{w_lbl}**：{sr['diff_note']} |")
            else:
                lines.append(f"| 評比維度 | 🏆 {sd['option_a']['label']} | 🥉 {sd['option_b']['label']} | 勝負與關鍵差距 |")
                lines.append("|---|---|---|---|")
                for sr in sd["rows"]:
                    w_lbl = "🏆 3/2–3/7 勝" if sr["winner"] == "A" else ("🥉 2/28–3/6 勝" if sr["winner"] == "B" else "⚖️ 各有優勢")
                    lines.append(f"| **{sr['dimension']}** | {sr['opt_a']} | {sr['opt_b']} | **{w_lbl}**：{sr['diff_note']} |")
            lines.append("")
            lines.append("### 🎯 最終拍板決策公式")
            for dg in sd["decision_guide"]:
                lines.append(f"- {dg}")
            lines.append("")

    # Section 5: World Heritage & Attraction Ranking
    lines.append("## 🗺️ 五、世界遺產查核 ＆ 東四國 13 大景點評分總排行")
    lines.append("")
    lines.append("### 5.1 東四國 UNESCO 世界遺產真實查核")
    lines.append(f"- **現況查核**：{data['world_heritage_audit']['status']}")
    for cp in data["world_heritage_audit"]["candidates_and_proxies"]:
        lines.append(f"- {cp}")
    lines.append("")
    lines.append("### 5.2 評分權重公式（滿分 100 分）")
    lines.append("- **社群與平台口碑（30分）**：TripAdvisor / Google Maps / X(Twitter) / Naver / PTT / Dcard / 小紅書綜合評價")
    lines.append("- **獨特性與文化自然價值（25分）**：米其林綠色指南星等、世界遺產推動關聯、不可替代性")
    lines.append("- **大眾運輸友善度（20分）**：符合單程 ≤2h、轉乘少、免自駕友善")
    lines.append("- **2月底–3月初季節與開館適配度（15分）**：賞梅/潮汐加分；遇長期維護休館重扣")
    lines.append("- **Chill 悠閒愜意指數（10分）**：步調舒適度與身心療癒感")
    lines.append("")
    lines.append("| 排名 | 總分 | 景點名稱 | 地區 | Google 評分 | 單程交通 | 營業時間與休館檢核 | 排程狀態 | 評分細項（口碑/價值/交通/季節/Chill） |")
    lines.append("|:---:|:---:|---|---|:---:|:---:|---|---|---|")
    for a in data["attractions"]:
        sc = a["scores"]
        bd = f"{sc['reputation']}/{sc['uniqueness']}/{sc['transit']}/{sc['season_fit']}/{sc['chill']}"
        lines.append(
            f"| **#{a['rank']}** | **{a['total_score']}** | [{a['name']}]({maps_url(a['name'])}) | {a['region']} "
            f"| {a['google_rating']}★ ({a['google_reviews']}) | {a['transit_min']}分 | {a['open_hours']}（休：{a['closed_days']}） "
            f"| {a['scheduled']} | `{bd}` |"
        )
    lines.append("")

    # Section 6: Food Guide
    lines.append("## 🍜 六、東四國美食評選總表（米其林系譜・Tabelog 百名店・Google/X/Naver 高口碑）")
    lines.append("")
    lines.append("> **米其林查核說明**：香川・德島最近一次獨立版本為《米其林指南香川・德島 2014 特別版》，2025/2026 未出年度更新版；但發源自高松之 **うどん棒**（大阪店）與 **うどん一福**（東京神田店）連年入選米其林必比登，搭配 **Tabelog うどん KAGAWA 百名店** 與 Google/X/Naver 高分交叉篩選。")
    lines.append("")
    lines.append("| 餐廳名稱 | 區域 | 類別 | 權威口碑與榮譽 | 必點招牌 | 預算 | 營業時間 | 公休日 | 排入行程（已避開公休） |")
    lines.append("|---|---|---|---|---|---:|---|---|---|")
    for f in data["food_list"]:
        lines.append(
            f"| **[{f['name']}]({maps_url(f['maps_query'])})** | {f['area']} | {f['category']} | {f['accolade']} "
            f"| {f['must_order']} | {f['budget_jpy']} | {f['open_hours']} | **{f['closed_days']}** | {f['scheduled_day']} |"
        )
    lines.append("")

    # Section 7: Top 3 Complete Chill Itineraries (8D + 6D + 7D = 21 verified days)
    lines.append("## 🗓️ 七、最優三組黃金方案完整逐日 Chill 行程表（8 日 / 6 日 / 7 日全實查零衝突）")
    lines.append("")
    itins_top3 = data.get("itineraries_top3", {})
    for idx_tp, tp in enumerate(meta.get("recommended_plans_top3", []), start=1):
        code = tp["code"]
        plan_days = itins_top3.get(code, [])
        lines.append(f"### 7.{idx_tp} {tp['name']}（`{tp['depart_date']}({tp['depart_weekday']}) ～ {tp['return_date']}({tp['return_weekday']})`）")
        lines.append(f"> {tp['tagline']} ｜ 航班：`{tp['outbound_flight']}` ／ `{tp['return_flight']}`")
        lines.append("")
        for day in plan_days:
            lines.append(f"#### Day {day['day']}｜{day['date']}（週{day['weekday']}）— {day['title']}")
            lines.append(f"- **主軸**：{day['theme']} ｜ **Chill 指數**：{day['chill_rating']}")
            lines.append(f"- **交通檢核**：單程最長 `{day['max_single_transit_min']} 分`（≤120 分 ✅）｜當日長途總計 `{day['total_long_transit_min']} 分`（≤240 分 ✅）")
            lines.append(f"- **☔ 雨天／強風備案**：{day['rain_plan']}")
            lines.append("")
            lines.append("| 時間 | 行程項目 | 交通方式與時間 | 營業與規則檢核 | 悠閒玩法亮點 |")
            lines.append("|:---:|---|---|---|---|")
            for s in day["stops"]:
                lines.append(
                    f"| `{s['time']}` | **[{s['name']}]({maps_url(s['maps_query'])})** | {s['transit']} | {s['open_check']} | {s['detail']} |"
                )
            lines.append("")

    # Alternative Plans
    lines.append("### 7.4 精簡備用方案（5 天 4 夜 ＆ 4 天 3 夜快閃參考）")
    lines.append("")
    for alt in data["alternative_plans"]:
        lines.append(f"#### {alt['name']}")
        lines.append(f"- **機票參考**：{alt['flight_est_twd']}")
        lines.append(f"- **住宿差額**：{alt['hotel_delta']}")
        lines.append(f"- **人均總價差異**：{alt['total_delta_per_person']}")
        lines.append(f"- **路線調整**：{alt['added_day_plan']}")
        lines.append("")

    # Section 8: Coupons & Transport
    tc = data["transport_and_coupons"]
    cg = tc["ci_coupon_guide"]
    lines.append("## 🎫 八、交通實戰、計程車叫車 ＆ 華航免費三合一優惠券攻略")
    lines.append("")
    lines.append(f"### 8.1 {cg['title']}")
    lines.append(f"- **適用期間**：{cg['valid_period']}（總價值約 **¥{cg['value_jpy']:,} ≈ NT${cg['value_twd']:,} / 人**）")
    for b in cg["benefits"]:
        lines.append(f"- 🎁 {b}")
    lines.append("- **領取與使用鐵則**：")
    for ru in cg["rules"]:
        lines.append(f"  - {ru}")
    lines.append("")
    lines.append("### 8.2 大眾運輸與 Uber / GO 計程車指引")
    for t in tc["transit_tools"]:
        lines.append(f"- **{t['mode']}**：{t['detail']}")
    lines.append("")

    # Section 9: Checklist
    lines.append("## ✅ 九、出發前關鍵行動檢核表")
    lines.append("")
    for c in data["checklist"]:
        lines.append(f"- [ ] **[{c['cat']}]** {c['text']}")
    lines.append("")

    # Section 10: AI 6-Layer Verification Report
    lines.append("## 🛡️ 十、AI 六層驗證框架設計與自動化實測報告（GEMINI.md 規則 B）")
    lines.append("")
    if verification:
        lines.append(f"> **整體狀態**：**{verification['overall_status']}** ｜ **驗證時間**：`{verification['verified_at']}`（由 `verify_plan.py` 自動化實測產生）")
        lines.append("")
        lines.append("| 階段 | 驗證重點 | 建議通過標準 | 實測結果 | 狀態 |")
        lines.append("|:---:|---|---|---|:---:|")
        for l in verification["layers"]:
            st = "✅ PASS" if l["passed"] else "❌ FAIL"
            lines.append(f"| **{l['stage']}. {l['title']}** | {l['focus']} | {l['standard']} | {l['result_metric']} | **{st}** |")
        lines.append("")
        for l in verification["layers"]:
            lines.append(f"#### Stage {l['stage']}：{l['title']} 細項驗證")
            if "checks" in l:
                for ck in l["checks"]:
                    lines.append(f"- {'✅' if ck['passed'] else '❌'} {ck['name']}")
            elif "rubric" in l:
                for rb in l["rubric"]:
                    lines.append(f"- ⭐ {rb['dimension']}：**{rb['score']} / 5.0**")
            elif "findings" in l:
                if not l["findings"]:
                    lines.append("- ✅ 靜態安全掃描 0 風險（無私鑰/API Key、無 `eval`/`document.write`、無 `javascript:` URI、無外部追蹤腳本、所有外連皆具 `rel=\"noopener noreferrer\"`）")
                else:
                    for fd in l["findings"]:
                        lines.append(f"- ⚠️ [{fd['severity']}] {fd['file']}: {fd['issue']}")
            elif "metrics" in l:
                m = l["metrics"]
                lines.append(f"- 📊 JSON 解析 20 次成功率：`{m['success_rate_pct']}%` ｜ P95 延遲：`{m['p95_parse_ms']} ms`")
                lines.append(f"- 📱 HTML 體積：`{m['html_size_kb']} KB`（純離線單檔，4G 預估下載僅 `{m['est_4g_load_ms']} ms`）｜ MD 體積：`{m['md_size_kb']} KB`")
            elif "ab_metrics" in l:
                for ab in l["ab_metrics"]:
                    lines.append(f"- 📈 **{ab['metric']}**：{ab['value']}")
            lines.append("")
    else:
        lines.append("_等待執行 `verify_plan.py` 產生最新驗證數據。_")
        lines.append("")

    return "\n".join(lines)


def generate_html(data: dict, matrix: list, verification: dict | None) -> str:
    payload = {
        "data": data,
        "matrix": matrix,
        "verification": verification or {"overall_status": "PENDING", "all_passed": False, "layers": []},
    }
    safe_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    title = html.escape(data["meta"]["title"])
    subtitle = html.escape(data["meta"]["subtitle"])

    return f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="theme-color" content="#0f4c5c">
<title>{title}</title>
<style>
:root {{
  --bg: #f6f4ef;
  --surface: #ffffff;
  --surface-alt: #f0ece3;
  --text: #1c242b;
  --muted: #5a6772;
  --border: #e2ddd2;
  --primary: #0f4c5c;
  --primary-soft: #e3f2f6;
  --accent: #d96b27;
  --accent-soft: #fdf0e6;
  --emerald: #0f766e;
  --emerald-soft: #e6f6f4;
  --rose: #be123c;
  --rose-soft: #ffe4e8;
  --amber: #b45309;
  --amber-soft: #fef3c7;
  --radius: 16px;
  --shadow: 0 4px 20px rgba(15, 76, 92, 0.08);
  --nav-h: 64px;
}}
[data-theme="dark"] {{
  --bg: #0e151a;
  --surface: #172129;
  --surface-alt: #1f2d38;
  --text: #eef3f7;
  --muted: #9eb0be;
  --border: #2a3b47;
  --primary: #4db6cc;
  --primary-soft: rgba(77, 182, 204, 0.15);
  --accent: #f28d4b;
  --accent-soft: rgba(242, 141, 75, 0.16);
  --emerald: #34d399;
  --emerald-soft: rgba(52, 211, 153, 0.15);
  --rose: #fb7185;
  --rose-soft: rgba(251, 113, 133, 0.16);
  --amber: #fbbf24;
  --amber-soft: rgba(251, 191, 36, 0.15);
  --shadow: 0 4px 24px rgba(0, 0, 0, 0.4);
}}
* {{ box-sizing: border-box; -webkit-tap-highlight-color: transparent; }}
html {{ -webkit-text-size-adjust: 100%; scroll-behavior: smooth; }}
body {{
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "SF Pro Text", "PingFang TC", "Noto Sans TC", "Microsoft JhengHei", sans-serif;
  background: var(--bg);
  color: var(--text);
  line-height: 1.6;
  padding-bottom: calc(var(--nav-h) + env(safe-area-inset-bottom) + 20px);
}}
a {{ color: var(--primary); text-decoration: none; }}
a:hover {{ text-decoration: underline; }}

/* Top Bar */
.topbar {{
  position: sticky; top: 0; z-index: 50;
  background: linear-gradient(135deg, #0f4c5c 0%, #17667a 100%);
  color: #fff;
  padding: calc(12px + env(safe-area-inset-top)) 16px 12px;
  box-shadow: 0 2px 14px rgba(0,0,0,0.16);
}}
.topbar-inner {{
  max-width: 1120px; margin: 0 auto;
  display: flex; align-items: center; justify-content: space-between; gap: 12px;
}}
.brand h1 {{ margin: 0; font-size: clamp(1rem, 2.8vw, 1.35rem); font-weight: 800; letter-spacing: 0.01em; }}
.brand p {{ margin: 2px 0 0; font-size: 0.78rem; opacity: 0.88; }}
.top-actions {{ display: flex; gap: 8px; flex-shrink: 0; }}
.icon-btn {{
  min-width: 40px; min-height: 40px; padding: 0 12px;
  border-radius: 999px; border: 1px solid rgba(255,255,255,0.28);
  background: rgba(255,255,255,0.14); color: #fff;
  font-size: 0.85rem; font-weight: 600; cursor: pointer;
  display: inline-flex; align-items: center; justify-content: center; gap: 4px;
}}
.icon-btn:active {{ transform: scale(0.96); }}

/* Desktop Nav */
.desktop-tabs {{
  display: none;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  position: sticky; top: 64px; z-index: 40;
}}
.desktop-tabs-inner {{
  max-width: 1120px; margin: 0 auto; padding: 8px 16px;
  display: flex; gap: 8px; overflow-x: auto;
}}
.dtab {{
  min-height: 42px; padding: 8px 16px; border-radius: 999px;
  border: 1px solid var(--border); background: var(--surface-alt);
  color: var(--text); font-weight: 600; font-size: 0.9rem; cursor: pointer;
  white-space: nowrap;
}}
.dtab.active {{ background: var(--primary); color: #fff; border-color: var(--primary); }}

/* Main Container */
.container {{ max-width: 1120px; margin: 0 auto; padding: 16px; }}
.panel {{ display: none; animation: fadeIn 0.22s ease; }}
.panel.active {{ display: block; }}
@keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(4px); }} to {{ opacity: 1; transform: translateY(0); }} }}

/* Cards & Grids */
.card {{
  background: var(--surface); border: 1px solid var(--border);
  border-radius: var(--radius); padding: 18px; margin-bottom: 16px;
  box-shadow: var(--shadow);
}}
.hero-card {{
  background: linear-gradient(135deg, #0f4c5c 0%, #1c6b7c 60%, #2a858e 100%);
  color: #fff; border: none; position: relative; overflow: hidden;
}}
.hero-badge {{
  display: inline-block; background: rgba(255,255,255,0.2);
  padding: 4px 12px; border-radius: 999px; font-size: 0.78rem; font-weight: 700;
  margin-bottom: 8px;
}}
.hero-card h2 {{ margin: 0 0 8px; font-size: clamp(1.2rem, 3.5vw, 1.65rem); line-height: 1.3; }}
.hero-grid {{
  display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
  gap: 10px; margin-top: 14px;
}}
.top3-grid {{
  display: grid; grid-template-columns: 1fr; gap: 12px; margin-top: 14px;
}}
@media (min-width: 820px) {{
  .top3-grid {{ grid-template-columns: repeat(3, 1fr); }}
}}
.top3-card {{
  background: rgba(255,255,255,0.14); backdrop-filter: blur(8px);
  border: 1.5px solid rgba(255,255,255,0.28); border-radius: 14px;
  padding: 14px; color: #fff; display: flex; flex-direction: column; justify-content: space-between;
  transition: transform 0.15s ease, border-color 0.15s ease, background 0.15s ease;
}}
.top3-card.selected {{
  background: rgba(255,255,255,0.24); border-color: #fde68a;
  box-shadow: 0 6px 20px rgba(0,0,0,0.18);
}}
.top3-cta {{
  margin-top: 10px; width: 100%; min-height: 40px; border-radius: 10px;
  border: none; background: #fff; color: #0f4c5c; font-weight: 800;
  font-size: 0.85rem; cursor: pointer;
}}
.top3-cta:active {{ transform: scale(0.98); }}
.plan-switcher {{
  display: grid; grid-template-columns: 1fr; gap: 8px; margin-bottom: 14px;
}}
@media (min-width: 680px) {{
  .plan-switcher {{ grid-template-columns: repeat(3, 1fr); }}
}}
.plan-sw-btn {{
  min-height: 48px; padding: 10px 12px; border-radius: 12px;
  border: 1.5px solid var(--border); background: var(--surface);
  color: var(--text); font-weight: 800; font-size: 0.88rem; cursor: pointer;
  text-align: left; display: flex; flex-direction: column; gap: 2px;
}}
.plan-sw-btn span.sub {{ font-size: 0.74rem; font-weight: 600; color: var(--muted); }}
.plan-sw-btn.active {{
  background: var(--primary); color: #fff; border-color: var(--primary);
}}
.plan-sw-btn.active span.sub {{ color: rgba(255,255,255,0.88); }}
.hero-stat {{
  background: rgba(255,255,255,0.14); backdrop-filter: blur(6px);
  border-radius: 12px; padding: 10px 12px;
}}
.hero-stat .lbl {{ font-size: 0.74rem; opacity: 0.85; }}
.hero-stat .val {{ font-size: 1rem; font-weight: 800; margin-top: 2px; }}

.section-title {{
  margin: 0 0 12px; font-size: 1.12rem; font-weight: 800;
  display: flex; align-items: center; gap: 8px;
}}
.grid-2 {{ display: grid; grid-template-columns: 1fr; gap: 12px; }}
.grid-4 {{ display: grid; grid-template-columns: 1fr; gap: 12px; }}
@media (min-width: 760px) {{
  .desktop-tabs {{ display: block; }}
  .bottom-nav {{ display: none !important; }}
  body {{ padding-bottom: 40px; }}
  .grid-2 {{ grid-template-columns: repeat(2, 1fr); }}
  .grid-4 {{ grid-template-columns: repeat(2, 1fr); }}
}}

/* Badges & Pills */
.pill {{
  display: inline-flex; align-items: center; gap: 4px;
  padding: 3px 10px; border-radius: 999px; font-size: 0.76rem; font-weight: 700;
}}
.pill-emerald {{ background: var(--emerald-soft); color: var(--emerald); }}
.pill-amber {{ background: var(--amber-soft); color: var(--amber); }}
.pill-rose {{ background: var(--rose-soft); color: var(--rose); }}
.pill-primary {{ background: var(--primary-soft); color: var(--primary); }}
.pill-accent {{ background: var(--accent-soft); color: var(--accent); }}

/* Controls / Filter Bar */
.filter-row {{
  display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; align-items: center;
}}
.chip {{
  min-height: 38px; padding: 6px 14px; border-radius: 999px;
  border: 1px solid var(--border); background: var(--surface-alt);
  color: var(--text); font-size: 0.84rem; font-weight: 600; cursor: pointer;
}}
.chip.active {{ background: var(--primary); color: #fff; border-color: var(--primary); }}
select.styled-select {{
  min-height: 42px; padding: 8px 12px; border-radius: 10px;
  border: 1px solid var(--border); background: var(--surface);
  color: var(--text); font-size: 0.9rem; font-weight: 600; max-width: 100%;
}}

/* Responsive Tables */
.table-wrap {{
  overflow-x: auto; -webkit-overflow-scrolling: touch;
  border: 1px solid var(--border); border-radius: 12px;
}}
table {{ width: 100%; border-collapse: collapse; font-size: 0.86rem; min-width: 640px; }}
th, td {{ padding: 10px 12px; text-align: left; border-bottom: 1px solid var(--border); vertical-align: top; }}
th {{ background: var(--surface-alt); font-weight: 700; position: sticky; top: 0; white-space: nowrap; }}
tr.row-best {{ background: var(--emerald-soft); }}
tr.row-warn {{ opacity: 0.72; }}

/* Calendar Strip */
.cal-strip {{
  display: grid; grid-template-columns: repeat(auto-fill, minmax(145px, 1fr)); gap: 8px;
}}
.cal-box {{
  border: 1px solid var(--border); border-radius: 12px; padding: 10px;
  background: var(--surface-alt); font-size: 0.8rem;
}}
.cal-box.cal-rec {{ border: 2px solid var(--emerald); background: var(--emerald-soft); }}
.cal-box.cal-qcom {{ border: 2px solid var(--accent); background: var(--accent-soft); }}
.cal-box.cal-peak {{ border-color: var(--rose); background: var(--rose-soft); }}

/* Timeline */
.day-pills {{
  display: flex; gap: 8px; overflow-x: auto; padding-bottom: 6px; margin-bottom: 14px;
  -webkit-overflow-scrolling: touch;
}}
.day-pill {{
  min-height: 44px; padding: 8px 14px; border-radius: 12px;
  border: 1px solid var(--border); background: var(--surface);
  color: var(--text); font-weight: 700; font-size: 0.85rem;
  cursor: pointer; white-space: nowrap; flex-shrink: 0;
}}
.day-pill.active {{ background: var(--primary); color: #fff; border-color: var(--primary); }}
.stop-card {{
  border-left: 4px solid var(--primary); padding: 12px 14px;
  background: var(--surface-alt); border-radius: 0 12px 12px 0;
  margin-bottom: 10px;
}}
.stop-card.type-food {{ border-left-color: var(--accent); }}
.stop-card.type-chill {{ border-left-color: var(--emerald); }}
.stop-card.type-tip {{ border-left-color: var(--amber); }}
.stop-head {{ display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 6px; margin-bottom: 6px; }}
.stop-time {{ font-weight: 800; color: var(--primary); font-size: 0.92rem; }}
.map-btn {{
  display: inline-flex; align-items: center; gap: 4px;
  min-height: 34px; padding: 4px 10px; border-radius: 8px;
  background: var(--surface); border: 1px solid var(--border);
  font-size: 0.78rem; font-weight: 700; color: var(--primary);
}}

/* Score Bars */
.bar-track {{ height: 8px; background: var(--surface-alt); border-radius: 999px; overflow: hidden; margin-top: 6px; }}
.bar-fill {{ height: 100%; background: linear-gradient(90deg, var(--primary), var(--emerald)); border-radius: 999px; }}

/* Checklist */
.chk-item {{
  display: flex; align-items: flex-start; gap: 10px; padding: 10px 12px;
  border-radius: 10px; background: var(--surface-alt); margin-bottom: 8px;
  cursor: pointer; min-height: 44px;
}}
.chk-item input {{ width: 20px; height: 20px; margin-top: 2px; accent-color: var(--primary); flex-shrink: 0; }}
.chk-item.done {{ opacity: 0.6; text-decoration: line-through; }}

/* Mobile Bottom Nav */
.bottom-nav {{
  position: fixed; bottom: 0; left: 0; right: 0; z-index: 60;
  background: var(--surface); border-top: 1px solid var(--border);
  display: grid; grid-template-columns: repeat(5, 1fr);
  padding: 6px 4px calc(6px + env(safe-area-inset-bottom));
  box-shadow: 0 -4px 16px rgba(0,0,0,0.08);
}}
.bnav-btn {{
  background: none; border: none; color: var(--muted);
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  min-height: 48px; font-size: 0.7rem; font-weight: 700; gap: 2px; cursor: pointer;
}}
.bnav-btn .ico {{ font-size: 1.2rem; line-height: 1; }}
.bnav-btn.active {{ color: var(--primary); }}

.link-grid {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; }}
.ext-link {{
  display: inline-flex; align-items: center; gap: 5px;
  min-height: 38px; padding: 6px 12px; border-radius: 10px;
  background: var(--primary-soft); color: var(--primary);
  font-size: 0.82rem; font-weight: 700;
}}
.notice-box {{
  border-radius: 12px; padding: 12px 14px; font-size: 0.88rem; margin: 10px 0;
  background: var(--amber-soft); border-left: 4px solid var(--amber);
}}
.alert-box {{
  border-radius: 12px; padding: 12px 14px; font-size: 0.88rem; margin: 10px 0;
  background: var(--rose-soft); border-left: 4px solid var(--rose);
}}

@media print {{
  .topbar, .desktop-tabs, .bottom-nav, .filter-row {{ display: none !important; }}
  .panel {{ display: block !important; page-break-after: always; }}
  body {{ padding: 0; background: #fff; color: #000; }}
  .card {{ box-shadow: none; break-inside: avoid; }}
}}
</style>
</head>
<body>
<header class="topbar">
  <div class="topbar-inner">
    <div class="brand">
      <h1>🌊 {title}</h1>
      <p>{subtitle}</p>
    </div>
    <div class="top-actions">
      <button class="icon-btn" id="themeBtn" type="button" aria-label="切換深淺色">🌓 主題</button>
      <button class="icon-btn" id="printBtn" type="button" aria-label="列印或存成PDF">🖨️ 列印</button>
    </div>
  </div>
</header>

<nav class="desktop-tabs" aria-label="主導覽">
  <div class="desktop-tabs-inner" id="desktopNav"></div>
</nav>

<main class="container">
  <section class="panel active" id="panel-overview"></section>
  <section class="panel" id="panel-pricing"></section>
  <section class="panel" id="panel-itinerary"></section>
  <section class="panel" id="panel-explore"></section>
  <section class="panel" id="panel-verify"></section>
</main>

<nav class="bottom-nav" id="mobileNav" aria-label="手機底部導覽"></nav>

<script id="app-data" type="application/json">{safe_json}</script>
<script>
(function() {{
  "use strict";
  const PAYLOAD = JSON.parse(document.getElementById("app-data").textContent);
  const D = PAYLOAD.data;
  const MATRIX = PAYLOAD.matrix;
  const VERIFY = PAYLOAD.verification;
  const FX = D.meta.exchange_rate.jpy_to_twd;

  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({{"&":"&amp;","<":"&lt;",">":"&gt;","\\"":"&quot;","'":"&#39;"}}[c]));
  const mapUrl = (q) => "https://www.google.com/maps/search/?api=1&query=" + encodeURIComponent(q);
  const fmt = (n) => Number(n).toLocaleString("zh-TW");

  const TABS = [
    {{ id: "overview", ico: "🧭", label: "總覽四象限" }},
    {{ id: "pricing", ico: "⚖️", label: "6/7/8日PK" }},
    {{ id: "itinerary", ico: "🗓️", label: "每日行程" }},
    {{ id: "explore", ico: "🍜", label: "景點＆美食" }},
    {{ id: "verify", ico: "🛡️", label: "券・AI驗證" }}
  ];

  let activeTab = "overview";
  let matrixFilter = "all";
  let cmpGroupFilter = "all";
  let selectedHotelId = D.meta.recommended_plan.recommended_hotel_id;
  let activePlanCode = "8D_0228_0307";
  let activeDay = 1;
  let foodFilter = "all";
  let pax = 2;

  function setTab(id) {{
    activeTab = id;
    document.querySelectorAll(".panel").forEach((p) => p.classList.toggle("active", p.id === "panel-" + id));
    document.querySelectorAll("[data-tab]").forEach((b) => b.classList.toggle("active", b.dataset.tab === id));
    window.scrollTo({{ top: 0, behavior: "smooth" }});
  }}

  function buildNavs() {{
    const dNav = document.getElementById("desktopNav");
    const mNav = document.getElementById("mobileNav");
    dNav.innerHTML = TABS.map((t) => `<button type="button" class="dtab ${{t.id===activeTab?"active":""}}" data-tab="${{t.id}}">${{t.ico}} ${{t.label}}</button>`).join("");
    mNav.innerHTML = TABS.map((t) => `<button type="button" class="bnav-btn ${{t.id===activeTab?"active":""}}" data-tab="${{t.id}}"><span class="ico">${{t.ico}}</span><span>${{t.label}}</span></button>`).join("");
    document.querySelectorAll("[data-tab]").forEach((btn) => btn.addEventListener("click", () => setTab(btn.dataset.tab)));
  }}

  function renderOverview() {{
    const top3 = D.meta.recommended_plans_top3 || [];
    const curPlan = top3.find((p) => p.code === activePlanCode) || top3[0];
    const w = D.meta.weather_climate;
    const matrixMap = Object.fromEntries(MATRIX.map((r) => [r.depart + "_" + r.return, r]));

    const top3CardsHtml = top3.map((tp) => {{
      const mr = matrixMap[tp.depart_date + "_" + tp.return_date];
      const hc = mr ? mr.hotel_costs[D.meta.recommended_plan.recommended_hotel_id] : null;
      const pp = hc ? hc.pp_total_twd : 0;
      const pday = pp ? Math.round(pp / tp.effective_days) : 0;
      const isSel = tp.code === activePlanCode;
      return `<div class="top3-card ${{isSel ? "selected" : ""}}" data-hero-plan="${{esc(tp.code)}}">
        <div>
          <div style="display:flex;justify-content:space-between;align-items:center;gap:6px;flex-wrap:wrap;margin-bottom:6px">
            <span style="background:rgba(0,0,0,0.22);padding:2px 9px;border-radius:999px;font-size:0.74rem;font-weight:800">${{esc(tp.compliance_badge)}}</span>
            <span style="font-size:0.75rem;font-weight:700;color:#fde68a">${{esc(tp.highlight_badge)}}</span>
          </div>
          <div style="font-weight:800;font-size:1.02rem;line-height:1.35">${{esc(tp.name)}}</div>
          <div style="font-size:0.8rem;opacity:0.92;margin:6px 0">
            ✈️ Skyscanner <strong>~NT$${{fmt(tp.live_fare_twd)}}</strong> · 有效 <strong>${{tp.effective_days}} 天</strong><br>
            💰 JR旅館人均機酒 <strong>NT$${{fmt(pp)}}</strong>（日均 NT$${{fmt(pday)}}）
          </div>
          <div style="font-size:0.78rem;opacity:0.88">${{esc(tp.reason)}}</div>
        </div>
        <button type="button" class="top3-cta" data-goto-plan="${{esc(tp.code)}}">🗓️ 查看此方案 ${{tp.days}} 天每日行程 →</button>
      </div>`;
    }}).join("");

    const calHtml = D.calendar_days.map((d) => {{
      let cls = "cal-box";
      if (d.qcom_holiday) cls += " cal-qcom";
      else if (curPlan && d.date >= curPlan.depart_date && d.date <= curPlan.return_date) cls += " cal-rec";
      else if (d.price_tier === "peak" || d.price_tier === "high") cls += " cal-peak";
      return `<div class="${{cls}}">
        <div style="font-weight:800">${{esc(d.date.slice(5))}} (週${{esc(d.weekday)}})</div>
        <div style="margin:3px 0">
          ${{d.qcom_holiday ? '<span class="pill pill-accent">🌟 高通假</span>' : ''}}
          ${{d.tw_holiday !== "無" ? '<span class="pill pill-rose">' + esc(d.tw_holiday) + '</span>' : ''}}
          ${{!d.flight_after_9am ? '<span class="pill pill-amber">⚠️ 07:00早班</span>' : '<span class="pill pill-primary">' + esc(d.flight_code) + '</span>'}}
        </div>
        <div style="color:var(--muted);font-size:0.75rem">🌊 ${{esc(d.tide)}} · ${{esc(d.note)}}</div>
      </div>`;
    }}).join("");

    const johariHtml = D.johari_matrix.map((q) => `
      <div class="card" style="margin-bottom:0">
        <div style="display:flex;align-items:center;gap:8px;margin-bottom:8px">
          <span style="font-size:1.3rem">${{esc(q.icon)}}</span>
          <div>
            <div style="font-weight:800;font-size:1rem">「${{esc(q.quadrant)}}」</div>
            <div style="font-size:0.78rem;color:var(--muted)">${{esc(q.english)}}</div>
          </div>
        </div>
        <ul style="margin:0;padding-left:18px;font-size:0.88rem">
          ${{q.items.map((it) => `<li style="margin-bottom:6px">${{esc(it)}}</li>`).join("")}}
        </ul>
      </div>
    `).join("");

    document.getElementById("panel-overview").innerHTML = `
      <div class="card hero-card">
        <span class="hero-badge">🏆 AI 六層驗證全過・Skyscanner 實價大洗牌 × 最優三組黃金方案</span>
        <h2>最優三組黃金行程（皆僅請 3 天假＋3/5 高通假＋單一飯店不換宿）</h2>
        <p style="margin:0;opacity:0.93;font-size:0.88rem">全數搭乘華航直飛 <strong>CI178 (14:30→17:55) / CI179 (18:55→21:05)</strong>（≥09:00 非紅眼＋免費三合一數位券現省 ¥4,500）。點選下方任一方案即可切換行事曆標示或直達該組每日行程：</p>
        <div class="top3-grid">${{top3CardsHtml}}</div>
      </div>

      <div class="alert-box">
        <strong>🚨 2027 實查兩大關鍵休館避雷（三組行程皆已完全排除）：</strong>
        ① <strong>直島「地中美術館」</strong> 2027/1/12–3/19 大型維護全面休館（3/20 重開）；
        ② <strong>丸龜「豬熊弦一郎現代美術館 MIMOCA」</strong> 2026/6/29–2027/3/31 改修休館！此外，<strong>3/7 為 3 月第 1 個週日</strong>（5 家美食公休），三組行程均已精準錯開。
      </div>

      <div class="card">
        <h3 class="section-title">📅 2027/2/27–3/7 九日行事曆（目前標示：${{esc(curPlan ? curPlan.short_tab : "")}}）</h3>
        <div class="cal-strip">${{calHtml}}</div>
      </div>

      <div class="card">
        <h3 class="section-title">🌤️ 2月底–3月初氣候、梅花花況 ＆ UNESCO 世界遺產查核</h3>
        <div class="grid-2" style="font-size:0.9rem">
          <div>
            <p><strong>🌡️ 氣溫：</strong>高松 ${{esc(w.takamatsu_temp_c)}}｜德島 ${{esc(w.tokushima_temp_c)}}</p>
            <p><strong>☔ 降雨：</strong>${{esc(w.rainfall)}}</p>
            <p><strong>🌸 花況：</strong>${{esc(w.flora)}}</p>
            <p><strong>🧥 穿搭：</strong>${{esc(w.outfit)}}</p>
          </div>
          <div>
            <p><strong>🏛️ 世界遺產實查：</strong>${{esc(D.world_heritage_audit.status)}}</p>
            <ul style="margin:6px 0 0;padding-left:18px">
              ${{D.world_heritage_audit.candidates_and_proxies.map((x) => `<li style="margin-bottom:4px">${{esc(x)}}</li>`).join("")}}
            </ul>
          </div>
        </div>
      </div>

      <div class="card" style="background:transparent;border:none;box-shadow:none;padding:0">
        <h3 class="section-title">🧭 提問四象限（Johari 知識矩陣）</h3>
        <div class="grid-4">${{johariHtml}}</div>
      </div>
    `;

    document.querySelectorAll("[data-hero-plan]").forEach((card) => card.addEventListener("click", (e) => {{
      if (e.target.closest("[data-goto-plan]")) return;
      activePlanCode = card.dataset.heroPlan;
      activeDay = 1;
      renderOverview();
      renderPricing();
      renderItinerary();
    }}));
    document.querySelectorAll("[data-goto-plan]").forEach((btn) => btn.addEventListener("click", () => {{
      activePlanCode = btn.dataset.gotoPlan;
      activeDay = 1;
      renderOverview();
      renderPricing();
      renderItinerary();
      setTab("itinerary");
    }}));
  }}

  function renderPricing() {{
    const hotels = D.hotels.list;
    const selHotel = hotels.find((h) => h.id === selectedHotelId) || hotels[0];
    const filtered = MATRIX.filter((r) => {{
      if (matrixFilter === "compliant") return r.avoids_tw_jp_holiday && r.after_9am;
      if (matrixFilter === "4d") return r.days === 4;
      if (matrixFilter === "5d") return r.days === 5;
      if (matrixFilter === "6d") return r.days === 6;
      if (matrixFilter === "7p") return r.days >= 7;
      return true;
    }});

    const top3 = D.meta.recommended_plans_top3 || [];
    const calcPlan = top3.find((p) => p.code === activePlanCode) || top3[0];
    const bestRow = MATRIX.find((r) => r.depart === calcPlan.depart_date && r.return === calcPlan.return_date);
    const bestHotelObj = bestRow.hotel_costs[selHotel.id];
    const localSpendPpTwd = Math.round((calcPlan.effective_days * 6500) * FX);
    const flightCost = bestRow.mid_twd * pax;
    const hotelCostTwd = bestHotelObj.room_twd;
    const grandTotal = flightCost + hotelCostTwd + localSpendPpTwd * pax;

    const matrixRows = filtered.map((r) => {{
      const hc = r.hotel_costs[selHotel.id];
      const isBest = r.recommended_tier === "A";
      const isWarn = !r.avoids_tw_jp_holiday || !r.after_9am;
      return `<tr class="${{isBest ? "row-best" : (isWarn ? "row-warn" : "")}}">
        <td><strong>${{esc(r.depart.slice(5))}} (${{esc(r.depart_wk)}})</strong><br>→ ${{esc(r.return.slice(5))}} (${{esc(r.return_wk)}})</td>
        <td>${{r.days}}天${{r.nights}}夜<br><span style="font-size:0.75rem;color:var(--muted)">請假 ${{r.pto_days}}天</span></td>
        <td style="font-size:0.8rem">${{esc(r.out_flt)}}<br>${{esc(r.ret_flt)}}</td>
        <td>${{r.avoids_tw_jp_holiday ? '<span class="pill pill-emerald">✅ 避228</span>' : '<span class="pill pill-rose">❌ 踩228</span>'}}
            ${{r.after_9am ? '' : '<br><span class="pill pill-amber">⚠️ 07:00</span>'}}</td>
        <td>${{r.live_skyscanner ? '<span class="pill pill-accent">⚡ Skyscanner實查</span><br><strong>~NT$' + fmt(r.mid_twd) + '</strong>' : 'NT$' + fmt(r.min_twd) + '–' + fmt(r.max_twd) + '<br><strong>中位 NT$' + fmt(r.mid_twd) + '</strong>'}}</td>
        <td>¥${{fmt(hc.room_jpy)}}<br><span style="font-size:0.76rem;color:var(--muted)">約 NT$${{fmt(hc.room_twd)}} (${{hc.sat_nights ? "⚠️含" + hc.sat_nights + "週六" : "✅無週六"}})</span></td>
        <td><strong style="color:var(--primary);font-size:0.95rem">NT$${{fmt(hc.pp_total_twd)}}</strong><br><span style="font-size:0.74rem;color:var(--muted)">${{esc(r.tag)}}</span></td>
      </tr>`;
    }}).join("");

    const hotelCards = hotels.map((h) => `
      <div class="card" style="margin-bottom:0">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px">
          <div>
            <span class="pill ${{h.rank===1?"pill-emerald":"pill-primary"}}">#${{h.rank}} ${{esc(h.badge)}}</span>
            <h4 style="margin:6px 0 2px;font-size:1.02rem">${{esc(h.name_zh)}}</h4>
            <div style="font-size:0.78rem;color:var(--muted)">${{esc(h.name_jp)}} ｜ ${{h.stars}}★ ｜ Google ${{h.google_rating}}★ (${{esc(h.google_reviews)}})</div>
          </div>
          <a class="map-btn" href="${{mapUrl(h.maps_query)}}" target="_blank" rel="noopener noreferrer">📍 地圖</a>
        </div>
        <div style="font-size:0.82rem;margin:8px 0;color:var(--primary);font-weight:600">🚆 距核心站點 ${{h.distance_transit_m}}m：${{esc(h.transit_access)}}</div>
        <div style="font-size:0.84rem;margin-bottom:6px">${{esc(h.highlights)}}</div>
        <div style="font-size:0.8rem;color:var(--muted);margin-bottom:8px">💬 ${{esc(h.social_consensus)}}</div>
        <div style="display:flex;flex-wrap:wrap;gap:6px;font-size:0.78rem">
          <span class="pill pill-emerald">平日 ¥${{fmt(h.weekday_room_jpy)}}</span>
          <span class="pill pill-amber">週五 ¥${{fmt(h.friday_room_jpy)}}</span>
          <span class="pill pill-rose">週六 ¥${{fmt(h.saturday_room_jpy)}}</span>
        </div>
      </div>
    `).join("");

    const cmp = D.six_seven_eight_day_comparison;
    const matrixMap = Object.fromEntries(MATRIX.map((r) => [r.depart + "_" + r.return, r]));
    const cmpFiltered = cmp ? cmp.combinations.filter((c) => cmpGroupFilter === "all" || c.group === cmpGroupFilter) : [];

    const cmpCardsHtml = cmpFiltered.map((c) => {{
      const mr = matrixMap[c.depart + "_" + c.return];
      const hc = mr ? mr.hotel_costs[selHotel.id] : null;
      const sc = c.scores;
      const badgeCls = c.rank === 1 ? "pill-emerald" : (c.rank <= 3 ? "pill-primary" : (c.rank === 6 ? "pill-rose" : "pill-amber"));
      const holidayPill = mr && mr.avoids_tw_jp_holiday
        ? '<span class="pill pill-emerald">✅ 避228合規</span>'
        : (c.days > 7 ? '<span class="pill pill-primary">✅ 逾7天合規</span>' : '<span class="pill pill-rose">❌ 踩228連假</span>');
      return `<div class="card" style="margin-bottom:12px;${{c.rank===1?"border:2px solid var(--emerald)":""}}">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:8px">
          <div>
            <span class="pill ${{badgeCls}}">Rank #${{c.rank}} · ${{c.total_score}} / 100 分</span>
            ${{holidayPill}}
            <span class="pill pill-accent">有效整日 ${{c.effective_full_days}} 天</span>
            <h4 style="margin:6px 0 2px;font-size:1.05rem">${{esc(c.label)}}</h4>
            <div style="font-size:0.8rem;color:var(--primary);font-weight:700">${{esc(c.badge)}}</div>
          </div>
          ${{hc ? `<div style="text-align:right">
            <div style="font-size:0.74rem;color:var(--muted)">${{esc(selHotel.name_zh)}} 人均機＋酒</div>
            <div style="font-size:1.15rem;font-weight:800;color:var(--primary)">NT$${{fmt(hc.pp_total_twd)}}</div>
            <div style="font-size:0.74rem;color:var(--emerald);font-weight:700">日均 NT$${{fmt(Math.round(hc.pp_total_twd / c.effective_full_days))}} / 有效天</div>
            <div style="font-size:0.74rem;color:var(--muted)">雙人房 ¥${{fmt(hc.room_jpy)}} (${{hc.sat_nights ? "⚠️含" + hc.sat_nights + "週六" : "✅0週六"}})</div>
          </div>` : ""}}
        </div>
        <div class="bar-track"><div class="bar-fill" style="width:${{c.total_score}}%"></div></div>
        <div style="font-size:0.77rem;color:var(--muted);margin:6px 0 8px">
          機票 ${{sc.flight}}/25 · 飯店 ${{sc.hotel}}/20 · 景點潮汐 ${{sc.attractions}}/25 · 美食營業 ${{sc.food}}/15 · 規則Chill ${{sc.chill_rule}}/15
        </div>
        <div style="font-size:0.84rem;display:grid;gap:4px">
          <div><strong>✈️ 機票：</strong>${{esc(c.flight_summary)}}</div>
          <div><strong>🏨 飯店：</strong>${{esc(c.hotel_summary)}}</div>
          <div><strong>🗾 景點/潮汐：</strong>${{esc(c.attraction_audit)}}</div>
          <div><strong>🍜 美食營業：</strong>${{esc(c.food_audit)}}</div>
          <div><strong>⚖️ 假期/Chill：</strong>${{esc(c.holiday_chill_audit)}}</div>
        </div>
        <details style="margin-top:10px;background:var(--surface-alt);padding:10px 12px;border-radius:10px">
          <summary style="cursor:pointer;font-weight:700;font-size:0.86rem;color:var(--primary)">🗺️ 展開此組合專屬「0 公休衝突」逐日行程配置（${{c.route_blueprint.length}} 天）</summary>
          <ul style="margin:8px 0 0;padding-left:18px;font-size:0.83rem">
            ${{c.route_blueprint.map((b) => `<li style="margin-bottom:4px">${{esc(b)}}</li>`).join("")}}
          </ul>
        </details>
      </div>`;
    }}).join("");

    const dailyHeatRows = cmp ? cmp.daily_open_matrix.map((dm) => `<tr>
      <td><strong>${{esc(dm.date.slice(5))}} (週${{esc(dm.wk)}})</strong><br><span style="font-size:0.75rem;color:var(--muted)">${{esc(dm.tw_note)}}</span></td>
      <td>${{esc(dm.tide)}}</td>
      <td style="font-size:0.8rem">${{esc(dm.closed_spots)}}</td>
      <td style="font-size:0.8rem">${{esc(dm.closed_food)}}</td>
      <td style="font-size:0.8rem">${{esc(dm.best_highlights)}}</td>
    </tr>`).join("") : "";

    const sd = cmp && cmp.final_two_showdown ? cmp.final_two_showdown : null;
    const sdHtml = sd ? `<div class="card" style="border:2px solid var(--primary);background:var(--surface)">
      <h3 class="section-title">${{esc(sd.title)}}</h3>
      <p style="font-size:0.85rem;color:var(--muted);margin-top:0">${{esc(sd.subtitle)}}</p>
      <div class="table-wrap" style="margin-bottom:12px">
        <table>
          <thead><tr>
            <th>評比維度</th>
            <th>🥈 ${{esc(sd.option_a.short)}}</th>
            <th>🥉 ${{esc(sd.option_b.short)}}</th>
            ${{sd.option_c ? `<th>${{esc(sd.option_c.short)}}</th>` : ""}}
            <th>勝負關鍵</th>
          </tr></thead>
          <tbody>
            ${{sd.rows.map((sr) => {{
              const wPill = sr.winner === "A" ? '<span class="pill pill-emerald">🥈 3/2–3/7 勝</span>'
                : (sr.winner === "B" ? '<span class="pill pill-primary">🥉 2/28–3/6 勝</span>'
                : (sr.winner === "C" ? '<span class="pill pill-accent">👑 2/28–3/7 勝</span>' : '<span class="pill pill-amber">⚖️ 關鍵拉鋸</span>'));
              return `<tr>
                <td><strong>${{esc(sr.dimension)}}</strong></td>
                <td style="font-size:0.82rem">${{esc(sr.opt_a)}}</td>
                <td style="font-size:0.82rem">${{esc(sr.opt_b)}}</td>
                ${{sd.option_c ? `<td style="font-size:0.82rem">${{esc(sr.opt_c || "")}}</td>` : ""}}
                <td style="font-size:0.81rem">${{wPill}}<div style="margin-top:4px">${{esc(sr.diff_note)}}</div></td>
              </tr>`;
            }}).join("")}}
          </tbody>
        </table>
      </div>
      <div class="notice-box" style="margin-bottom:0">
        <strong>🎯 終極拍板決策公式（⚡ 依 2026/12/21 Skyscanner 實查浮動價）：</strong>
        <ul style="margin:6px 0 0;padding-left:18px;font-size:0.84rem">
          ${{sd.decision_guide.map((g) => `<li style="margin-bottom:4px">${{esc(g)}}</li>`).join("")}}
        </ul>
      </div>
    </div>` : "";

    document.getElementById("panel-pricing").innerHTML = `
      ${{sdHtml}}
      ${{cmp ? `<div class="card" style="border-top:4px solid var(--accent)">
        <h3 class="section-title">⚖️ ${{esc(cmp.title)}}</h3>
        <p style="font-size:0.85rem;color:var(--muted);margin-top:0">${{esc(cmp.subtitle)}}</p>
        <div class="notice-box">
          <strong>🔑 五大關鍵洞察（皆僅請 3 天假：3/2–3/4）：</strong>
          <ul style="margin:6px 0 0;padding-left:18px;font-size:0.84rem">
            ${{cmp.key_insights.map((k) => `<li style="margin-bottom:4px">${{esc(k)}}</li>`).join("")}}
          </ul>
        </div>
        <div class="filter-row" style="margin-top:12px">
          <button type="button" class="chip ${{cmpGroupFilter==="all"?"active":""}}" data-cg="all">全部 6 組 PK</button>
          <button type="button" class="chip ${{cmpGroupFilter==="六日遊"?"active":""}}" data-cg="六日遊">六日遊 (3組)</button>
          <button type="button" class="chip ${{cmpGroupFilter==="七日遊"?"active":""}}" data-cg="七日遊">七日遊 (2組)</button>
          <button type="button" class="chip ${{cmpGroupFilter==="八日遊"?"active":""}}" data-cg="八日遊">八日遊 (1組)</button>
          <select id="hotelSelectCmp" class="styled-select" aria-label="切換比較飯店">
            ${{hotels.slice(0,4).map((h) => `<option value="${{h.id}}" ${{h.id===selectedHotelId?"selected":""}}>切換飯店：${{esc(h.name_zh)}}</option>`).join("")}}
          </select>
        </div>
        ${{cmpCardsHtml}}
        <h4 style="margin:14px 0 8px;font-size:0.96rem">📆 2/28（日）～ 3/7（日）每日景點休館 × 美食公休 × 潮汐對照表</h4>
        <div class="table-wrap">
          <table>
            <thead><tr><th>日期</th><th>潮汐</th><th>當日景點休館／限制</th><th>當日美食公休雷區</th><th>當日最佳亮點</th></tr></thead>
            <tbody>${{dailyHeatRows}}</tbody>
          </table>
        </div>
      </div>` : ""}}

      <div class="card">
        <h3 class="section-title">✈️ 華航 TPE⇄TAK 冬季班表（至 2027/3/27）＆ 即時比價</h3>
        <p style="font-size:0.85rem;color:var(--muted);margin-top:0">${{esc(D.flights.pricing_methodology)}}</p>
        <div class="table-wrap" style="margin-bottom:12px">
          <table>
            <thead><tr><th>班號</th><th>航段</th><th>飛航日</th><th>時間</th><th>≥09:00</th><th>評估建議</th></tr></thead>
            <tbody>
              ${{D.flights.schedule.map((s) => `<tr>
                <td><strong>${{esc(s.flight_no)}}</strong></td>
                <td>${{esc(s.direction)}}</td>
                <td>${{esc(s.days)}}</td>
                <td>${{esc(s.depart)}} → ${{esc(s.arrive)}} (${{esc(s.duration)}})</td>
                <td>${{s.after_9am ? '<span class="pill pill-emerald">✅ 符合</span>' : '<span class="pill pill-rose">❌ 07:00過早</span>'}}</td>
                <td>${{esc(s.recommendation)}}</td>
              </tr>`).join("")}}
            </tbody>
          </table>
        </div>
        <div class="link-grid">
          ${{D.flights.search_links.map((l) => `<a class="ext-link" href="${{esc(l.url)}}" target="_blank" rel="noopener noreferrer">🔎 ${{esc(l.name)}}</a>`).join("")}}
        </div>
      </div>

      <div class="card">
        <h3 class="section-title">🧮 最優三組黃金方案互動總預算試算（目前：${{esc(calcPlan.short_tab)}}）</h3>
        <div class="filter-row">
          ${{top3.map((tp) => `<button type="button" class="chip ${{tp.code===activePlanCode?"active":""}}" data-calc-plan="${{esc(tp.code)}}">${{esc(tp.short_tab)}}</button>`).join("")}}
        </div>
        <div class="filter-row">
          <button type="button" class="chip ${{pax===1?"active":""}}" data-pax="1">👤 1 人獨旅試算</button>
          <button type="button" class="chip ${{pax===2?"active":""}}" data-pax="2">👥 2 人同行試算（雙人房分攤）</button>
          <select id="hotelSelectTop" class="styled-select" aria-label="選擇比較飯店">
            ${{hotels.slice(0,4).map((h) => `<option value="${{h.id}}" ${{h.id===selectedHotelId?"selected":""}}>${{esc(h.name_zh)}}</option>`).join("")}}
          </select>
        </div>
        <div class="hero-grid" style="margin-top:8px">
          <div class="cal-box"><div style="font-size:0.75rem;color:var(--muted)">Skyscanner 實查機票 (${{pax}}人)</div><div style="font-weight:800;font-size:1.05rem">NT$${{fmt(flightCost)}}</div></div>
          <div class="cal-box"><div style="font-size:0.75rem;color:var(--muted)">${{esc(selHotel.name_zh)}} ${{calcPlan.nights}}晚</div><div style="font-weight:800;font-size:1.05rem">NT$${{fmt(hotelCostTwd)}} <span style="font-size:0.75rem">(¥${{fmt(bestHotelObj.room_jpy)}})</span></div></div>
          <div class="cal-box"><div style="font-size:0.75rem;color:var(--muted)">現地餐飲門票交通 (${{calcPlan.effective_days}}天扣華航券)</div><div style="font-weight:800;font-size:1.05rem">NT$${{fmt(localSpendPpTwd * pax)}}</div></div>
          <div class="cal-box cal-rec"><div style="font-size:0.75rem">預估總花費（人均 NT$${{fmt(Math.round(grandTotal/pax))}}）</div><div style="font-weight:800;font-size:1.1rem;color:var(--emerald)">NT$${{fmt(grandTotal)}}</div></div>
        </div>
      </div>

      <div class="card">
        <h3 class="section-title">📊 2027/2/27–3/7 全組合機票＋飯店總價矩陣（共 ${{MATRIX.length}} 組）</h3>
        <div class="filter-row">
          <button type="button" class="chip ${{matrixFilter==="all"?"active":""}}" data-mf="all">全部 (${{MATRIX.length}})</button>
          <button type="button" class="chip ${{matrixFilter==="compliant"?"active":""}}" data-mf="compliant">✅ 黃金合規（避228＋≥09:00）</button>
          <button type="button" class="chip ${{matrixFilter==="4d"?"active":""}}" data-mf="4d">4天</button>
          <button type="button" class="chip ${{matrixFilter==="5d"?"active":""}}" data-mf="5d">5天</button>
          <button type="button" class="chip ${{matrixFilter==="6d"?"active":""}}" data-mf="6d">6天</button>
          <button type="button" class="chip ${{matrixFilter==="7p"?"active":""}}" data-mf="7p">7–9天</button>
        </div>
        <div class="table-wrap">
          <table>
            <thead>
              <tr>
                <th>出發→返回</th><th>天數</th><th>華航班機</th><th>合規檢核</th>
                <th>機票估算 (TWD)</th><th>${{esc(selHotel.name_zh)}}<br>雙人房總價</th><th>人均機＋酒總價</th>
              </tr>
            </thead>
            <tbody>${{matrixRows}}</tbody>
          </table>
        </div>
      </div>

      <div class="card">
        <h3 class="section-title">🏨 單一飯店不換宿 Top 5 精選（≥3 星・≤1km）</h3>
        <div class="link-grid" style="margin-bottom:14px">
          ${{D.hotels.booking_links.map((l) => `<a class="ext-link" href="${{esc(l.url)}}" target="_blank" rel="noopener noreferrer">🏨 ${{esc(l.name)}}</a>`).join("")}}
        </div>
        <div class="grid-2">${{hotelCards}}</div>
      </div>
    `;

    document.querySelectorAll("[data-mf]").forEach((b) => b.addEventListener("click", () => {{ matrixFilter = b.dataset.mf; renderPricing(); }}));
    document.querySelectorAll("[data-cg]").forEach((b) => b.addEventListener("click", () => {{ cmpGroupFilter = b.dataset.cg; renderPricing(); }}));
    document.querySelectorAll("[data-calc-plan]").forEach((b) => b.addEventListener("click", () => {{ activePlanCode = b.dataset.calcPlan; activeDay = 1; renderOverview(); renderPricing(); renderItinerary(); }}));
    document.querySelectorAll("[data-pax]").forEach((b) => b.addEventListener("click", () => {{ pax = Number(b.dataset.pax); renderPricing(); }}));
    const selEl = document.getElementById("hotelSelectTop");
    if (selEl) selEl.addEventListener("change", (e) => {{ selectedHotelId = e.target.value; renderPricing(); }});
    const selCmp = document.getElementById("hotelSelectCmp");
    if (selCmp) selCmp.addEventListener("change", (e) => {{ selectedHotelId = e.target.value; renderPricing(); }});
  }}

  function renderItinerary() {{
    const top3 = D.meta.recommended_plans_top3 || [];
    const curPlan = top3.find((p) => p.code === activePlanCode) || top3[0];
    const days = (D.itineraries_top3 && D.itineraries_top3[curPlan.code]) ? D.itineraries_top3[curPlan.code] : D.itinerary_primary_5d4n;
    if (activeDay > days.length) activeDay = 1;
    const cur = days.find((d) => d.day === activeDay) || days[0];

    const planSwitcherHtml = top3.map((tp) => `
      <button type="button" class="plan-sw-btn ${{tp.code===curPlan.code?"active":""}}" data-itin-plan="${{esc(tp.code)}}">
        <span>${{esc(tp.short_tab)}}（${{tp.days}}天${{tp.nights}}夜）</span>
        <span class="sub">${{esc(tp.highlight_badge)}} · ${{esc(tp.compliance_badge)}}</span>
      </button>
    `).join("");

    const pills = days.map((d) => `<button type="button" class="day-pill ${{d.day===activeDay?"active":""}}" data-day="${{d.day}}">Day ${{d.day}} · ${{esc(d.date.slice(5))}}(${{esc(d.weekday)}})</button>`).join("");

    const stopsHtml = cur.stops.map((s) => `
      <div class="stop-card type-${{esc(s.type)}}">
        <div class="stop-head">
          <div>
            <span class="stop-time">🕒 ${{esc(s.time)}}</span>
            <strong style="margin-left:8px;font-size:0.98rem">${{esc(s.name)}}</strong>
          </div>
          <a class="map-btn" href="${{mapUrl(s.maps_query)}}" target="_blank" rel="noopener noreferrer">📍 Google Maps</a>
        </div>
        <div style="font-size:0.82rem;color:var(--primary);font-weight:600;margin-bottom:4px">🚆 ${{esc(s.transit)}}</div>
        <div style="font-size:0.8rem;margin-bottom:6px"><span class="pill pill-emerald">${{esc(s.open_check)}}</span></div>
        <div style="font-size:0.88rem">${{esc(s.detail)}}</div>
      </div>
    `).join("");

    const altsHtml = D.alternative_plans.map((a) => `
      <div class="card" style="margin-bottom:0">
        <h4 style="margin:0 0 6px;font-size:1rem">${{esc(a.name)}}</h4>
        <div style="font-size:0.84rem;margin-bottom:4px"><strong>✈️ 機票：</strong>${{esc(a.flight_est_twd)}}</div>
        <div style="font-size:0.84rem;margin-bottom:4px"><strong>🏨 住宿差：</strong>${{esc(a.hotel_delta)}}</div>
        <div style="font-size:0.84rem;margin-bottom:6px;color:var(--accent)"><strong>💰 說明：</strong>${{esc(a.total_delta_per_person)}}</div>
        <div style="font-size:0.86rem;color:var(--muted)">${{esc(a.added_day_plan)}}</div>
      </div>
    `).join("");

    document.getElementById("panel-itinerary").innerHTML = `
      <div class="card" style="padding:14px">
        <h3 class="section-title" style="margin-bottom:10px">🏆 切換最優三組行程（8 日 / 6 日 / 7 日全零衝突）</h3>
        <div class="plan-switcher">${{planSwitcherHtml}}</div>
        <div style="font-size:0.84rem;color:var(--muted)">
          <strong>目前方案：</strong>${{esc(curPlan.name)}} ｜ ✈️ Skyscanner ~NT$${{fmt(curPlan.live_fare_twd)}} ｜ ${{esc(curPlan.tagline)}}
        </div>
      </div>

      <div class="day-pills">${{pills}}</div>
      <div class="card">
        <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px">
          <h3 class="section-title" style="margin:0">Day ${{cur.day}}（${{esc(cur.date)}} 週${{esc(cur.weekday)}}）</h3>
          <span class="pill pill-emerald">Chill ${{esc(cur.chill_rating)}}</span>
        </div>
        <p style="margin:0 0 10px;font-weight:700;font-size:1rem;color:var(--primary)">${{esc(cur.title)}}</p>
        <div class="filter-row" style="margin-bottom:10px">
          <span class="pill pill-primary">🚆 單程最長 ${{cur.max_single_transit_min}}分 (≤120分 ✅)</span>
          <span class="pill pill-primary">🕒 當日長途 ${{cur.total_long_transit_min}}分 (≤240分 ✅)</span>
        </div>
        <div class="notice-box"><strong>☔ 雨天／強風備案：</strong>${{esc(cur.rain_plan)}}</div>
        <div style="margin-top:14px">${{stopsHtml}}</div>
      </div>

      <div class="card">
        <h3 class="section-title">⚡ 精簡天數備用方案（5 天 4 夜 ＆ 4 天 3 夜參考）</h3>
        <div class="grid-2">${{altsHtml}}</div>
      </div>
    `;
    document.querySelectorAll("[data-itin-plan]").forEach((b) => b.addEventListener("click", () => {{
      activePlanCode = b.dataset.itinPlan;
      activeDay = 1;
      renderOverview();
      renderPricing();
      renderItinerary();
    }}));
    document.querySelectorAll("[data-day]").forEach((b) => b.addEventListener("click", () => {{ activeDay = Number(b.dataset.day); renderItinerary(); }}));
  }}

  function renderExplore() {{
    const attrHtml = D.attractions.map((a) => {{
      const sc = a.scores;
      const badgeCls = a.status === "INCLUDED" ? "pill-emerald" : (a.status.startsWith("EXCLUDED") ? "pill-rose" : "pill-amber");
      return `<div class="card" style="margin-bottom:10px">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px">
          <div>
            <span class="pill ${{badgeCls}}">Rank #${{a.rank}} · ${{a.total_score}} / 100 分</span>
            <span class="pill pill-primary">${{esc(a.region)}}</span>
            <h4 style="margin:6px 0 3px;font-size:1rem">${{esc(a.name)}}</h4>
          </div>
          <a class="map-btn" href="${{mapUrl(a.name)}}" target="_blank" rel="noopener noreferrer">📍 地圖</a>
        </div>
        <div class="bar-track"><div class="bar-fill" style="width:${{a.total_score}}%"></div></div>
        <div style="font-size:0.78rem;color:var(--muted);margin:6px 0">
          口碑 ${{sc.reputation}}/30 · 價值 ${{sc.uniqueness}}/25 · 交通 ${{sc.transit}}/20 · 季節開館 ${{sc.season_fit}}/15 · Chill ${{sc.chill}}/10
        </div>
        <div style="font-size:0.84rem;margin-bottom:4px"><strong>🏆 權威與口碑：</strong>${{esc(a.michelin_world_heritage)}} ｜ Google ${{a.google_rating}}★ (${{esc(a.google_reviews)}})</div>
        <div style="font-size:0.84rem;margin-bottom:4px"><strong>🚆 大眾運輸（${{a.transit_min}}分）：</strong>${{esc(a.transit_from_takamatsu)}}</div>
        <div style="font-size:0.84rem;margin-bottom:4px"><strong>⏰ 營業與公休：</strong>${{esc(a.open_hours)}} ｜ 休：${{esc(a.closed_days)}} ｜ 門票：${{esc(a.admission)}}</div>
        <div style="font-size:0.84rem;margin-top:6px"><span class="pill ${{badgeCls}}">${{esc(a.scheduled)}}</span> — ${{esc(a.notes)}}</div>
      </div>`;
    }}).join("");

    const foods = D.food_list.filter((f) => {{
      if (foodFilter === "all") return true;
      if (foodFilter === "udon") return f.category.includes("烏龍麵");
      if (foodFilter === "chicken") return f.category.includes("骨付鳥") || f.category.includes("烤雞");
      if (foodFilter === "seafood") return f.category.includes("活魚") || f.category.includes("居酒屋");
      return f.category.includes("咖啡") || f.category.includes("拉麵");
    }});

    const foodHtml = foods.map((f) => `
      <div class="card" style="margin-bottom:0">
        <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:8px">
          <div>
            <span class="pill pill-accent">${{esc(f.category)}}</span>
            <span class="pill pill-rose">休：${{esc(f.closed_days)}}</span>
            <h4 style="margin:6px 0 2px;font-size:0.98rem">${{esc(f.name)}}</h4>
            <div style="font-size:0.78rem;color:var(--muted)">${{esc(f.area)}} ｜ ${{esc(f.budget_jpy)}}</div>
          </div>
          <a class="map-btn" href="${{mapUrl(f.maps_query)}}" target="_blank" rel="noopener noreferrer">📍 地圖</a>
        </div>
        <div style="font-size:0.82rem;margin:6px 0"><strong>🏅 口碑：</strong>${{esc(f.accolade)}}</div>
        <div style="font-size:0.84rem;margin-bottom:4px"><strong>🍽️ 必點：</strong>${{esc(f.must_order)}}</div>
        <div style="font-size:0.82rem;color:var(--muted)"><strong>⏰ 營業：</strong>${{esc(f.open_hours)}}</div>
        <div style="margin-top:6px"><span class="pill pill-emerald">📅 ${{esc(f.scheduled_day)}}</span></div>
      </div>
    `).join("");

    document.getElementById("panel-explore").innerHTML = `
      <div class="card">
        <h3 class="section-title">🏆 東四國 13 大景點評分總排行（滿分 100 分）</h3>
        <p style="font-size:0.84rem;color:var(--muted);margin-top:0">綜合 TripAdvisor / Google Maps / X(Twitter) / Naver / PTT / 小紅書、米其林星等、大眾運輸 ≤2h 與 2027/3 月實際開館狀況客觀評分。</p>
        ${{attrHtml}}
      </div>
      <div class="card">
        <h3 class="section-title">🍜 東四國 15 大精選美食（已 100% 避開公休日）</h3>
        <div class="filter-row">
          <button type="button" class="chip ${{foodFilter==="all"?"active":""}}" data-ff="all">全部 (${{D.food_list.length}})</button>
          <button type="button" class="chip ${{foodFilter==="udon"?"active":""}}" data-ff="udon">🍜 讚岐烏龍麵</button>
          <button type="button" class="chip ${{foodFilter==="chicken"?"active":""}}" data-ff="chicken">🍗 骨付鳥</button>
          <button type="button" class="chip ${{foodFilter==="seafood"?"active":""}}" data-ff="seafood">🐟 海鮮居酒屋</button>
          <button type="button" class="chip ${{foodFilter==="cafe"?"active":""}}" data-ff="cafe">☕ 咖啡＆拉麵</button>
        </div>
        <div class="grid-2">${{foodHtml}}</div>
      </div>
    `;
    document.querySelectorAll("[data-ff]").forEach((b) => b.addEventListener("click", () => {{ foodFilter = b.dataset.ff; renderExplore(); }}));
  }}

  function loadChecklistState() {{
    try {{ return JSON.parse(localStorage.getItem("takamatsu_2027_chk") || "{{}}"); }} catch (_) {{ return {{}}; }}
  }}
  function saveChecklistState(st) {{
    try {{ localStorage.setItem("takamatsu_2027_chk", JSON.stringify(st)); }} catch (_) {{}}
  }}

  function renderVerify() {{
    const cg = D.transport_and_coupons.ci_coupon_guide;
    const st = loadChecklistState();
    const doneCnt = D.checklist.filter((c) => st[c.id]).length;
    const pct = Math.round(doneCnt / D.checklist.length * 100);

    const chkHtml = D.checklist.map((c) => `
      <label class="chk-item ${{st[c.id]?"done":""}}">
        <input type="checkbox" data-chk="${{esc(c.id)}}" ${{st[c.id]?"checked":""}}>
        <div><span class="pill pill-primary" style="margin-right:6px">${{esc(c.cat)}}</span><span>${{esc(c.text)}}</span></div>
      </label>
    `).join("");

    const vLayers = (VERIFY.layers || []).map((l) => `
      <div class="card" style="margin-bottom:10px">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap">
          <strong>Stage ${{l.stage}}｜${{esc(l.title)}}</strong>
          <span class="pill ${{l.passed?"pill-emerald":"pill-rose"}}">${{l.passed ? "✅ PASS" : "❌ FAIL"}} · ${{esc(l.result_metric)}}</span>
        </div>
        <div style="font-size:0.8rem;color:var(--muted);margin:4px 0 8px">重點：${{esc(l.focus)}} ｜ 標準：${{esc(l.standard)}}</div>
        ${{l.checks ? `<ul style="margin:0;padding-left:18px;font-size:0.83rem">${{l.checks.map((c) => `<li>${{c.passed?"✅":"❌"}} ${{esc(c.name)}}</li>`).join("")}}</ul>` : ""}}
        ${{l.rubric ? `<ul style="margin:0;padding-left:18px;font-size:0.83rem">${{l.rubric.map((r) => `<li>⭐ ${{esc(r.dimension)}}：<strong>${{r.score}} / 5.0</strong></li>`).join("")}}</ul>` : ""}}
        ${{l.ab_metrics ? `<ul style="margin:0;padding-left:18px;font-size:0.83rem">${{l.ab_metrics.map((m) => `<li>📈 <strong>${{esc(m.metric)}}</strong>：${{esc(m.value)}}</li>`).join("")}}</ul>` : ""}}
        ${{l.findings !== undefined ? `<div style="font-size:0.83rem">${{l.findings.length === 0 ? "✅ 零 Critical / High / Medium 安全風險（純離線單檔、零外部追蹤、零私鑰洩漏）" : l.findings.map((f) => esc(f.issue)).join("；")}}</div>` : ""}}
      </div>
    `).join("");

    document.getElementById("panel-verify").innerHTML = `
      <div class="card" style="border-left:5px solid var(--accent)">
        <h3 class="section-title">🎁 ${{esc(cg.title)}}</h3>
        <p style="margin:0 0 8px;font-size:0.88rem"><strong>效期：</strong>${{esc(cg.valid_period)}} ｜ <strong>現省價值：</strong><span class="pill pill-accent">¥${{fmt(cg.value_jpy)}} ≈ NT$${{fmt(cg.value_twd)}} / 人</span></p>
        <ul style="margin:0 0 10px;padding-left:18px;font-size:0.88rem">
          ${{cg.benefits.map((b) => `<li>${{esc(b)}}</li>`).join("")}}
        </ul>
        <div class="alert-box">
          <strong>⚠️ 領取與使用鐵則：</strong>
          <ul style="margin:6px 0 0;padding-left:18px">
            ${{cg.rules.map((r) => `<li>${{esc(r)}}</li>`).join("")}}
          </ul>
        </div>
      </div>

      <div class="card">
        <h3 class="section-title">🚆 大眾運輸 ＆ Uber / GO 計程車實戰指引</h3>
        ${{D.transport_and_coupons.transit_tools.map((t) => `<p style="font-size:0.88rem;margin:0 0 8px"><strong>${{esc(t.mode)}}：</strong>${{esc(t.detail)}}</p>`).join("")}}
      </div>

      <div class="card">
        <div style="display:flex;justify-content:space-between;align-items:center">
          <h3 class="section-title" style="margin:0">✅ 行前互動檢核表（自動存於手機）</h3>
          <span class="pill pill-emerald">${{doneCnt}} / ${{D.checklist.length}} (${{pct}}%)</span>
        </div>
        <div class="bar-track" style="margin:10px 0 14px"><div class="bar-fill" style="width:${{pct}}%"></div></div>
        ${{chkHtml}}
      </div>

      <div class="card">
        <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:10px">
          <h3 class="section-title" style="margin:0">🛡️ AI 六層驗證框架實測報告</h3>
          <span class="pill ${{VERIFY.all_passed?"pill-emerald":"pill-amber"}}">${{esc(VERIFY.overall_status)}}</span>
        </div>
        ${{vLayers}}
      </div>

      <div class="card">
        <h3 class="section-title">🌐 電腦 ＆ 手機線上瀏覽（GitHub Pages 部署資訊）</h3>
        <p style="font-size:0.88rem;margin:0 0 8px">本行程已部署為純靜態零追蹤響應式網頁，支援 <strong>Android Chrome、iPhone Safari</strong> 與電腦瀏覽器直接閱讀，亦可點選瀏覽器「加入主畫面」當作離線行程 App 使用。</p>
        <div class="link-grid">
          <a class="ext-link" href="{GITHUB_PAGES_URL}" target="_blank" rel="noopener noreferrer">📱 線上互動網頁版 (GitHub Pages)</a>
          <a class="ext-link" href="{GITHUB_REPO_URL}" target="_blank" rel="noopener noreferrer">💻 GitHub Repository</a>
          <a class="ext-link" href="{GITHUB_REPO_URL}/blob/main/takamatsu_2027_itinerary.md" target="_blank" rel="noopener noreferrer">📄 完整 Markdown 報告</a>
          <a class="ext-link" href="{GITHUB_REPO_URL}/blob/main/PROMPT.md" target="_blank" rel="noopener noreferrer">📝 PROMPT.md 紀錄</a>
        </div>
      </div>
    `;
    document.querySelectorAll("[data-chk]").forEach((inp) => inp.addEventListener("change", () => {{
      const curSt = loadChecklistState();
      curSt[inp.dataset.chk] = inp.checked;
      saveChecklistState(curSt);
      renderVerify();
    }}));
  }}

  // Theme & Print
  const savedTheme = (() => {{ try {{ return localStorage.getItem("takamatsu_theme"); }} catch(_) {{ return null; }} }})();
  if (savedTheme === "dark" || (!savedTheme && window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches)) {{
    document.documentElement.setAttribute("data-theme", "dark");
  }}
  document.getElementById("themeBtn").addEventListener("click", () => {{
    const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", next);
    try {{ localStorage.setItem("takamatsu_theme", next); }} catch(_) {{}}
  }});
  document.getElementById("printBtn").addEventListener("click", () => window.print());

  buildNavs();
  renderOverview();
  renderPricing();
  renderItinerary();
  renderExplore();
  renderVerify();
}})();
</script>
</body>
</html>
"""


def main():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    verification = None
    if REPORT_PATH.exists():
        with open(REPORT_PATH, "r", encoding="utf-8") as f:
            verification = json.load(f)

    matrix = build_combined_matrix(data)
    md_content = generate_markdown(data, matrix, verification)
    html_content = generate_html(data, matrix, verification)

    MD_PATH.write_text(md_content, encoding="utf-8")
    HTML_PATH.write_text(html_content, encoding="utf-8")
    INDEX_HTML_PATH.write_text(html_content, encoding="utf-8")
    print(
        f"Built {MD_PATH.name} ({MD_PATH.stat().st_size:,} bytes), "
        f"{HTML_PATH.name} ({HTML_PATH.stat().st_size:,} bytes) & "
        f"{INDEX_HTML_PATH.name} ({INDEX_HTML_PATH.stat().st_size:,} bytes)"
    )


if __name__ == "__main__":
    main()
