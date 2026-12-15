# kaggle-agent-team

Claude Code 的 skill：用多個 Agent 分工打 Kaggle 競賽。流程包含開賽設定、研究公開方案、建立可信的評測、一次一項的改動、提交核准、最終選版和賽後檢討。

## 安裝
clone 到個人的 skills 資料夾，所有專案就都能用。

Windows（PowerShell）：
```powershell
git clone https://github.com/kang1207/kaggle-agent-team.git "$HOME\.claude\skills\kaggle-agent-team"
```
macOS／Linux：
```sh
git clone https://github.com/kang1207/kaggle-agent-team.git ~/.claude/skills/kaggle-agent-team
```
重新開啟 Claude Code，輸入 `/kaggle-agent-team` 加上競賽網址，或「接續 <競賽名稱>」。

需要 Python、Git 和 Kaggle CLI（`pip install kaggle`，再執行 `kaggle auth login`）。herdr（`hc`）可有可無，沒有時用單一 session 執行。

## 更新
- 取得最新版：在這個資料夾執行 `git pull`。
- 改完後：`git add -A`、`git commit`、`git push`。

## 內容
| 路徑 | 內容 |
|---|---|
| `SKILL.md` | 主要流程、角色、提交核准規則 |
| `references/kaggle.md` | Kaggle CLI 操作、截止前的時程、查私有榜 |
| `references/evaluation.md` | 怎麼建立可信的評測 |
| `references/herdr.md` | 用 herdr 執行多個 Agent，和沒有 herdr 時的做法 |
| `assets/templates/` | 專案文件範本 |
| `scripts/make_ca_bundle.py` | 處理公司網路的 SSL 憑證問題（Windows） |
| `scripts/refresh_token.py` | 提早更新 Kaggle CLI 的登入權杖，避免每 12 小時失效約 30 分鐘 |

競賽的資料、分數和憑證都不放在這裡，只放在各競賽的專案。
