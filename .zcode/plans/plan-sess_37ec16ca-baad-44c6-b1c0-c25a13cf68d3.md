## 创建定时任务：今天下午 3 点执行 sync-upstream skill

### 背景
- 当前系统时间：**2026-08-10 14:30（周一）**，距下午 3 点约 30 分钟，属于有效的未来时刻。
- 仓库配置正确：当前分支 `staging`，远程 `cy`（上游 Cyborg2017）和 `origin`（本 fork joker-fu）均已就绪。
- `sync-upstream` skill 位于 `.agents/skills/sync-upstream/SKILL.md`，定义了完整的同步工作流。

### 调度方式
使用绝对时间 cron（非相对 delayMinutes），因为用户明确指定了「今天下午 3 点」这一具体时刻：

| 字段 | cron 值 |
|------|---------|
| minute | `0` |
| hour | `15` |
| day-of-month | `10` |
| month | `8` |
| day-of-week | `*` |

- **一次性任务**：`recurring=false`，不设 `maxRuns`（默认 1 次）。
- cron 按主机本地时区解释，与用户本地时间一致。

### 定时执行的 prompt（自包含，不依赖会话上下文）
prompt 将直接描述最终工作，要求运行 sync-upstream skill 的完整工作流：
1. 预检（git status 无已跟踪文件改动、当前分支为 staging、确认 cy/origin 远程）
2. `git fetch cy`
3. 只读分析分叉（`git merge-base`、两个方向的 `git log --oneline`），按主题汇总上游更新
4. 给合并前状态打时间戳标签（回滚锚点）
5. `git merge --no-ff --no-commit cy/staging`
6. 按联合策略解决冲突（`.github/workflows/*.yml` 一律 `git rm`；其余保留双方所需）
7. 自动验证（compileall、fork 特性存活、上游特性到位、workflows 目录已删）
8. `git commit --no-edit`，然后**停下来询问用户是否 push**（不自动推送）
9. 同步完成后检查 skill 文件是否漂移并按需提议更新

明确不创建/调度其他自动化。

### 标题
`今天下午3点执行 sync-upstream 同步上游`

### 执行动作
调用 `CronCreate` 创建上述一次性定时任务。创建后会向你确认任务信息（cron、触发时刻、prompt 摘要）。