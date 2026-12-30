# phone-relay-lib

把一台插卡安卓手机，变成一台可以被远程安全操控的「手机服务器」的原理库。

> 一句话总结：**Tailscale 负责「找得到」，Termux + SSH 负责「进得去」，ADB 负责「动得了界面」，SIM 卡负责「收得到码」。** 四层凑齐，手机才真正可用。

本仓库是 Shen（Prez）安卓手机中继方案的原理实现：不是某个 App 的外挂，也不是绕过权限的工具。所有敏感权限（无线调试、短信读取）都必须由机主在手机上亲手开启，机主关掉任意一层，远程立刻进不去。

> **想直接部署？看 [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)** — 从零开始的分步指南：准备清单、手机端初始化、电脑端安装、四层逐层验证命令、故障排查表和安全清单，照着做约 20 分钟跑通。

```
电脑/服务器 ──① Tailscale(WireGuard)──▶ 安卓手机
                                          ├─ ② Termux+SSH(8022) 跑命令/传文件
                                          ├─ ③ ADB无线调试 截图/点击/滑动/输入
                                          └─ ④ Termux-API 读SIM短信 → 验证码
```

## 四层原理

### 第一层：网络怎么通 — Tailscale

你、你的电脑、这台手机平时不在同一个网络里，互相找不到。

- Tailscale 给每台设备发一个虚拟内网 IP（100.x.x.x）
- 用 WireGuard 加密隧道把设备组进同一张「虚拟局域网」
- 不管手机在家里 WiFi 后面还是插卡走流量，在这张网里都能直达，数据全程加密，外人进不来
- 代码对应：`phone_relay.network` — 解析 Tailscale 主机名 / 100.x 地址、检查在线状态

### 第二层：怎么在手机上干活 — Termux + SSH

Termux 是安卓上的 Linux 环境，相当于给手机开了一个服务器入口。

- 在 Termux 里装 OpenSSH 后，远程可以像登录一台服务器一样登录手机
- 执行命令、装工具、跑脚本、传文件，全程不用碰手机屏幕
- 手机插电常开 + 关掉电池优化，它就是一台 24 小时在线的小服务器
- 代码对应：`phone_relay.ssh` — 通过 SSH 在 Termux 里执行命令 / 传文件
- 手机端一键初始化：`scripts/setup_phone_termux.sh`

### 第三层：怎么操作 App 界面 — ADB 无线调试

这是关键一层。ADB 是安卓官方调试通道，本来给开发者测试 App 用。

手机打开「开发者选项 → 无线调试」并完成配对后，远程可以：

- 截图，看屏幕上正在显示什么（`capture_screen`）
- 抓取界面元素树，定位按钮 / 输入框在哪（`dump_ui`）
- 模拟手指点击、滑动、打字（`tap` / `swipe` / `input_text`）
- 打开指定 App（`start_app`）

刷视频 = 打开 App → 截图看内容 → 滑动换下一条；回评论 = 找到评论框 → 打字 → 点发送。
和手指操作的区别只是执行者不同，所以库里内置 **真人节奏**（`phone_relay.human`）：随机停顿、滑动距离抖动。节奏克制既是体验问题，也是账号安全问题 — 平台有反自动化检测，太机械容易触发风控。

代码对应：`phone_relay.adb`

### 第四层：验证码怎么闭环 — SIM 卡

抖音、闲鱼等登录 / 发布时的短信验证发到手机插的这张卡上。

- 手机收到短信后，通过 Termux-API（`termux-sms-list`，需机主授予短信权限）可以读到最近短信
- 库里用正则从短信里提取 4-8 位验证码，只提取、不落盘存储
- 代码对应：`phone_relay.sms` — `list_sms()` / `extract_code()` / `wait_for_code()`

## 边界（写进库的设计约束）

- 手机关机、断网，或关掉 Tailscale / 无线调试，远程立刻失效 — 控制权始终在机主手里
- 每个敏感权限都是机主在手机上亲手开的，本库不提供任何绕过权限、绕过验证码、绕过平台风控的方法
- 验证码只在内存中用于当次登录步骤，不写入日志、不持久化
- 自动化默认按真人节奏限速，调用方不要把延迟设为 0 去批量刷行为

## 安装

```bash
pip install -e .
# 电脑端还需要：adb (Android platform-tools)、ssh、tailscale CLI
```

## 快速上手

```python
from phone_relay import PhoneRelay

phone = PhoneRelay(
    tailscale_host="android-phone",   # Tailscale 主机名或 100.x 地址
    ssh_user="u0_a123",               # Termux 用户名 (手机上 whoami 查看)
    ssh_port=8022,                    # Termux OpenSSH 默认端口
    adb_serial="192.168.1.23:5555",   # 无线调试地址 (首次需 adb pair 配对)
)

phone.check_layers()          # 四层逐层体检：网络 / SSH / ADB / 短信
phone.adb.start_app("com.ss.android.ugc.aweme")
shot = phone.adb.capture_screen("screen.png")
phone.adb.swipe_up(human_paced=True)   # 真人节奏滑动
code = phone.sms.wait_for_code(sender_hint="抖音", timeout=120)
```

更多示例见 `examples/`：

- `examples/basic_usage.py` — 四层体检 + 截图 + 滑动
- `examples/douyin_browse.py` — 按真人节奏刷视频的最小示例（只演示动作组合，不含批量/营销行为）

## 手机端初始化（只做一次，机主操作）

1. 插卡、连 WiFi、插电常开，关闭电池优化
2. 装 Tailscale，登录与电脑相同的账号
3. 装 Termux（F-Droid / GitHub 版本，不要应用商店老版），在 Termux 里运行 `scripts/setup_phone_termux.sh`
4. 设置 → 开发者选项 → 打开「无线调试」，完成一次 ADB 配对

## 目录结构

```
src/phone_relay/
  network.py   # 第一层：Tailscale 解析与在线检查
  ssh.py       # 第二层：Termux SSH 执行
  adb.py       # 第三层：ADB 截图 / 界面树 / 点击 / 滑动 / 输入
  sms.py       # 第四层：短信读取与验证码提取
  human.py     # 真人节奏：随机停顿与动作抖动
  client.py    # PhoneRelay：四层组合门面 + check_layers 体检
scripts/
  setup_phone_termux.sh   # 手机 Termux 一键初始化 (openssh + termux-api)
examples/
tests/
```

## License

MIT
