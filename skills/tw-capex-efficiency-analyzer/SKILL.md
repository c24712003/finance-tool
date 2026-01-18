---
name: tw-capex-efficiency-analyzer
description: 分析台股財報中的資本支出與毛利率趨勢，識別公司是否進入「收穫期」。
---

# 台股資本支出與獲利轉折分析器

此技能用於解讀公司的固定資產投資與其獲利能力的連動性。

## 使用指令
1. 當用戶詢問公司的「擴產計畫」、「毛利率轉折」或「產能利用率」時，執行此 Skill。
2. 呼叫 `scripts/analyze_capex.py` 並傳入 `stock_id`。

## 分析邏輯
- **投資期 (Investment Phase)**：CapEx 持續上升，但毛利率因折舊增加而暫時受壓。
- **獲利轉折點 (Inflection Point)**：CapEx 開始持平，且營收成長率 > 折舊費用成長率。
- **收穫期 (Harvest Phase)**：毛利率顯著回升，且自由現金流 (FCF) 轉正。
