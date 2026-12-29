# 任务：为洗碗机 / 滚筒洗烘 / 干衣机添加"提示音控制"实体

> 交接文档。目标仓库：Home Assistant 集成 `custom_components/midea_smart_home`（当前分支 staging）。
> 本文档自包含：协议依据、修改点、代码示例、验证步骤、风险回滚。执行前请通读"注意事项"。

---

## 1. 背景（已逆向确认的协议事实）

以下属性均已在**云端下发的设备协议 Lua**（`reverse/work/lua_devices/lua_devices/`，明文）中确认，随标准 UART 控制帧（`jsonToData`）下发，无需改协议层：

| 设备（类型码） | Lua 文件 | 音量属性 | 提示音开关 | 备注 |
|---|---|---|---|---|
| 滚筒洗烘 0xDB | `T0xDB_38129929.lua`(v92)、`T0xDB_385L0830.lua`(v88) | `ca_voice_volume` | `ca_voice_prompt_switch`（0/1） | 走 0x02CA 子协议；**volume 控制值必须是字节数组** |
| 干衣机 0xDC | `T0xDC_38207821.lua`(v26) | `ca_voice_volume` | `remind_sound`（0-3 档，2bit） | DC 的 volume 是**单字节**，与 DB 不同 |
| 洗碗机 0xE1 | `T0xE1_76006450.lua`(v31) | `voice_inside_volumn` | 无独立开关 | 控制命令需同时带 `common_down_type: 2` |

协议细节（仅供理解，不需要再改）：

- **DB**：0x02CA 子协议 = UART 控制帧 body 首字节 `0xCA` + TLV（`type,len,value`）。`ca_voice_prompt_switch` type=0x10 len=1；`ca_voice_volume` type=0x02 len=-1（变长，Lua 侧取 `#control[k]`，**数字值会报错，必须传 `[n]` 数组**）。解析侧：prompt_switch 是数值，volume 是字节数组。
- **DC**：`ca_voice_volume` type=0x02 **len=1（普通数值）**；`remind_sound` type=0x0E len=1（位域 2bit，0-3）。
- **E1**：`0x90` 命令，`bodyBytes[1]=common_down_type`；`common_down_type==2` 时 `bodyBytes[11]=音量`。状态解析：`voice_inside_volumn = bodyBytes[52]`（数值）。**若设备无内置语音模块，状态帧不包含该字节，实体应为不可用**。

## 2. 修改点

### 2.1 T0xDB.py —— 提示音开关（第一步，最稳）

文件：`custom_components/midea_smart_home/device_mapping/T0xDB.py`

在每个适用型号段（至少 `"default"`，其余段按需）的 `Platform.SWITCH` 下加（与现有 `db_voice_not_disturb_switch` 同款写法）：

```python
"ca_voice_prompt_switch": {
    "device_class": SwitchDeviceClass.SWITCH,
    "rationale": [0, 1],
    "translation_key": "voice_prompt_switch"   # 翻译可后补，缺省显示属性名
},
"ca_voice_announce_switch": {
    "device_class": SwitchDeviceClass.SWITCH,
    "rationale": [0, 1],
},
```

说明：switch 实体 `rationale:[0,1]` 会下发 `{"ca_voice_prompt_switch": 0/1}`，与 Lua TLV len=1 数值路径完全匹配（参考 `switch.py:_async_set_status_on_off`）。`ca_voice_announce_switch`（语音播报开关，type 0x11）顺带加上。

### 2.2 T0xDC.py —— 提示音档位 + 音量

文件：`custom_components/midea_smart_home/device_mapping/T0xDC.py`

```python
Platform.SWITCH: {
    # 若已有 switch 段则合并进去
},
Platform.NUMBER: {
    "ca_voice_volume": {          # DC 是单字节，普通 number 即可
        "min": 0,
        "max": 16,                # 上限未知，先给宽松值；读当前值后校准
        "step": 1,
        "mode": "box",
        "icon": "mdi:volume-high"
    },
    "remind_sound": {
        "min": 0,
        "max": 3,                 # 协议位域 2bit，确定 0-3
        "step": 1,
        "mode": "slider",
        "icon": "mdi:bell-ring"
    },
},
```

number 实体默认下发 `{"<key>": int}`，与 DC Lua 的 len=1 路径匹配。

### 2.3 T0xE1.py —— 洗碗机音量（组合命令）

文件：`custom_components/midea_smart_home/device_mapping/T0xE1.py`

number 实体支持 `command` 配置 + `{value}` 占位符（见 `number.py:85-92`），正好满足 E1 需要同时下发两个键：

```python
Platform.NUMBER: {
    "voice_inside_volumn": {
        "min": 0,
        "max": 16,                # 上限未知，先宽松
        "step": 1,
        "mode": "box",
        "command": {
            "common_down_type": 2,
            "voice_inside_volumn": "{value}"
        },
        "icon": "mdi:volume-high"
    },
},
```

### 2.4 DB 的 `ca_voice_volume`（可选增强，需小改代码）

DB Lua 的 volume 是**变长字节数组**（控制侧 `#control[k]`，状态侧是 list）。直接加 number 会双向失败（见注意事项 3）。如需实现：

1. `number.py` 的 `async_set_native_value`：`command`/默认路径之外，若 mapping 配置了 `"list_value": True`，把值包成 `[int(value)]` 再 `async_set_control`。
2. `native_value`：若当前值是 list，取 `value[0]`。
3. T0xDB.py 加：

```python
"ca_voice_volume": {
    "min": 0, "max": 16, "step": 1, "mode": "box",
    "list_value": True,
},
```

建议放在 2.1 验证通过后再做。

## 3. 验证步骤

1. 改完后重启 HA（或重载集成），确认设备页出现新实体、无报错。
2. **先读后写**：查看实体当前值。E1 的 `voice_inside_volumn` 若一直是 unknown → 设备无语音模块，删除该实体配置（避免误导）。
3. 写入测试按风险从低到高：
   - DB：`ca_voice_prompt_switch` 关→开，观察洗衣机面板提示音是否变化；
   - DC：`remind_sound` 在 0-3 间切换；
   - E1/DB 音量：**从当前值往下调一档**试探，不要直接设 0 或最大值。
4. 若下发后设备无反应：开启集成 debug 日志，确认 `json_to_data` 生成的帧（0x02CA/0x90 命令）无 Lua 报错（日志里 `Lua json_to_data error` / 返回空串即为编码失败）。

## 4. 注意事项

1. **档位上限未知**：所有 Lua 都未约束音量范围（固件侧定义）。max 先给宽松值，以设备 App/面板显示的当前值为准校准。
2. **DB 两个 SN 的 Lua（v88/v92）字段一致**，`default` 段即可覆盖；其他型号段按现有文件结构照搬。
3. **不要给 DB 的 `ca_voice_volume` 直接加普通 number**——控制侧 Lua 对数字取 `#` 会直接报错（`attempt to get length of a number`），必须走 2.4 的数组适配。
4. E1 的音量属于**内置语音模块**（配套 `voice_inside_mic_on` 麦克风），不是独立蜂鸣器；协议里洗碗机没有单独的提示音开关。
5. 新增实体建议同步补 `translations/zh-Hans.json`（`entity.switch.voice_prompt_switch` 等），不补则显示英文属性名，不影响功能。
6. 提交前跑 `python -c "from custom_components.midea_smart_home.device_mapping import load_device_mappings; load_device_mappings()"` 之类加载自检（或直接以现有测试/加载路径为准），确保映射文件语法正确。

## 5. 回滚

所有改动集中在 `device_mapping/*.py`（及可选的 `number.py`、translations）。git checkout 对应文件即可回滚；已创建的 HA 实体在重启后自动消失。

## 6. 协议依据索引（如需复核）

- `reverse/work/lua_devices/lua_devices/T0xDB_38129929.lua`：搜 `protocol_02ca_control`（TLV 定义表）、`judge_if_protocol_02ca_control`（控制帧组装：body[0]=0xCA）、`dataType == '02ca'`（状态解析）。
- `reverse/work/lua_devices/lua_devices/T0xDC_38207821.lua`：搜 `caControlMapping`、`remind_sound = {offset = 190, bits = 2}`。
- `reverse/work/lua_devices/lua_devices/T0xE1_76006450.lua`：搜 `common_down_type`（0x90 命令段）、`bodyBytes[52]`（状态解析）。
- 完整分析：`reverse/REPORT-DEVICES.md`（v2）。
