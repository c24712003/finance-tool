---
name: tw-peer-valuation-benchmark
description: 將目標股票與其競爭對手進行橫向估值對比，判斷目前股價是否合理或具備補漲潛力。
---

# 同業估值基準工具

此技能用於快速比較目標公司與同行業競爭對手的估值指標（如 P/E, P/B, PEG）。

## 使用指令
1. 當用戶詢問「比較同業」、「估值是否過高」或「比起XX如何」時，執行此 Skill。
2. 呼叫 `scripts/compare_valuation.py` 並傳入 `symbol` 與可選的 `peers` 列表。

## 分析邏輯
- **相對估值**：計算目標公司的 P/E 與同業平均 P/E 的差異。
- **成長性修正**：結合 PEG (P/E divided by Growth Rate) 判斷高本益比是否合理。
