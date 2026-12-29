# reverse/ — 逆向产物索引与迭代指南

> 维护规则：每次逆向迭代后更新本索引与 `REPORT.md`（主报告）。报告是唯一交付物，产物分"必备"与"可再生"两级。
> 样本指纹：`meiju_11.6.20.2.apk` · MD5 `f47b6e46f97802c7e1d9abcf6e8bdbc8` · SHA256 `f038f62997c5a0a52a5a0852c4e4a4d779c33dfc05c3952627ced0e9eb8a65a9`

## 0. 用途与红线

- **用途**：自有美的账号/设备的互操作开发（Home Assistant 本地控制集成 `custom_components/midea_smart_home`）。授权记录（授权人/范围/期限）待补——见 `REPORT.md` 缺口清单。
- **红线**：本目录的 APK、反编译源码（jadx-src/smali9/unzip）**不得**提交到公开仓库或外发；云端凭据（5 常量）已随上游开源仓库公开，不构成新增暴露，但报告引用的 native 地址/符号仅内部使用。分析验证一律不向生产接口重放。
- `.gitignore` 已忽略可再生的重型产物；本 README、两份报告、脚本与 JSON/Lua 存档可入库（自担合规评估）。

## 1. 目录结构

### 必备产物（交付集合，约 1 MB）

| 路径 | 内容 | 作用 |
|---|---|---|
| `REPORT.md` | **主报告 v3（完整版）**：云端鉴权/加密/端点 + 设备协议体系 + 实测校正 + 落地对照 | 唯一交付报告 |
| `REPORT-DEVICES.md` | 设备协议详细分析 v2+v3 勘误（水电统计/提示音/TTS） | 主报告 §7 的证据细节 |
| `iot_decode_verify.py` | 密钥解密链 Python 复现（自定义 AES S 盒/Base64/pwReplace） | D4 证据，`python iot_decode_verify.py` 可重跑 |
| `iot_sbox.json` / `enc_alphabet.json` | 自定义 S 盒 / 加密 Base64 表（根目录为唯一副本，work/ 副本已去重） | 复现脚本的数据依赖 |
| `work/lua_devices/lua_devices/*.lua` | 云端明文 Lua 协议 4 份：DB v92(38129929) / DB v88(385L0830) / DC v26(38207821) / E1 v31(76006450) | 设备协议字节级依据 |
| `work/T_0000_{DA,DB,E1}_dec.lua` | assets 内置 Lua 解密版 | 离线兜底/版本差异参照 |
| `work/AndroidManifest.xml` | 解码后清单 | 组件/权限证据 |
| `work/jni_symbols_midea.txt` | libKwProtectSDK 60 个 Midea JNI 符号（v3 再生） | j2c 保护面对照 |
| `work/urls_dex.txt` | IOC URL 清单 | 端点证据 |
| `work/dl_page.html` / `midea_index.js` / `midea_app_page.html` | 官网下载页快照 | 样本来源链路证据 |

### 可再生产物（约 1.2 GB，已 gitignore，可随时删除重生成）

| 路径 | 大小 | 再生方法 |
|---|---|---|
| `apk/meiju_11.6.20.2.apk` | 187 MB | §2.1 下载链路（校验 MD5/SHA256） |
| `work/unzip/`（dex/assets/lib） | 301 MB | `unzip apk/meiju_11.6.20.2.apk -d work/unzip` |
| `work/jadx-src/` | 359 MB | `work/tools/jadx/bin/jadx -d work/jadx-src apk/*.apk`（jadx.log 的 res/nUL.xml 告警为已知噪音） |
| `work/smali9/` | 89 MB | `java -jar work/tools/baksmali-2.5.2.jar d work/unzip/classes9.dex -o work/smali9`（加密类所在 dex） |
| `work/tools/`（jadx/baksmali 等） | 239 MB | 重新下载对应版本 |
| `work/all_dex_strings.txt` | 19 MB | `strings`/jadx 导出全量字符串 |
| `work/lua_devices.zip` | 280 KB | fetch diagnostics 原始导出（解压后即上面 lua_devices/） |

## 2. 再生与取证手册

### 2.1 APK 下载链路

官网二维码 → `iot4.midea.com.cn/downloads/app/index.html` → `POST https://mp-prod.smartmidea.net/mas/v5/app/proxy?alias=/meiju-web/v1/apisix/gray/app/getUpgradeStrategy`（body `{"os":"Android","iotAppId":"900","sourceType":"H5"}`）→ `packUrl` + `packMD5` 校验。

### 2.2 JNI 符号表再生

```bash
grep -ao 'Java_com_[A-Za-z0-9_]*' work/unzip/lib/arm64-v8a/libKwProtectSDK.so | sort -u > work/jni_symbols_midea.txt
```

### 2.3 新设备协议逆向 SOP（标准迭代流程）

1. HA 集成配置菜单 → **fetch diagnostics** 拉取设备属性/日志（含 SN8/type/version）。
2. 集成配置阶段已自动 luaGet 该设备 Lua（`cloud.py:622`，AES 解密后落 HA 配置目录）；从 fetch 导出或 HA `.storage` 中取出明文 Lua，**存档到 `work/lua_devices/lua_devices/`**（命名 `T0xXX_SN8.lua`）。
3. 字节级分析：`jsonToData`（下发构帧）、`dataType == 'xxxx'`（状态解析）、TLV/偏移表、查询分支（只匹配 `query["protocol"]`）。
4. 写映射 `custom_components/midea_smart_home/device_mapping/T0xXX.py`，加载自检，现场验证（先读后写、低风险值先试）。
5. 结论回填 `REPORT.md` §7/§8/§9 与本索引；必要时更新 `REPORT-DEVICES.md`。

### 2.4 版本对拍（App 升级后）

新版 APK 按 §2.1 下载 → `jadx -d work/jadx-src-<ver>` → `git diff --no-index` 只看 `com/midea/{base/http,iot/msmart,iot_common}` 业务包 → 重点核对 `SignUtils.java`、`EnvConfig.java`、`ServerUrls.java`、`IOTPWManager.java` 与 rodata 密钥是否变化 → 重跑 `iot_decode_verify.py`。

## 3. 报告版本历史

| 版本 | 日期 | 文件 | 要点 |
|---|---|---|---|
| v1 | 2026-08-20 | REPORT.md | 云端凭据/签名/端点 D4 还原 |
| v2 | 2026-08-24 | REPORT-DEVICES.md | 设备水电/提示音/TTS（云端 Lua 实证） |
| v3 | 2026-08-28 | REPORT.md（重写为完整版）+ REPORT-DEVICES.md 勘误 | 合并主报告；D9 04db 推送、385L0830 型号差异、EC/FA 新映射、落地对照、SHA256/环境快照、产物整理（去重/JNI 再生） |

对应集成基线：v1 ↔ 26.8.2 前 · v2 ↔ 26.8.3-b0 前 · v3 ↔ **26.8.3-b1（staging @ b57aa62）**。
