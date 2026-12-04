# 石油與天然氣研究模型（Oil Research · 即時股價與市值）

- **線上總控台（iPhone Safari「分享 → 加入主畫面」即變全螢幕 App）**：<https://gemcodex.github.io/oil-research/>
- **港股回購監察 App & PWA**：<https://gemcodex.github.io/hkex-buyback-monitor/>

---

## 一、線上互動油氣模型直達連結

- **中海油 CNOOC Research v34 (`00883.HK`)**：<https://gemcodex.github.io/oil-research/oil/index.html>
- **六大油企盈利預測引擎 (`00883` · `XOM` · `CVX` · `COP` · `OXY` · `PBR`)**：<https://gemcodex.github.io/oil-research/oil/earnings-lab.html>
- **中國石油油價敏感度模型 (`00857.HK`)**：<https://gemcodex.github.io/oil-research/oil/petrochina/index.html>
- **全球上游油企 Brent $85 估值研究**：<https://gemcodex.github.io/oil-research/oil/brent85.html>
- **Occidental (`OXY`) 頁岩油四季業績與經濟性**：<https://gemcodex.github.io/oil-research/oil/oxy-2025.html>

---

## 二、即時報價與市值更新架構

1. **瀏覽器直連即時行情 (`assets/live-quotes.js`)**：於頁面開啟時即時拉取港股、A股、美股及能源商品期貨（Brent、WTI、Henry Hub）與即時匯率，並每 60–90 秒自動刷新。
2. **A+H 雙重上市市值精算**：針對 `00883` 與 `00857` 同時計算 **A+H 實算總市值** 與 **H股口徑總市值**。
3. **定時快照 (`data/market-snapshot.json`)**：由 GitHub Actions 定時刷新作為離線安全備援。
