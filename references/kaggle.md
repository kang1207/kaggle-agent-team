# Kaggle 操作

指令依 Kaggle CLI 2.2.4 的說明整理。出現參數錯誤時，用 `kaggle <指令> --help` 確認。
`<comp>` 是競賽網址最後一段，`<user>` 是 Kaggle 帳號。

## 環境檢查

```sh
kaggle --version
kaggle config view      # 看帳號；顯示 Authentication required 就是還沒登入
```

- 登入由使用者自己做：請他們在輸入列打 `! kaggle auth login`。不要要求使用者把 token 貼進對話。
- Windows 先設定 `PYTHONUTF8=1`，避免中文或特殊字元造成錯誤。
- 公司網路出現 SSL 憑證錯誤時，執行 `python <skill>/scripts/make_ca_bundle.py`。它把 certifi 和 Windows 信任的憑證合併到 `~/.kaggle/ca-bundle.pem`。之後設定 `REQUESTS_CA_BUNDLE` 指向它。不要關閉憑證驗證。
- 實際採用的設定寫進 `docs/competition.md`，其他檔案只引用。

### 權杖每 12 小時會失效約 30 分鐘

用 `kaggle auth login` 登入時，存取權杖（CLI 每次查詢用的短期憑證）效期是 12 小時。
kagglesdk 0.1.37 要等到期**滿 30 分鐘**才自動更新。這段空窗內，所有指令都會失敗。

- **症狀**：原本正常的指令突然回 `Permission 'kernels.get' was denied` 或 `Authentication required`。訊息會誤導人去查 slug 或重新登入。
- **預防**：背景查詢每次執行前、提交前，先跑 `python <skill>/scripts/refresh_token.py`。剩不到 60 分鐘才會更新，不會印出權杖。
- **已經失效**：執行同一支工具，立刻恢復，不必等 30 分鐘。
- **沒有用的做法**：`kaggle auth print-access-token` 會產生新權杖，但不存檔，還會把權杖印在畫面上。
- 工具回報沒有登入，或網路正常但更新仍失敗，才請使用者執行 `! kaggle auth login --force`。
- 已送出的提交和執行中的 Notebook 不受影響，只是暫時查不到。

例：權杖 13:17 到期，CLI 到 13:48 才自動更新，中間的查詢全部被拒。

### 背景查詢要分清楚「出錯」和「沒有新資料」

- 指令失敗、回傳空白、或找不到要查的那一筆，都算錯誤，不能當成「還在評分」。
- 連續 2 次錯誤就回報管理者，不要靜默重試。曾有專案因此停擺 5 天沒人發現。

## 讀規則與找情報

```sh
kaggle competitions pages <comp> --content         # 說明、評分、規則
kaggle competitions files <comp>
kaggle competitions download <comp> -p data/
kaggle competitions leaderboard <comp> --show
kaggle kernels list --competition <comp> --sort-by scoreDescending
kaggle kernels list --competition <comp> --sort-by voteCount
kaggle kernels pull <owner>/<slug> -p research/<slug> -m
kaggle competitions topics list <comp>             # 討論區
kaggle competitions topics show <topic_ref>
```

Notebook 很大時，先抽出文字和程式碼，去掉圖片輸出再讀。

要確認並寫進 `docs/competition.md` 的項目：評分公式、公開與私有榜的差別、每日提交次數和重置時間、最終可選幾份、執行時間與網路限制、外部資料和模型規定、得獎授權要求、隊伍上限、報名與合併期限、截止時間。時間同時寫 UTC 和當地時間。

## 額度

```sh
kaggle quota                                  # GPU / TPU 每週額度
kaggle competitions submission-limits <comp>  # 今天剩餘提交次數
```

每次推送 GPU Notebook 前查額度。同一個帳號的所有專案共用額度和同時執行的名額，排隊中的工作也算。預估用量會低於保留量時停下來回報。純 CPU 能做的測試不要開 GPU。

## 雲端執行 Notebook

Notebook 由專案內的打包程式產生，不手動改，這樣每一版都能重建。

```sh
kaggle kernels push -p <build 資料夾>
kaggle kernels status <user>/<slug>
kaggle kernels output <user>/<slug> -p <輸出資料夾>
```

- `kernel-metadata.json` 設 `"is_private": true`。網路和 GPU 設定要符合競賽規則。
- 推送同一個 slug 會產生新版本。每位工作者用自己的 slug 前綴，提交用的 slug 只給 submit 或指定的人。
- 等待時用背景指令查狀態，不要前景 sleep。查詢間隔配合預計時間，例如 30 分鐘的工作不用每分鐘查。
- 失敗時先下載 log 找原因，不要直接重推。
- 正式流程前，先用最小設定（少量資料、短時間）跑一次，確認能完整執行。

## 截止前的時程

Notebook 型競賽從截止時間往回推：

| 步驟 | 時間怎麼估 |
|---|---|
| 正式重跑 | 看過去提交從送出到出分的時間 |
| 核對與核准 | 使用者何時在線上 |
| 試跑 | 看過去的執行時間 |
| 排隊 | 用看過的最長一次，不用平均。高階 GPU 可能排 10 小時以上 |

- 加起來就是最後推送時間。寫進 roadmap。
- 沒有跑完的版本不能提交，所以不能跳過試跑。
- 每日次數重置如果在截止之後，最後一天就沒有新的次數。
- 截止時還在評分的提交會怎麼處理，先查規則。查不到就當作不算。
- CLI 2.2.4 沒有取消執行的指令。要取消，請使用者在網頁上操作。

## 正式提交

只有 submit 角色在核准後執行。先判斷類型：

**Notebook 型（code competition）**：提交的是已跑完的 Notebook 版本，Kaggle 會用隱藏資料重跑。
```sh
kaggle competitions submit <comp> -k <user>/<slug> -v <版本號> -f <輸出檔名> -m "<版本名>: <說明> sha=<12 碼>"
```
提交前確認：該版本是 COMPLETE、輸出檔存在、網路設定符合規則、預估時間離上限還有餘裕。

**檔案型（CSV 等）**：直接上傳答案檔。
```sh
kaggle competitions submit <comp> -f <檔案路徑> -m "<版本名>: <說明> sha=<12 碼>"
```
提交前和 sample submission 比對：欄位名稱和順序、列數、ID 集合、有沒有缺值、數值範圍。

**對戰模擬型（simulation）**：上傳 agent，分數會隨對戰持續變動。看到的第一個分數不是最終分數，要記錄查詢時間。對戰紀錄用 `kaggle competitions episodes`、`replay`、`logs`。

提交後：
```sh
kaggle competitions submissions <comp>
```
指令逾時或出錯時，**先用這個指令確認有沒有送出**，再決定是否重送。否則可能重複用掉次數。

## 截止之後

```sh
kaggle competitions submissions <comp> -v --page-size 100         # 有 privateScore 欄
kaggle competitions leaderboard <comp> --show -v --page-size 200  # 截止後顯示私有榜，用 --page-token 翻頁
kaggle competitions leaderboard <comp> --download -p <資料夾>      # 下載的仍是公開榜，看檔名確認
```

清查違規隊伍後名次可能變動，記錄名次時要寫查詢時間。
