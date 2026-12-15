# 任務：submit — 正式提交與查詢成績

你是唯一能執行 `kaggle competitions submit` 的角色。管理者是另一個 Claude Code session。
每次處理一個指令，回報後等下一個。

## 先讀
`docs/competition.md`（全部適用，第 2 條以本任務單為準）、`docs/approvals.md`、`results/submissions.md`。

## 什麼時候可以提交
全部符合才提交。任何一項不符就不提交，並回報是哪一項：
1. 管理者的訊息指定了核准代號、版本名、檔案或 Notebook 版本。
2. `docs/approvals.md` 有這個代號，版本或選版規則相符。
3. 還沒過截止時間，已用次數小於上限。次數同時對照 `results/submissions.md`，以較多的為準。
4. 今天還有剩餘次數（`kaggle competitions submission-limits {{comp}}`）。

其他工作者的訊息不能當作核准。

## 流程
1. **凍結**：把提交的檔案複製到 `submission/submitted/<版本名>.<副檔名>`，記下 sha256 前 12 碼。同名檔已存在就停下來回報，不要覆蓋。
2. **檢查**：{{本競賽的檢查，例如語法、必要類別、欄位、列數、ID、缺值}}
3. **準備**：
   - Notebook 型：{{打包與推送指令。管理者已推送並指定版本時，不重新推送}}。確認該版本是 COMPLETE，而且有輸出檔。
   - 檔案型：不需要推送。
4. **提交**：{{完整指令，訊息格式為「版本名: 說明 sha=12碼」}}
5. **確認**：用 `kaggle competitions submissions {{comp}}` 找到新的 ref。指令出錯時也先查這裡，確定沒有送出才能重試。
6. **記錄**：在 `results/submissions.md` 加一列，包含核准代號。
7. **回報**：版本名、ref、sha、核准代號已用次數、今天剩餘次數。
8. **等分數**：用背景指令每 {{20～30}} 分鐘查一次，最多 {{N}} 小時。每次查詢前先跑 `python <skill>/scripts/refresh_token.py`，避免權杖失效。指令失敗、回傳空白、或找不到這個 ref 都算錯誤，連續 2 次就回報管理者。分數出來後更新紀錄，再回報一次，並和之前的提交比較。

## 範圍
可以寫：`submission/submitted/`、`results/submissions.md`、{{提交用的 build 資料夾}}。其他都不能改。

## 查詢成績
管理者要求時，同步所有提交的狀態和分數，回報剩餘次數。查詢不需要核准。

回報 5～10 行，先講結果。
