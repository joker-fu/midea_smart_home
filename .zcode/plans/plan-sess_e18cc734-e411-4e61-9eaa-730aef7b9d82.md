## 计划：分析与总结 cy 上游更新，并制定合并方案

### 背景
- `origin` = 你的 fork (joker-fu/midea_smart_home)，当前 `staging` HEAD = `c651544`
- `cy` = 上游 (Cyborg2017/midea_smart_home)，`cy/staging` HEAD = `74c0716`
- 本地尚无 `cy` 的远程跟踪引用，**需要先 fetch 才能分析 cy 的具体更新**

### 执行步骤

**第 1 步：拉取上游数据（只读，不改动 staging/工作区）**
- 运行 `git fetch cy` —— 仅更新 `remotes/cy/*` 远程跟踪引用与 `.git/objects`

**第 2 步：分析分叉与 cy 的更新**
- `git log --oneline origin/staging..cy/staging` —— 列出 cy 有但 origin 没有的提交
- `git log --oneline cy/staging..origin/staging` —— 列出 origin 有但 cy 没有的提交（你的自定义功能）
- `git merge-base origin/staging cy/staging` —— 找到共同祖先，确认分叉点
- `git diff --stat <merge-base>..cy/staging` —— cy 改动了哪些文件
- `git log --oneline <merge-base>..cy/staging` 逐条阅读 —— 总结 cy 的新功能/修复

**第 3 步：识别冲突点**
- `git diff --name-only <merge-base>..cy/staging` 与 `git diff --name-only <merge-base>..origin/staging` 取交集
- 交集文件 = 高冲突风险，需逐个评估

**第 4 步：制定合并方案（merge vs rebase）**
- 基于 cy 更新的规模、冲突范围、以及 origin 自定义功能的分布，给出推荐策略与具体命令序列
- 明确哪些 origin 自定义功能可能被 cy 的更新覆盖/重复实现，哪些需要保留

### 说明
- 此计划只做**只读分析**：fetch、log、diff、merge-base，**不会**修改 `staging` 分支、不会 commit、不会 push
- 最终合并方案确定后，我会再单独征求你的确认（含 merge/rebase 二选一）才动手

### 是否批准?
批准后我将执行 fetch 与上述只读分析，产出：(1) cy 更新总结；(2) origin 自定义功能清单；(3) 冲突风险评估；(4) 推荐的合并方案与命令。