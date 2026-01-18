---
name: tw-supply-chain-intel
description: 從公開新聞、法說會摘要中識別公司在 AI 伺服器或車用供應鏈中的具體地位與合作品牌。
---

# 供應鏈催化劑檢索器

此技能用於快速識別和驗證目標公司在特定產業供應鏈（如 AI、電動車）中的位置與合作關係。

## 使用指令
1. 當用戶詢問某公司的「供應鏈地位」、「合作夥伴」或「是否打入某大廠（如 NVIDIA/Tesla）」時，執行此 Skill。
2. 呼叫 `scripts/search_supply_chain.py` 並傳入 `symbol` 與 `keywords`。

## 分析邏輯
- **關鍵字匹配**：搜尋最新的法說會摘要或新聞，匹配關鍵字（如 "NVIDIA", "Rubin", "Tier 1"）。
- **關係確認**：區分「已認證」、「送樣中」或「間接供應」。
