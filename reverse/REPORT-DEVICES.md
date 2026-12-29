# 美的美居 App 设备功能补充分析：洗碗机水电统计 / 提示音 / 洗衣机 TTS

> 样本：`reverse/apk/meiju_11.6.20.2.apk`（同 REPORT.md）· 初版：2026-08-20 · **v2 修订：2026-08-24（接入云端 Lua 实证）** · **v3 勘误：2026-08-28（现场实测校正，见 §7；完整版主报告见 `REPORT.md`）**
> v2 新增证据：`reverse/work/lua_devices/lua_devices/` 下 4 份**云端下发**（明文）设备协议：
> `T0xE1_76006450.lua`（洗碗机 v31）、`T0xDB_38129929.lua`（滚筒 v92）、`T0xDB_385L0830.lua`（滚筒 v88）、`T0xDC_38207821.lua`（干衣机 v26）
> 内置 assets/lua 解密版（E1 v3 / DA v7 / DB v14）仅作离线兜底，字段远少于云端版。

## 1. 问题一：洗碗机水电消耗如何统计（v2 修正：原推断被证伪）

**洗碗机 E1 v31（SN 76006450）云端协议中不存在任何水电字段**（全部属性键：work_status/mode/lock/left_time/operator/wash_stage/error_code/temperature/wash_region/additional/more_dry/dry_step_switch/door_auto_open/doorswitch/airswitch/air_set_hour/air_left_hour/uvswitch/germ/kill_germ/humidity/water_lack/softwater_lack/bright_lack/waterswitch/softwater/water_level/water_strong_level/auto_throw/throw_percent/quietnight_wash/self_clean/single_dry/single_disinfect/cloud_wash/cloud_program_id/diy_*/firmware_*/voice_inside_* …，无 consumption/energy/power 计量项）。
→ **该型号洗碗机协议不上报水电**。App 若显示用量统计，只能来自云端基于运行历史的估算（TSL 物模型 `/v1/thing/batch/history` 记录程序/模式逐次历史），而非设备实测。

**同协议家族（DB 滚筒 v88/v92、DC 干衣机 v26）的水电机制（D4 实锤）**：

1. **专用统计帧 `dataType == '0405'`**（两版 DB 一致，洗涤结束上报单次消耗）：
   ```
   water_consumption = 256*messageBytes[2] + messageBytes[1]   -- 2字节LE，单位0.1L（仓库 T0xDB.py /10 → L 佐证）
   power_consumption = 256*messageBytes[4] + messageBytes[3]   -- 2字节LE，单位Wh（仓库 /1000 → kWh 佐证）
   ```
2. **标准 0x03 查询响应 TLV**（`tlv03dbReportMapping`）：type `44`=water_consumption、`45`=power_consumption，**3 字节小端**拼装（`hextonumber(b3..b2..b1)`）→ 累计总量（上限 16,777,215）。
   - 即完整模型：**单次值走 0405 帧、累计值走 0x03 查询 TLV 44/45；App/云端记录单次值得到统计曲线**。
   - 洗衣机能出"水电统计"页正是因为有这两个通道；洗碗机（此 SN）两者皆无。

## 2. 问题二：洗碗机/洗烘提示音如何关小（v2 修正：已实锤，可下发）

### 洗碗机 E1 v31 —— 内置语音模块音量
- 状态：`voice_inside_volumn = bodyBytes[52]`、`voice_inside_mic_on = bodyBytes[53]`（扩展状态帧）。
- 控制：`0x90` 命令（`bodyBytes[0]=0x90`），**`common_down_type=2`** 时 `bodyBytes[11]=音量`、`bodyBytes[12]=麦克风`。
- 下发 JSON（经 Lua jsonToData → UART 0x02 控制帧）：
  ```json
  {"control": {"common_down_type": 2, "voice_inside_volumn": <档位>}}
  ```
- 取值范围 Lua 未约束（固件定义；常见 0-10 或 0-16，可从小值试探）。

### 滚筒洗烘 DB v88/v92 —— 0x02CA 语音子协议（TLV over UART 控制，body[0]=0xCA）
| 属性 | TLV type | 长度 | 语义 |
|---|---|---|---|
| `ca_voice_volume` | 0x02 | -1（字节数组） | 语音音量 |
| `ca_voice_type` | 0x03 | 1 | 语音类型 |
| `ca_voice_not_disturb_switch` | 0x05 | 1 | 勿扰开关 |
| `ca_voice_not_disturb_start/end` | 0x06/0x07 | 变长（[HH,MM] 字节） | 勿扰时段 |
| `ca_voice_colour` | 0x0a | 1 | 音色 |
| `ca_voice_prompt_switch` | 0x10 | 1（0/1） | **提示音开关** |
| `ca_voice_announce_switch` | 0x11 | 1（0/1） | **语音播报开关** |
| `ca_voice_prompt_theme` | 0x1d | 1 | 提示音主题 |

- 下发 JSON：`{"control": {"ca_voice_prompt_switch": 0}}`（关提示音）、`{"ca_voice_volume": [n]}`（调音量，值为字节数组）。
- 帧结构：`AA len DB .. 02` + `CA` + `type len value` TLV 序列 + 校验（和反码）。

### 干衣机 DC v26
- `remind_sound`：TLV type 0x0E（1 字节）；位域编码中 `offset=190, bits=2` → **2 bit 档位（0-3，4 档）**。
- 同样有 `ca_voice_volume`（type 0x02，**1 字节**，与 DB 的变长不同）、`ca_voice_type`。

**结论**：三类设备都有协议级提示音/音量控制——关小= 调低音量档（`voice_inside_volumn` / `ca_voice_volume` / `remind_sound` 档位），关闭= `ca_voice_prompt_switch=0` / `remind_sound=0`。仓库集成尚未映射这些实体（T0xE1/T0xDB/T0xDC 映射文件均无），可直接补。

## 3. 问题三：洗衣机 TTS 是否支持外部传入文本（v2 维持结论：不支持，证据加强）

- DB 的 0x02CA 语音子协议字段全集如上表——**只有开关/音量/音色/主题/勿扰，无任何文本输入项**；所有字段均为 `tonumber` 数值或字节列表。
- E1 的 `cmd_cloud` 是逗号分隔的**十六进制字节**直通通道（云端洗涤程序下发），非文本；`cloud_program_id` 为单字节编号。
- DC 同样无文本字段。
- → 洗衣机/洗烘/干衣机的语音播报内容全部为**固件预置**（播报开关只能开/关、音量可调、主题/音色可选），**不支持外部传入任意文本**。
- App 内"自定义文字播报"仍仅音箱 0x1C（场景 mode=1 + query 自由文本，限 SN 白名单），与洗衣机无关（v1 结论不变）。

## 4. 覆盖度矩阵（v2）

| 问题 | 深度 | 证据 |
|---|---|---|
| 洗碗机水电：该 SN 无字段 | **D4** | E1 v31 全键穷举（零命中）+ 0x03/0x02 帧无计量字节 |
| 洗衣机水电机制（0405 帧 + TLV 44/45） | **D4** | 两版 DB + DC Lua 字节级还原；单位与仓库换算互证 |
| 洗碗机提示音控制 | **D3** | 0x90/common_down_type=2/bodyBytes[11] 完整还原；档位范围由固件定义（D2 残留） |
| 洗烘提示音控制 | **D3** | 0x02CA TLV 全表（prompt/announce/volume/theme/not_disturb） |
| 干衣机 remind_sound 档位 | **D3** | TLV 0x0E + 位域 bits=2（0-3） |
| 洗衣机 TTS 外部文本 | **D3** | 三设备全字段穷举无文本承载；语音子协议仅开关/档位 |

## 5. 残留缺口

| 缺口 | 补深条件 |
|---|---|
| E1 `voice_inside_volumn` / DB `ca_voice_volume` 具体档位范围 | 实机下发试探或抓 App 插件 UI（0-10? 0-16? 0-100?） |
| 洗碗机 App 端"用量统计"是否云端估算 | 抓包进统计页（若该型号 App 有此页面） |
| ca_voice_type/colour/theme 枚举含义 | 抓 App 语音设置页请求 |

## 6. 关键文件索引（v2）

- `reverse/work/lua_devices/lua_devices/T0xE1_76006450.lua` — 洗碗机 v31（0x90 语音命令、无水电字段）
- `reverse/work/lua_devices/lua_devices/T0xDB_38129929.lua`（v92）/ `T0xDB_385L0830.lua`（v88）— 0405 统计帧、TLV 44/45、0x02CA 语音子协议
- `reverse/work/lua_devices/lua_devices/T0xDC_38207821.lua` — remind_sound 2bit 档位、ca_voice_volume
- 仓库换算互证：`custom_components/midea_smart_home/device_mapping/T0xDB.py:10-18`

## 7. v3 勘误（2026-08-28，现场实测，commit 9498f70）

1. **385L0830（DB v88）的 `02ca` 语音子协议为云端专用**：本地两个方向（下发/状态）均无响应（现场验证）。§2 的 0x02CA 控制表对该机型**本地不可用**；38129929（v92）未复测，实施提示音实体前需按型号确认（`docs/prompt-sound-control.md` 的落地风险随之提高）。
2. **385L0830 无计量/附属硬件**：`softener_lack`、`down_light`、`silent` 及水电相关寄存器返回 `0xFFFF`，对应实体已从映射裁剪。
3. **响应帧需按类型白名单**：`02db/03db/04db` 与 `0404` 程序帧存在同名字段不同构型，解析侧必须按 `data_type` 白名单取字段，否则字段冲突。
4. **协议级查询透传**：Lua 查询分支只匹配 `query["protocol"]`，上层不应改写为 `query_type`。
