# 美的美居 Android App 逆向分析报告（完整版 v3）

> 样本：`reverse/apk/meiju_11.6.20.2.apk` · 报告版本：**v3 完整版，2026-08-28**
> 分析目的：验证并支撑本仓库（Home Assistant 美的本地控制集成，`custom_components/midea_smart_home`）的云端凭据、签名算法、API 端点、本地协议与设备协议实现
> 版本基线：App 11.6.20.2（versionCode 661）× 集成 26.8.3-b1（staging @ b57aa62）
>
> **版本历史**
> - v1（2026-08-20）：云端鉴权/加密/端点全量还原，密钥链 D4 复现（本报告 §1-§6、§8 前身）
> - v2（2026-08-24）：设备协议补充分析（洗碗机/滚筒/干衣机 水电统计、提示音、TTS），详见 `REPORT-DEVICES.md`
> - **v3（2026-08-28，本版）**：合并为唯一主报告；新增设备协议体系总览（§7）、2026-08-24 后的现场实测校正（§7.4）、逆向→集成落地对照（§9）；补样本 SHA256 与环境快照

---

## 0. 执行摘要（给非技术读者）

1. **云端凭据与签名算法已完全还原并经独立复现验证（D4）**：本集成所用的 5 个云端常量（app_id/app_key/login_key/iot_key/hmac_key）与美居 App 11.6.20.2 内嵌值逐一相符，MAS 网关 HmacSHA256 签名构造一致，**凭据无需更新**。
2. **App 的代码保护（kiwi j2c + OLLVM）只提高了阅读门槛**：全部签名密钥仍可静态还原，不构成密码学安全。
3. **设备协议以"云端下发 Lua 脚本"形式存在**，本集成已实现其下载与解密管线并在生产运行；4 份明文 Lua（洗碗机 E1 / 滚筒 DB×2 / 干衣机 DC）已存档并完成字节级还原。
4. **洗衣机家族的水电统计机制已实锤（D4）**：单次消耗走 `0405` 专用帧、累计值走 `0x03` 查询 TLV 44/45；该 SN 洗碗机协议不含任何水电字段（App 显示的用量为云端估算）。
5. **2026-08 现场实测新增三项协议结论**：0xD9 复式洗衣机以 `04db` 推送帧同步 `db_power` 并驱动双筒交替轮询；0xDB 385L0830 的 `02ca` 语音子协议为**云端专用**（本地无响应）；无计量硬件的机型水电寄存器返回 `0xFFFF`。

---

## 1. 基本信息

| 项 | 值 | 来源 |
|---|---|---|
| 包名 | `com.midea.ai.appliances` | AndroidManifest |
| 版本 | 11.6.20.2 (versionCode 661) | 官方 getUpgradeStrategy 接口 |
| 架构 | arm64-v8a（本包） | APK 文件名 |
| 大小 | 195,653,798 B | 文件系统 |
| MD5 | `f47b6e46f97802c7e1d9abcf6e8bdbc8` | 与官方接口下发一致 ✅ |
| SHA256 | `f038f62997c5a0a52a5a0852c4e4a4d779c33dfc05c3952627ced0e9eb8a65a9` | 本地计算（v3 补） |
| 获取方式 | 官网下载页 → getUpgradeStrategy 接口 `packUrl` | 见 §1.1 下载链路 |
| 获取时间 | 2026-08-20（文件时间戳） | 文件系统 |
| minSdk / targetSdk | 21 / 30 | Manifest |
| 签名 | v1+v2，RSA-2048 SHA256withRSA，自签 `CN=Midea`（2014→3013） | keytool |
| Application | `com.midea.meiju.MeiJuHotfixApplication`（热修复） | Manifest |
| 加固 | **无整体加固壳**；`libKwProtectSDK.so`（kiwi-protect j2c）对加密/签名 Java 方法做 native 化保护 | JNI 符号表 |
| 明文流量 | `usesCleartextTraffic=true` + networkSecurityConfig 全局 `cleartextTrafficPermitted="true"` | res/4uC.xml |

**分析环境快照（v3 补）**：Windows 10 19044 x64 / Git Bash · jadx（`work/tools/jadx`，含 res 路径穿越告警为已知噪音）· baksmali 2.5.2（`work/tools/`）· Python 3.14.2（密钥复现脚本运行环境）。产物目录 `reverse/work/`，索引见 `reverse/README.md`。

### 1.1 样本下载链路（可复用）

官网二维码 → `iot4.midea.com.cn/downloads/app/index.html` → `POST https://mp-prod.smartmidea.net/mas/v5/app/proxy?alias=/meiju-web/v1/apisix/gray/app/getUpgradeStrategy`（body: `{"os":"Android","iotAppId":"900","sourceType":"H5"}`）→ `packUrl` + `packMD5`。

---

## 2. 覆盖度矩阵（Android 必查清单 × 深度）

| # | 清单项 | 深度 | 证据 |
|---|---|---|---|
| 1 | Manifest 全组件 | D2 | 560 Activity / 53 Service / 27 Receiver / 22 Provider；exported 清单见 work/AndroidManifest.xml |
| 2 | 权限清单 | D2 | 77 权限；自定义权限全为推送/矩阵相关，无定制 ROM 依赖 |
| 3 | 签名证书 | D2 | 自签 CN=Midea，v1+v2 |
| 4 | 业务包结构 | D2 | `com.midea.{meiju,iot,iot_common,msmart,business.*,push}` 等（jadx-src/sources） |
| 5 | 常量/配置类 | D3 | `EnvConfig`（PROD/SIT/UAT/DEV 四环境）、`GlobalConfig`、`ServerUrls`、`Constant` |
| 6 | 网络层 | D3 | 三栈并存：DOF(okhttp+SignUtils)、dolphinframework(MUC MD5 签名)、msmart(native InlandMasSignPolicy) |
| 7 | 加密调用点 | **D4** | IOTPWManager/IOTAES/IOTBase64 全量复现；libKwProtectSDK native 47 符号 |
| 8 | native so 与 JNI 对位 | D2 | 95 so；libKwProtectSDK 持有全部 Midea 加密 JNI（60 符号，`work/jni_symbols_midea.txt`，v3 从 so 再生） |
| 9 | 动态下发物 | **D3** | assets 内置 35 个 Lua 协议 + 插件包；运行时经 `v1/appliance/protocol/lua/luaGet` 下载（v3 升级：管线已还原，见 §7.1） |
| 10 | 本地存储敏感写入 | D1 | allowBackup=false 缓解；token/session 存取在 msmart 层（未逐文件审计） |
| 11 | assets/res 特征文件 | D2 | assetsWeex(601)/lua(35)/m_i18n/cfg/js |
| 12 | 自校验/反调试 | D1 | libKwProtectSDK 无 ptrace/frida/xposed 特征串；风控由 libDXRisk/libturingbase 独立承担 |
| 13 | 热修复框架 | D1 | MeiJuHotfixApplication + libmpatch.so（补丁校验逻辑未深挖） |
| 14 | 明文流量策略 | D2 | 全局放行明文（见 §1） |
| 15 | 设备协议 Lua 字节级还原（DB/DC/E1） | **D4** | 4 份云端明文 Lua 全量分析（`REPORT-DEVICES.md` §1-§3） |
| 16 | Lua 下载/解密管线 | **D3** | luaGet 请求签名 + AES 解密链（`cloud.py` 对位，见 §7.1） |
| 17 | 0xD9 双筒轮询协议行为 | **D3** | `04db` 推送 `db_power` 语义 + location 1/2 交替（现场验证，见 §7.4） |
| 18 | 型号差异实测（DB 两 SN） | D3 | 385L0830：02ca 云端专用、0xFFFF 缺硬件寄存器（见 §7.4） |

**用户目标问题（凭据/签名/端点有效性 + 设备协议可用性）= D4**（密钥经独立 Python 复现并与仓库现值双向比对；设备协议结论经现场实测互证）。

---

## 3. 整体架构

- **超级 App**：11 个 dex、95 个 so、560 Activity；插件化（hybrid/Weex/RN/Flutter 多容器并存：libweexcore/libjsc/libyoga/quickjs）。
- **网络三栈**：
  1. `com.midea.base.http`（DOF 层，Kotlin+Retrofit）：MAS 网关 + `SignUtils.sign`（Java 版 HMAC 签名）。
  2. `com.midea.dolphinframework`（旧框架层）：MUC 网关 + `MideaMasSignPolicy`（MD5 签名）。
  3. `com.midea.iot.msmart`（IoT 核心层，美居设备控制）：MAS 网关 + `InlandMasSignPolicy`（**签名实现被 j2c 进 libKwProtectSDK.so**）。
- **代码保护**：kiwi-protect（APK 文件名 `_kiwi` 后缀）把 `@LDPProtect` 注解方法编译为 native。Java 侧只剩签名骨架（native 方法声明）。
- **本地控制**：`com.midea.iot.msmart.local`（UDP 广播解析 SstPacketAnalyze、8370 TCP 帧、AES-CBC 零 IV、tcp_key=plain⊕key）与本仓库 LocalSecurity 语义一致。
- **设备协议分层（v3 新增总览）**：设备语义（属性名/字节偏移/TLV 表）不在 App 代码里，而由**云端按 设备类型+SN8 下发的 Lua 协议脚本**承载；App 与本集成都是"下载 Lua → 内嵌运行时解释执行"的架构。详见 §7。

---

## 4. 网络接口全景（与本仓库相关的核心面）

| 用途 | 端点（alias= 后接） | 证据 |
|---|---|---|
| 网关 | `https://mp-prod.smartmidea.net/mas/v5/app/proxy?alias=` | EnvConfig.java:276 |
| 登录（账号/手机） | `/mj/user/login`、`/mj/user/mobile/login` | iot_common/constant/Constant.java:513,524 |
| Lua 协议下载 | `v1/appliance/protocol/lua/luaGet`（海外 OB `v2/luaEncryption/luaGet`） | ServerUrls.java:20 |
| V3 Token/Key | `v1/iot/secure/getToken`、`v2/iot/secure/getToken` | ServerUrls.java:23 |
| 透传控制 | `v1/appliance/transparent/send` | ServerUrls.java:21 |
| 设备注册 | `/v1/appliance/register`；AKA 私钥 `/v1/appliance/AKA/privateKey` | ServerUrls.java:11,14 |
| 证书 | `/cert/pki/applyCertByP10` | ServerUrls.java:13 |
| App 升级 | `/meiju-web/v1/apisix/gray/app/getUpgradeStrategy`（iotAppId=900, appKey=46579c15） | 下载页 JS + 实测 |
| TSL 物模型历史 | `/v1/thing/batch/history` | REPORT-DEVICES.md §1 |

请求通用头（InlandMasReqWrapper）：`accessToken`（登录后）、`version`=主版本、`platform`="0"、`systemVersion`、表单默认参数 `format=2`、`stamp`、`language`。Lua 下载请求头（实测，`cloud.py:608-616` 对位）：`content-type: application/json; charset=utf-8`、`secretVersion: 1`、`accesstoken`、`random`、`sign = HmacSHA256(hmac_key, iot_key + body + random)`。

---

## 5. 鉴权与加密链路分步还原（D3/D4）

### 5.1 MAS 签名（本仓库 MeijuCloud 所用）

Java 双胞胎实现（`com/midea/base/http/utils/SignUtils.java:36`）：

```
msg  = IOT_SECRET + httpBody(text/*) + Σ(sortedQuery(k+v), 去掉 alias) + random
sign = hex_lower( HmacSHA256( key=MAS_KEY, msg=msg ) )
```

- `IOT_SECRET`（DOF 注入值）= `HTTP_SERVER_MUC_SECRET` = **`prod_secret123@muc`**（libKwProtectSDK rodata 0x2ff141，native getter `EnvConfig$PROConfig.getMucSecret`）
- `MAS_KEY` = `IEncryption.decode(getMasKey())` = **`PROD_VnoClJI9aikS8dyy`**（见 5.2 解密链）
- `random` = `System.currentTimeMillis()` 十进制串（InlandMasSignPolicy.getRandom）
- msmart 层 native 签名（InlandMasSignPolicy.sign @0xbe710）与此 Java 版同源同构造（同一网关同一密钥契约；本仓库现实现与其等价并已在生产验证）

**结论：本仓库 `cloud.py` 的 `sign()`（`iot_key + str(data) + random`，HmacSHA256(`hmac_key`)）与 App 11.6.20.2 契约一致，凭据无需更新。**

### 5.2 密钥藏匿与还原路径（D4）

密钥三级保护链：

1. **native getter**（libKwProtectSDK.so，控制流平坦化）→ 返回 rodata 明文：
   - `getMasKey()` @0x1c5d0c → 0x2ff114 = `YMLoZ5tTttyYcKSPdJe13w0Gie5tTYtyzZ1tPe9pjXO=`
   - `getMucSecret()` @0x1c613c → 0x2ff141 = `prod_secret123@muc`
   - `getIotSecret()` @0x1c58dc → 0x2ff1b6 = `rw04qMdIsdu4jbuiscCKybZJg3T4yJybf3GOUUdFqfq=`
2. **IEncryption.decode()**（Java，EncryptionService → IOTPWManager）：
   - `IOTAES("rockykaikainhao")`：AES-128 结构（KeyExpansion/MixColumns 标准）但 **自定义 S 盒/逆 S 盒**（smali 提取，互逆校验通过，见 iot_sbox.json）
   - 用它解密 64 字节常量 → 自定义 Base64 表 `tuvwxTUlmnopqrs7YZhbdecafgij8yz6543210VWXkABCDEFGHIJKLMNOPQRS9*/`
   - 自定义 Base64 解码密文 → `pwReplace`（32 字节块置换：偶数位不变、k%4==1 异或 k、k%4==3 ±k（k=23 特例 ∓29），目标位序 = switchTable[k]）
3. **复现结果（与本仓库现值逐一相符）**：

| 仓库常量 | 仓库现值 | App 端等价来源 | 验证 |
|---|---|---|---|
| app_id | 900 | iotAppId=900（升级接口实测） | ✅ |
| app_key | 46579c15 | `PushTokenBinder.APP_KEY` + 升级接口下发 | ✅ |
| login_key | ad0ee21d48a64bf49f4fb583ab76e799 | `decode(getIotSecret())` | ✅ D4 |
| iot_key | prod_secret123@muc | `getMucSecret()`（明文） | ✅ D4 |
| hmac_key | PROD_VnoClJI9aikS8dyy | `decode(getMasKey())` | ✅ D4 |

复现脚本：`reverse/iot_decode_verify.py`（含自定义 AES/Base64/pwReplace 全量移植，可直接运行）。

### 5.3 其他并存签名方案（识别即可）

- MUC 网关（dolphinframework `MideaMasSignPolicy`）：`sign = MD5(mucSecret + body + 排序queryKey去分隔符 + random)`，头携带 `sign/random/secret`。
- 海外/OEM：`InlandOpenSignPolicy.signV1/V2/V2_11`、`OverseasOEMSignPolicy.signV2`（native，本次未展开）。

### 5.4 本地协议（验证性比对）

`SstPacketAnalyze.computeHash`（SHA-256）、`encryptAES`（AES/CBC/NoPadding、零 IV）、8370 帧编解码、`tcp_key = plain ⊕ key` —— 与本仓库 `LocalSecurity`（security.py）实现语义一致 ✅。

---

## 6. 安全评估

1. **签名密钥全部可静态还原**（j2c 只挡住了"读 Java 源"，密钥仍以可逆编码落在 rodata + dex 常量）：MAS/MUC/登录密钥均达 D4。属于"提高门槛"级保护而非密码学安全。
2. **全局明文流量放行**：`cleartextTrafficPermitted="true"`，存在降级/劫持暴露面（设备配网、部分 http 域名如 `iot4.midea.com.cn`、`lease.midea.com:8190`）。
3. **debug-overrides 信任用户证书**：仅 debug 生效，风险有限。
4. **1000 年自签证书**：无供应链完整性强验证意义（无 CA 链）。
5. 无 frida/ptrace 反调试于 KwProtect 内；运行时风控在 libDXRisk（顶象）/libturingbase（腾讯）。
6. push 侧硬编码 `appId:secret`（`46579c15:5e987ac6d2e04d95a9d8f0d1`，PushTokenBinder.java:173）。
7. （v3）**密钥暴露面评估**：上述凭据与本仓库 `cloud.py` 内嵌值一致，即随上游开源仓库（Cyborg2017/midea_smart_home）已公开分发；本报告不扩大暴露面，但 `reverse/` 内的 APK 与反编译源码**不应**进入公开仓库（见 README 交付红线）。

---

## 7. 设备协议体系（v3 新增总览）

### 7.1 Lua 协议管线（D3/D4）

设备语义层的完整生命周期（本集成已复刻并在生产运行）：

```
配置阶段：登录 → 拉设备列表（type/SN8/version）
  → POST luaGet {orderId, sn8, version, type}（MAS 签名头，§4）
  → 响应 data.url（OSS 临时链接）→ GET 下载密文 Lua
  → decrypt_lua_code（AES 解密，midea_lib/lua.py）→ 明文协议脚本
运行阶段：jsonToData（下发 JSON→UART 帧）/ dataToJson（状态帧→属性 JSON）
  经 8370 TCP 本地通道与设备交互（§5.4）
```

- 明文样本存档：`reverse/work/lua_devices/lua_devices/`（DB v92 / DB v88 / DC v26 / E1 v31，云端下发版，字段远多于 assets 内置版）。
- assets 内置解密版（`work/T_0000_{DA,DB,E1}_dec.lua`）仅作离线兜底。
- 取证通道：集成自带 **fetch diagnostics**（配置菜单）可拉取设备属性与日志，配合 luaGet 即为新设备逆向的标准入口（迭代流程见 `reverse/README.md`）。

### 7.2 已还原设备协议要点（详见 REPORT-DEVICES.md）

| 家族 | 查询/推送帧 | 关键机制 | 深度 |
|---|---|---|---|
| 滚筒洗烘 0xDB | `02db` 控制 / `03db` 查询 / `04db` 推送 / `0405` 单次水电 / `0x03` TLV 44,45 累计水电 / `02ca` 语音子协议 | 水电双通道；语音 TLV 全表（prompt/announce/volume/theme/勿扰） | D4 |
| 干衣机 0xDC | TLV 0x0E `remind_sound`（2bit 档位）+ `ca_voice_volume`（单字节） | 提示音档位 0-3 | D3 |
| 洗碗机 0xE1 | `0x90` 命令（`common_down_type=2` → body[11]=音量，body[52]=状态） | 该 SN 协议**无任何水电字段**（App 用量为云端估算） | D4（无字段）/ D3（语音） |
| 复式洗衣机 0xD9 | `03db` 轮询 + `04db` 推送 | 见 §7.4 | D3 |
| 电压力锅 0xEC | TSL 物模型属性（`cmd_code` 数字程序号 20003-20029、`taste` 1-3、`time_work_hr/min`） | 集成映射 `T0xEC.py`（26.8.3 新增） | D2（Lua 未存档，见缺口） |
| 空气扇 0xFA（560011AH） | `waterions` 负离子、12 档 `gear`、模式 normal/comfort/sleep/baby | 集成映射 `T0xFA.py`（26.8.2-26.8.3 两轮修正） | D2 |

### 7.3 洗衣机 TTS 结论（维持 v2）

DB/DC/E1 三家族语音子协议**只有开关/音量/音色/主题/勿扰，无文本输入项** → 语音播报内容全部为固件预置，不支持外部传入任意文本。音箱 0x1C 的自由文本播报（场景 mode=1 + query，SN 白名单）与洗衣机无关。

### 7.4 现场实测校正（2026-08-24 之后，commits 9498f70 / f83efeb / faf19d1）

1. **0xD9 复式洗衣机 `04db` 推送语义**（`midea_lib/device.py:722-731,814+`）：
   - `04db` 推送帧携带 `db_power`（整机电源）；断电时设备主动推送。
   - 集成策略：上电 → location 1/2 双筒**交替轮询**（默认开启保证首轮双筒都有状态）；断电 → 停轮询，等 `04db` 推送恢复。`db_power` 由 `04db` 推送与 `03db` 轮询双通道同步。
   - **注意**：`04db` 载荷中除 `db_power` 外的共享字段存在"污染值"，**只消费 `db_power`**（实测结论，写入了白名单式处理）。
2. **0xDB 响应帧字段白名单**：`02db/03db/04db` 与 `0404`（洗涤程序帧）存在**同名字段不同构型**，解析侧必须按帧类型白名单化，否则字段冲突（9498f70）。
3. **0xDB 38129929**：连接时主动查询 `03db` 取水电统计（与美居 App 行为一致，现场验证）。
4. **0xDB 385L0830 型号差异（对 REPORT-DEVICES.md 的重要勘误）**：
   - `02ca` 语音子协议在该机型为**云端专用**——本地两个方向均无响应（现场验证）。即 §7.2 的语音控制并非所有 DB 型号本地可用。
   - `softener_lack`/`down_light`/`silent` 及水电实体：寄存器返回 `0xFFFF`，**无对应硬件**，实体应裁剪。
5. **协议级查询透传**：Lua 查询分支只匹配 `query["protocol"]`，集成层不应改写为 `query_type`（9498f70 的管线修正）。

---

## 8. 缺口清单与补深路径

| 缺口 | 深度 | 原因 | 补深条件 |
|---|---|---|---|
| native InlandMasSignPolicy.sign 逐指令还原 | D2 | OLLVM 平坦化 + 170KB 函数体；Java 双胞胎 + 生产验证已等价闭环 | Ghidra 数小时人工，或 Frida hook 主动调用比对（需设备） |
| InlandOpenSignPolicy.signV1/V2（开放平台） | D1 | 与本仓库目标无关 | 需要开放平台场景样本 |
| 热修复补丁校验（libmpatch） | D1 | 时间盒 | baksmali libmpatch 持有类 + so |
| 本地存储敏感写入逐点审计 | D1 | allowBackup=false 已缓解 | 逐 SharedPreferences 文件审计 |
| assets 内 35 个 Lua 与云端 luaGet 版本差异比对 | D1 | 仓库已有自动下载逻辑 | 如需离线内置可展开 |
| 设备风控（DXRisk/顶象）上报项 | D0 | 未触及 | 需动态分析 |
| E1/DB/DC 音量档位范围 | D2 | Lua 未约束（固件定义） | 实机试探或抓 App 插件 UI（0-10? 0-16?） |
| 0xEC 电压力锅 Lua 协议存档 | D0 | 映射来自物模型/实测，未拉取 Lua | 用 fetch diagnostics / luaGet 拉取存档（SN 已有设备） |
| 0xD9 双筒 location 1/2 与帧内偏移的完整对位 | D2 | 行为语义已实测，字节布局未存档 | 拉取 D9 Lua 存档 |
| 0xFA 560011AH anion 修正的协议级根因 | D2 | 映射修正已生效，App 侧对位未记录 | 抓 App 控制报文比对 |
| `ca_voice_type/colour/theme` 枚举含义 | D1 | 无样本 | 抓 App 语音设置页请求 |

---

## 9. 逆向 → 集成落地对照（v3 新增，交付用）

| 逆向结论 | 集成落地点 | 验证状态 |
|---|---|---|
| MAS 签名契约 + 5 常量 | `midea_lib/cloud.py`（sign/getToken/luaGet） | 生产运行（v1 起） |
| 本地 8370/AES-CBC/tcp_key | `midea_lib/security.py` | 生产运行 |
| Lua 下载/解密管线 | `cloud.py:622+` luaGet + `lua.py decrypt_lua_code` | 生产运行 |
| DB/DC/E1 水电统计（0405 + TLV 44/45） | `device_mapping/T0xDB.py`（/10 → L、/1000 → kWh） | 现场对拍一致（9498f70） |
| DB/DC/E1 提示音/音量控制 | `docs/prompt-sound-control.md`（交接方案，待实施） | 方案就绪 |
| D9 04db 推送 + 双筒交替轮询 | `midea_lib/device.py`（f83efeb） | 现场验证 |
| DB 帧字段白名单 / 型号差异裁剪 | `T0xDB.py`（9498f70） | 现场验证 |
| EC 压力锅 / FA 560011AH 映射 | `T0xEC.py`（3f5f4e3）/ `T0xFA.py`（f1c609b, faf19d1） | 现场验证 |
| 密钥解密链独立复现 | `reverse/iot_decode_verify.py` | D4（可随时重跑） |

---

## 10. 关键文件索引

| 文件 | 说明 |
|---|---|
| `reverse/README.md` | **产物索引与迭代指南（先读这个）** |
| `reverse/apk/meiju_11.6.20.2.apk` | 样本（MD5/SHA256 见 §1） |
| `reverse/REPORT-DEVICES.md` | 设备协议详细分析（v2 + v3 勘误） |
| `reverse/iot_decode_verify.py` | 密钥解密链 Python 复现（D4 证据，可运行） |
| `reverse/iot_sbox.json` / `enc_alphabet.json` | 自定义 S 盒 / 加密 Base64 表原始数据（根目录为唯一副本） |
| `reverse/work/lua_devices/lua_devices/*.lua` | 云端明文 Lua 协议（DB v92/v88、DC v26、E1 v31） |
| `reverse/work/T_0000_{DA,DB,E1}_dec.lua` | assets 内置 Lua 解密版（离线兜底参照） |
| `reverse/work/jadx-src/sources/` | jadx 全量 Java 源（可再生） |
| `reverse/work/smali9/` | classes9.dex baksmali（加密类原始字节，可再生） |
| `reverse/work/unzip/` | APK 解包（dex/assets/so，可再生） |
| `reverse/work/AndroidManifest.xml` | 解码后清单 |
| `reverse/work/jni_symbols_midea.txt` | libKwProtectSDK 的 60 个 Midea JNI 符号（v3 从 so 再生：`grep -ao 'Java_com_[A-Za-z0-9_]*' libKwProtectSDK.so \| sort -u`） |
| `reverse/work/urls_dex.txt` / `all_dex_strings.txt` | 全量 IOC 字符串 |
| 源码定位 | `EnvConfig.java`（四环境）、`SignUtils.java:36`（MAS HMAC 签名）、`MideaMasSignPolicy.java`（MUC MD5 签名）、`ServerUrls.java`（IoT 端点）、`IOTPWManager.java`/`IOTAES.java`/`IOTBase64.java`（密钥编码）、`InlandMasReqWrapper.java`（请求头/参数）、`PushTokenBinder.java`（push appId:secret） |
