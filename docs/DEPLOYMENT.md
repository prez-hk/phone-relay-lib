# 部署指南：从零把一台安卓手机变成手机服务器

照着做，不需要懂原理也能跑通。全程约 20 分钟，只有「手机端初始化」需要你亲手操作手机，其余都在电脑上完成。

完成后的结构：

```
你的电脑 / 服务器
   │
   │  ① Tailscale (WireGuard 加密虚拟局域网, 100.x 内网 IP)
   ▼
安卓手机 ── ② Termux + OpenSSH (端口 8022, 像登录一台 Linux 服务器)
   │
   ├── ③ ADB 无线调试 ── 截图 / 界面元素 / 点击 / 滑动 / 输入 → 操作任意 App
   └── ④ Termux-API ──── 读取 SIM 卡收到的短信 → 提取验证码
```

四层的分工一句话：**Tailscale 找得到，Termux+SSH 进得去，ADB 动得了界面，SIM 收得到码。** 任意一层关掉，远程立刻失效，所以控制权永远在机主手里。

---

## 0. 准备清单

| 需要的东西 | 要求 |
|---|---|
| 安卓手机 | Android 11 或以上（无线调试最低要求），能插 SIM 卡 |
| SIM 卡 | 能正常收短信 |
| 电脑 | Windows / macOS / Linux 均可，下文命令以 Linux/macOS 为例，Windows 把 `adb`/`ssh` 换成 platform-tools 里的同名程序即可 |
| 账号 | 一个 Tailscale 账号（免费，用 Google/GitHub 登录），电脑和手机登录同一个 |
| 软件（手机） | Tailscale、Termux、Termux:API（后两个务必从 F-Droid 或 GitHub 下载，不要用应用商店的老版本） |
| 软件（电脑） | `adb`（Android platform-tools）、`ssh`、`tailscale`、`python3 >= 3.9` |

---

## 1. 手机基础设置（约 2 分钟）

1. 插 SIM 卡，连家里 WiFi，插上充电器 — 这台手机要 24 小时常开当服务器用
2. 设置 → 电池 → 找到 Tailscale / Termux，把电池优化设为「不受限制」，否则系统睡死后远程连不上
3. 设置 → 关于手机 → 连点「版本号」7 次，开启开发者模式

## 2. 第一层：Tailscale 组网（约 3 分钟）

**原理**：Tailscale 给每台设备发一个 `100.x.x.x` 的虚拟内网 IP，用 WireGuard 加密隧道互联。手机在 NAT 后面、在流量网络里都不影响，电脑永远用这个固定内网 IP 找到它，不需要公网 IP、不需要端口映射。

1. 手机装 Tailscale，登录（和电脑同一个账号），点 Connect，允许 VPN 权限
2. 电脑装 Tailscale 并登录同一账号：https://tailscale.com/download
3. 电脑上验证能找到手机：

```bash
tailscale status        # 列表里应能看到手机的名字和 100.x 地址
ping 100.x.x.x          # 换成手机的地址，能通 = 第一层完成
```

记下手机的 Tailscale 主机名（如下文用 `android-phone`）或它的 `100.x.x.x` 地址，后面都要填。

## 3. 第二层：Termux + SSH（约 5 分钟）

**原理**：Termux 在安卓上提供一个真正的 Linux 环境。在里面跑 OpenSSH 服务（默认端口 8022）后，电脑就能像登录服务器一样登录手机：跑命令、传文件、装工具，全程不用碰屏幕。

1. 手机装 Termux 并打开，逐行输入（或把仓库的 `scripts/setup_phone_termux.sh` 内容粘进去）：

```bash
pkg update -y
pkg install -y openssh termux-api
passwd          # 设一个 Termux 密码，只用一次：下一步装公钥后就不再需要它
sshd            # 启动 SSH 服务
whoami          # 记下输出的用户名，如 u0_a123，后面要填
```

2. 电脑把你的公钥装进手机（之后免密登录）：

```bash
ssh-copy-id -p 8022 -i ~/.ssh/id_ed25519.pub u0_a123@android-phone
# 没有 ssh-copy-id 时：先 ssh -p 8022 u0_a123@android-phone 登录，
# 在 Termux 里执行： mkdir -p ~/.ssh && 把公钥内容追加到 ~/.ssh/authorized_keys
```

3. 电脑验证：

```bash
ssh -p 8022 u0_a123@android-phone 'echo ok && uname -a'
# 输出 ok + 手机的内核信息 = 第二层完成
```

> 长期运行提示：想让手机重启后 SSH 自动恢复，可再装 Termux:Boot，把 `sshd` 写进 `~/.termux/boot/start-sshd`。本库的 `scripts/setup_phone_termux.sh` 已包含这一步。

## 4. 第三层：ADB 无线调试（约 5 分钟）

**原理**：ADB 是安卓官方调试通道。开启无线调试后，电脑能截图（看屏幕）、导出界面元素树（知道按钮在哪）、模拟点击/滑动/打字（做动作）。这不是截屏猜图，是读真实界面结构再操作。

1. 手机：设置 → 开发者选项 → 打开「无线调试」
2. 点进「无线调试」→「使用配对码配对设备」，屏幕会显示一个配对地址（如 `192.168.1.23:37123`）和 6 位配对码
3. 电脑执行配对（只需做一次）：

```bash
adb pair 192.168.1.23:37123 123456     # 地址和配对码换成手机屏幕上的
adb connect 192.168.1.23:5555          # 连接地址在无线调试主页面上显示
adb devices                            # 列表里状态是 device = 第三层完成
```

> 注意：配对地址的端口每次打开配对窗都会变，连接地址的端口相对固定；手机重启或关掉无线调试后，需要重新 `adb connect` 一次。

## 5. 第四层：短信验证码（约 2 分钟）

**原理**：登录/发布类操作常要短信验证码，码发到手机插的 SIM 卡上。装了 Termux:API 并授予短信权限后，Termux 里一条命令就能读到最近短信，库里的正则再把 4–8 位验证码提出来，验证码闭环就不用再找人要码。验证码只在内存里用于当次步骤，本库不存盘、不写日志。

1. 手机装 Termux:API（和 Termux 同一个来源：F-Droid / GitHub）
2. 设置 → 应用 → Termux → 权限 → 打开「短信」（有的系统要给 Termux:API 也开）
3. 通过 SSH 在手机上验证：

```bash
ssh -p 8022 u0_a123@android-phone 'termux-sms-list -l 3'
# 输出最近 3 条短信的 JSON = 第四层完成
```

## 6. 电脑端安装本库并配置（约 3 分钟）

```bash
git clone https://github.com/prez-hk/phone-relay-lib.git
cd phone-relay-lib
pip install -e .
cp examples/config.example.py config.py   # 按注释把四层地址填成你自己的
```

`config.py` 里只有四个关键值：Tailscale 主机名、Termux 用户名、SSH 端口（默认 8022）、ADB 连接地址，全部来自第 2–4 步的记录。

## 7. 一键体检：四层全绿才算部署完成

```bash
python examples/basic_usage.py
```

它会逐层打印检查结果：

- `network/tailscale ... reachable: True` — 第一层通
- `ssh/termux ... ok: True` — 第二层通
- `adb/ui ... ok: True` — 第三层通
- `sms/sim ... ok: True` — 第四层通

然后它会自动截一张手机屏幕图到 `screen.png` 并向上滑动一次。看到截图 = 你已经能远程看和操作这台手机了，部署完成。

## 8. 日常使用最小示例

```python
from phone_relay import PhoneRelay

phone = PhoneRelay("android-phone", "u0_a123", "192.168.1.23:5555")
phone.adb.start_app("com.ss.android.ugc.aweme")  # 打开抖音
phone.adb.capture_screen("now.png")              # 看现在播什么
phone.adb.swipe_up()                             # 下一条（默认真人节奏）
code = phone.sms.wait_for_code(timeout=120)      # 等一条验证码短信
```

## 故障排查

| 现象 | 卡在哪一层 | 怎么修 |
|---|---|---|
| `tailscale status` 里没有手机 | ① 网络 | 手机上打开 Tailscale 确认已连接、与电脑同一账号 |
| ping 不通 100.x | ① 网络 | 两边都重启 Tailscale；确认手机没开省电把 Tailscale 杀了（回第 1 步关电池优化） |
| ssh 连接超时 / 拒绝 | ② SSH | 手机上打开 Termux 重新执行 `sshd`；确认用户名、8022 端口、主机名没填错 |
| ssh 反复要密码 | ② SSH | 公钥没装对：检查手机 `~/.ssh/authorized_keys` 里是电脑的 `.pub` 内容，且权限正确 |
| `adb devices` 是 offline / 空 | ③ ADB | 手机开发者选项里关掉再打开无线调试，重新 `adb connect`；重启后也要重连 |
| `adb pair` 失败 | ③ ADB | 配对码和配对端口要用配对窗里当前显示的那一组，关掉配对窗即失效 |
| `termux-sms-list` 报错 / 空 | ④ 短信 | Termux:API 没装或短信权限没给；两个 App 必须同源安装（都 F-Droid 或都 GitHub） |
| 截图是黑屏 | ③ ADB | 当前 App 禁止截屏（如银行类、视频 DRM 页面），这是 App 的限制，不是部署问题 |
| 操作一会儿就断 | 电源 | 插电、关电池优化、Termux 里执行 `termux-wake-lock` 保持唤醒 |

## 安全清单（部署完逐项确认）

- [ ] SSH 已改公钥登录，`passwd` 设的初始密码只在装公钥时用过
- [ ] Tailscale 账号开了两步验证；不在用的设备及时从 Tailscale 后台移除
- [ ] 无线调试、短信权限只给这一台专用机，不要在主力机上这样配
- [ ] 手机锁屏密码已设置，手机本身丢了，别人也进不了 Termux
- [ ] 明白边界：关掉 Tailscale / 无线调试 / 拔电，远程立即失效 — 这是设计，不是故障

## 这套方案做不到什么（先说清）

- 不能绕过任何权限、验证码或平台风控 — 验证码是读你自己 SIM 卡收到的短信，不是破解
- App 内自动化靠官方调试通道，节奏必须克制：库默认真人节奏，批量机械行为会被平台检测，对账号不安全
- iOS 不适用：没有 Termux / ADB 等价通道
