# midea_smart_home 代码规范（提取自上游 Cyborg2017/staging）

本仓库是 [Cyborg2017/midea_smart_home](https://github.com/Cyborg2017/midea_smart_home) 的 fork。
新增代码以"能干净地合并回上游 / 不给上游 review 添麻烦"为标准。以下规则全部来自上游实际代码与脚本，非主观约定。

## 1. 分层规则（最重要）

设备特有逻辑的去向，按优先级：

| 逻辑类型 | 放置位置 | 示例 |
|---|---|---|
| 新设备型号的实体/选项定义 | `device_mapping/T0xXX.py` 对应型号块 | `T0xDC.py` 的 `"38207821"` |
| 状态修正、控制预处理、按设备类型分支的行为 | `midea_lib/extras.py` 的 `DeviceLogicHandler`（`if self.device_type == 0xXX` 分支） | `filter_status`、`_prepare_dishwasher_control` |
| 纯计算（派生值） | mapping 条目的 `"calculate"` 表达式 | `power_consumption_once` |
| 平台通用能力（所有设备可用的配置键） | 平台文件（`switch.py`/`select.py`/…） | `command_on`/`command_off`、`control_only` |

**红线**：`midea_lib/device.py`、`__init__.py` 等核心文件里不得出现 `if device_type == 0xXX` 式的设备特化硬编码。上游现有例外（如 0xD9 轮询间隔）是历史遗留，不构成先例。设备差异要么进 mapping 配置（数据驱动），要么进 `extras.py` 分支。

## 2. device_mapping 结构

每个 `T0xXX.py` 暴露 `DEVICE_MAPPING` dict。键为型号：`"default"` 兜底、sn8（如 `"76006450"`）、格式化 model 名，或 tuple（多型号共享）。`get_device_mapping()` 按型号 → sn8 → `default_<category>` → `default` 整体取一个条目，**不做合并**——型号块需要 default 里的行为就得自己写一份。

条目级键（现有全集 9 个）：

- `rationale` — 二值映射 `[off, on]`，switch/binary_sensor 默认状态语义
- `initial_query` — 启动查询列表；元素为 `{}`（全量）、`{"attr"}`（query_type）、`{"protocol": "03db"}`（透传给 Lua codec 原样分发）
- `polling_query` — 轮询查询列表，顺序执行，同周期内间隔 0.5s
- `centralized`、`calculate`、`queries`、`default_values`、`entities`、`control_timeout`（秒，默认 5.0；控制值抗旧读数的钉住窗口，mapping 级配置驱动）

实体配置（`entities.<Platform>.<id>`）常用键：`translation_key`、`device_class`、`rationale`、`condition`、`on_value`/`off_value`（binary_sensor 显式开/关值列表）、`command`/`command_on`/`command_off`（dict 合入控制载荷，后者按开/关二选一）、`include_current`（把当前状态值带入命令）、`options`（select 的选项 → 控制载荷映射）、`min/max/step/unit_of_measurement/state_class/suggested_display_precision`（sensor/number）。

`condition` 四种形式（`entity.py _check_condition`）：
`{"not": [attr]}`、`{"eq": [attr, value]}`、`{"in": [attr, [values]]}`、`{"not_in": [attr, [values]]}`。

**协议字段名 ≠ 配置键名**：option dict 里的键会原样进入控制载荷发给 Lua codec。载荷字段若是协议真实名称（如 `useCycleValue`，camelCase），保持原名；"只进载荷、不参与状态匹配"的配置语义用 snake_case 保留键 `"control_only": {...}` 子字典表达，由 `select.py` 展开。

## 3. 翻译

- 映射里每个 `translation_key` 必须在 `en.json` 和 `zh-Hans.json` 的 `entity.<platform>.<key>` 下同时存在（两文件键必须完全对齐）。
- 键按 natural sort 排序（数字按数值序：`l1 < l2 < l10`），由 `scripts/sort_translations.py` 维护；`data`/`data_description` 保留原序。
- 命名沿用上游词汇（如洗碗机系列 `dishwasher_*`），同概念不要另起新名。

## 4. 代码风格

- Google Python Style / PEP 8，4 空格缩进，文件单换行结尾；由 `scripts/format_code.py` 强制（无 ruff/black 配置，勿引入）。
- 新代码类型注解用精确形式：`dict | None = None` 而非裸 `= None`。
- 行长上限实践中未强制，但新代码尽量不超 ~100 列。
- 提交信息：`<type>: <subject>`（小写祈使句、无句号），type ∈ feat/fix/docs/style/refactor/perf/test/chore/revert；除 docs 外 body 必写。设备支持用 `feat(T0xXX): add support for <品类> <型号>`。

## 5. fork 特有策略

- `.github/workflows/` 三个 CI 文件有意删除，sync 上游遇 modify/delete 冲突一律 `git rm`（详见 `.agents/skills/sync-upstream/`）。
- sync 合并取并集：上游新功能 + fork 自有特性都保留；fork 特性清单以 `git log cy/staging..HEAD` 实时推导，不依赖记忆。

## 6. 提交前验证清单

```bash
# 1. 格式（CI 原有门禁）
python scripts/format_code.py --check

# 2. 语法
python -c "import ast,pathlib; [ast.parse(p.read_text(encoding='utf-8')) for p in pathlib.Path('custom_components/midea_smart_home').rglob('*.py')]"

# 3. 翻译排序（en.json / zh-Hans.json / icons.json）
python scripts/sort_translations.py --check

# 4. 翻译键齐全 + 双语对齐（脚本不覆盖，用断言）
python - <<'EOF'
import json, re, pathlib
base = pathlib.Path("custom_components/midea_smart_home")
added = set()
for f in (base / "device_mapping").glob("T0x*.py"):
    added |= set(re.findall(r'"translation_key":\s*"([^"]+)"', f.read_text(encoding="utf-8")))
docs = {t: json.load(open(base / "translations" / f"{t}.json", encoding="utf-8")) for t in ("en", "zh-Hans")}
for t, d in docs.items():
    have = {k for cat in d["entity"].values() for k in cat}
    assert not (added - have), f"{t} missing: {sorted(added - have)}"
def keys(d, p=""):
    return {p + "/" + k for k, v in d.items() for s in [keys(v, p + "/" + k) if isinstance(v, dict) else set()] for x in s}
assert keys(docs["en"]) == keys(docs["zh-Hans"]), "en/zh-Hans key mismatch"
print("translations OK")
EOF
```

涉及协议载荷的改动（option 结构、command 合并方式）必须验证**线上字节不变**：新旧结构产出的 `merged_command` 做等价断言，现场验证过的映射不可默默变载荷。
