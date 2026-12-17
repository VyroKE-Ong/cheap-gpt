# Codex 修复指南：官方账号 + 第三方中转 + opencodex

给在 **Mac 或 Windows** 上用 **ChatGPT 桌面版里的 Codex** 的新手。如果你买过别人卖的"Pro 激活卡密 / 账户管理工具"，又装了 [opencodex](https://github.com/lidge-jun/opencodex)，Codex 很可能出现下面这些问题。

每个问题都写了：**你看到的现象**、**真正的原因**、**一段可以直接复制给 AI（Claude Code、Codex 等）的提示词**。不会写代码也没关系，复制提示词让 AI 去做就行。

> 先看这里
> - 卖家给的"Pro"一般不是官方账号，只是一把**中转密钥**（中转站地址 + 卡密）。你的请求会经过卖家的服务器。它不受 OpenAI 保护，随时可能失效或被限速。
> - 绝对不要把密钥、密码贴进聊天框，也不要让 AI 把密钥打印出来。需要导入密钥时，**自己在终端里操作**。
> - 让 AI 改任何文件之前，先让它备份。下面每段提示词都已经写了这一条。

## 最快用法：把整个仓库交给 AI

不想一条条看？把下面这段复制给 Claude Code（推荐）或 Codex。**不要只发链接**：只给链接，AI 可能把所有修复都做一遍，连你电脑上没有的问题也改。这段话会让它先检查、只修真的存在的问题。

```text
请阅读这个修复指南：https://github.com/VyroKE-Ong/cheap-gpt （README.md 和 scripts/patch-pro-persistent.py）。
我用的是 <Windows 11 / Mac>。如果是 Windows，请把指南里的 Mac 路径和命令换成 Windows 的做法（PowerShell）。

规则：
1. 先只读检查我的电脑，逐条告诉我问题 1–9 哪些在我这里真的存在、哪些不存在。这一步什么都不要改。
2. 等我确认后，只修存在的问题，一次修一个。每次改文件前先备份。
3. 不要打印任何密钥或 token。需要导入密钥时，给我命令，我自己运行。
4. 装后台任务（Mac 的 launchd / Windows 的任务计划程序）之前先问我。
5. 每修完一个就验证，最后告诉我改了什么、备份在哪里。
```

**这几步 AI 替你做不了，要你自己来：**
- 官方 ChatGPT 账号登录（问题 1）：AI 给你链接和验证码，你自己在浏览器登录。
- 导入中转密钥：你自己运行命令，密钥不要出现在聊天里。
- 完全退出再打开 ChatGPT：Mac 按 Cmd+Q；Windows 在托盘图标右键退出，只关窗口不算。

**要注意的：**
- Windows 的步骤是按 Mac 的做法对应过去的，没有在 Windows 上实测过。所以上面的提示词要求 AI 先检查再动手。
- Windows 上"防止 Persistent 被冲掉"要靠任务计划程序。这一步没装好的话，opencodex 刷新模型列表后 Persistent 会消失，需要手动再跑一次脚本。
- 如果坏掉的正好是 Codex 本身，就让 Claude Code 来修，不要让 Codex 修自己。

### Windows 用户先看

下面的提示词是按 Mac 写的。在 Windows 上用时，**在每段提示词最前面加上这一句**再复制给 AI：

```text
我用的是 Windows，不是 Mac。下面提示词里的 Mac 路径和命令，请你先换成 Windows 上对应的做法再执行（用 PowerShell），不确定的路径先查清楚再动手，不要猜。
```

AI 会按下表去换。你自己看也有用：

| 提示词里写的（Mac） | Windows 上对应的 |
|---|---|
| `~/.codex/`、`~/.opencodex/` | `%USERPROFILE%\.codex\`、`%USERPROFILE%\.opencodex\`（在 PowerShell 里是 `$HOME\.codex\`） |
| `/Applications/ChatGPT.app/.../codex` | 先运行 `where.exe codex` 找；找不到就在 ChatGPT 的安装目录里搜 `codex.exe`；还没有就 `npm install -g @openai/codex` |
| `codex exec ... </dev/null` | PowerShell 里写成 `$null \| codex exec ...`（防止它卡住等输入） |
| `python3` | `py` 或 `python` |
| launchd 后台任务（问题 3） | “任务计划程序”定时任务，或者开机自启的 PowerShell `FileSystemWatcher` 脚本 |
| Cmd+Q 完全退出 ChatGPT | 右下角托盘里的 ChatGPT 图标右键 → 退出。只点窗口右上角的 × 不算退出 |
| 终端 | PowerShell 或 Windows Terminal |

说明：Windows 这部分是按两边的对应关系写的，作者没有在 Windows 上逐条实测过。路径以你电脑上实际看到的为准。

---

## 目录

1. [Codex 用的不是我的官方账号](#问题-1codex-用的不是我的官方账号)
2. [中转的模型（pro/...）在模型列表里看不到](#问题-2中转的模型在模型列表里看不到)
3. [中转模型没有 Persistent（∞）模式，或者加了又消失](#问题-3中转模型没有-persistent-模式或者加了又消失)
4. [ultra / persistent 是不是真的？](#问题-4ultra--persistent-到底是不是真的)
5. [原版 `$imagegen` 生图技能不见了，只剩第三方生图](#问题-5原版-imagegen-生图技能不见了只剩第三方生图)
6. [AI 说"managed ImageGen isn't available"，要我配 OPENAI_API_KEY](#问题-6ai-说-managed-imagegen-isnt-available)
7. [切换登录后插件显示"未安装"](#问题-7切换登录后插件显示未安装)
8. [中转报 429 / 突然很慢](#问题-8中转报-429--突然很慢)
9. [`/goal` 用不了：DeepSeek 等中转模型没有 Persistent](#问题-9goal-用不了deepseek-等中转模型没有-persistent)
10. [选模型速查表](#选模型速查表)

---

## 问题 1：Codex 用的不是我的官方账号

**现象**
- 你有自己的 ChatGPT Plus / Pro，但 Codex 显示的额度、模型、插件都不对。
- `~/.codex/auth.json` 里是 `"auth_mode": "apikey"`，而不是 `chatgpt`。

**原因**
卖家的"账户管理"工具把 Codex 的登录换成了中转密钥模式。它会改 `~/.codex/auth.json`，并在 `~/.codex/config.toml` 里加一行 `model_provider = "..."`，指向卖家的中转站。从那以后 Codex 所有请求都走卖家，不走你的官方账号。

**解决思路**
官方账号做主登录；卖家的中转改成在 opencodex 里当一个**额外的** provider（模型名带 `pro/` 前缀）。两个可以同时用。

**复制给 AI 的提示词**

```text
我的 Mac 上 ChatGPT 桌面版里的 Codex 现在没有用我自己的官方 ChatGPT 账号，而是被第三方"账户管理工具"切成了中转密钥模式。请帮我改回官方账号做主登录，同时保留中转作为 opencodex 里的一个额外 provider。

要求：
1. 先只读检查，不要改：~/.codex/auth.json 的 auth_mode（只说字段名和类型，绝对不要打印任何密钥或 token 的值）、~/.codex/config.toml 里的 model_provider、[model_providers.*] 和 openai_base_url、~/.opencodex/config.json 里有哪些 providers。把结论告诉我。
2. 改任何东西之前，先备份：把 auth.json 复制成 auth.relay-backup.json，把 config.toml 复制成 config.toml.backup。
3. 在 config.toml 里注释掉 model_provider 那一行，不要删，旁边写明原因。
4. Codex 命令行在 /Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex（Windows 上先用 where.exe codex 找）。用它的 `login --device-auth` 做官方登录：在终端里运行，把网址和验证码给我，由我自己在浏览器登录。你不要碰我的密码。
5. 在 ~/.opencodex/config.json 加一个 provider（例如叫 pro），adapter 用 openai-responses，baseUrl 用备份里 [model_providers.*] 的中转地址，authMode 用 key。
6. 中转密钥由我自己导入：给我一条用管道从备份文件读密钥的 `ocx account add-key pro --label ...` 命令，我自己在终端里粘贴运行。密钥不要出现在命令参数或聊天记录里。
7. 最后验证：`codex login status` 显示 ChatGPT 登录；用 `codex exec -m <官方模型>` 和 `codex exec -m pro/<模型>` 各发一句话，都要有回复。全部完成后，告诉我改了哪些文件、备份在哪里。
```

---

## 问题 2：中转的模型在模型列表里看不到

**现象**
`ocx provider test pro` 显示已连接，但 Codex 的模型选择器里没有 `pro/...`。

**原因**
Codex 的模型列表来自 `~/.codex/opencodex-catalog.json` 和 `~/.codex/models_cache.json`。新加的 provider 要等 opencodex 同步进这两个文件，而且 ChatGPT 要**完全退出再打开**才会读新的列表。

**复制给 AI 的提示词**

```text
我在 opencodex 里加了一个 provider（叫 pro），`ocx provider test pro` 能连上，但 Codex 桌面版的模型列表里看不到 pro/ 开头的模型。请帮我：
1. 用 `ocx models live` 确认 pro/ 的模型确实在 opencodex 里。
2. 运行 `ocx sync`，再检查 ~/.codex/opencodex-catalog.json 和 ~/.codex/models_cache.json 里有没有 pro/ 的条目（只统计数量和名字）。
3. 告诉我需要完全退出 ChatGPT 再打开（Mac 按 Cmd+Q；Windows 在托盘图标右键退出）。不要在我没同意的情况下强制关掉我的 app。
不要打印任何密钥。
```

---

## 问题 3：中转模型没有 Persistent 模式，或者加了又消失

**现象**
- 官方的 `GPT-6.3-Astra` 有 Persistent（∞），`pro/gpt-6.3-astra` 没有。
- 或者之前加上了，过一阵子自己消失了。

**原因**
1. opencodex 给中转模型用的是一个**通用模板**：提示词只有一句 "You are a helpful coding assistant."，上下文更短，也没有 Persistent 那一档。
2. Persistent 真正起作用的是官方 Astra 配置里那段"坚持做完，24 小时预算"的指令，加上时钟工具。只把"persistent"加进档位列表**是假的**：选得出来，但模型收不到那段指令。
3. opencodex 有 `catalog-auto-refresh`：模型列表一变就重写这两个文件，手动加的东西会被冲掉。它还会自己更新。

**解决思路**
把官方 Astra 的整条配置复制给 `pro/gpt-6.3-astra`，只保留 pro 自己的名称和路由信息。再装一个后台任务（Mac 用 launchd，Windows 用任务计划程序），文件一被重写就自动补回。

**复制给 AI 的提示词**

```text
我想让 Codex 里的 pro/gpt-6.3-astra（opencodex 中转）和官方的 gpt-6.3-astra 一样，有真正的 Persistent 模式，而且不会被 opencodex 自动刷新冲掉。

请这样做：
1. 先备份 ~/.codex/opencodex-catalog.json 和 ~/.codex/models_cache.json。
2. 比较这两个文件里 "gpt-6.3-astra" 和 "pro/gpt-6.3-astra" 的条目，告诉我差在哪些字段。
3. 写一个 Python 脚本 ~/.codex/patch-pro-persistent.py：把 gpt-6.3-astra 的条目整条复制给 pro/gpt-6.3-astra，但保留 pro 自己的 slug、display_name、description、priority 和 opencodex_* 字段。不要复制 service_tiers、additional_speed_tiers、use_responses_lite、comp_hash，这几项中转可能不支持。脚本只在内容有变化时才写文件，并且用临时文件加 os.replace 原子写入。
4. 连跑两次，第二次应该显示"无需更改"。
5. 装一个后台任务，这两个文件一变就运行这个脚本：Mac 用 launchd LaunchAgent 的 WatchPaths；Windows 用任务计划程序（登录时启动一个用 FileSystemWatcher 监视这两个文件的 PowerShell 脚本，或者每分钟跑一次脚本）。日志写到 ~/.codex/log/。装之前先让我确认。
6. 验证：在本地起一个简单的 HTTP 抓包服务器，用 `codex exec -c 'openai_base_url="http://127.0.0.1:端口/v1"' -m 模型 -c 'model_reasoning_effort="persistent"' "say hi" </dev/null` 分别抓官方和 pro 的请求体。确认两边都有 "Be extremely persistent" 那段指令和时钟提醒。注意 codex exec 一定要加 </dev/null，否则会卡住等输入。
7. 告诉我需要完全退出再重开 ChatGPT，以及怎么卸载这个后台任务。
```

> 注意：这只能让**发给中转的请求内容**和官方一样。中转站在服务器那边怎么处理，你看不到；中转自己的限速也还在。

---

## 问题 4：ultra / persistent 到底是不是真的

这些是实际抓包看到的结果，不是猜的：

| 你选的 | 官方 Astra | pro/ 中转 Astra | Claude（经 opencodex） |
|---|---|---|---|
| low / medium / high / max | 原样发出 | 原样发出 | 原样发出 |
| **ultra** | 实际发 **xhigh**，加自动派子代理 | 实际发 max，加自动派子代理 | 实际发 max，加自动派子代理 |
| **persistent** | 思考参数发 `disabled`，加 24 小时"坚持做完"指令和时钟 | 按问题 3 修好后和官方一样；没修就是假的 | 假的：opencodex 丢掉 `disabled`，Claude 用默认强度思考 |

要点：
- **ultra 不会比 max 想得更多。** 它是 max 级（官方 Astra 上甚至只是 xhigh）的思考，再加上自动拆任务派子代理。单个难题想要最深的思考，选 **max**。
- 想要真正的 Persistent，用**官方 Astra**，或者按问题 3 修好的 pro Astra。

**复制给 AI 的提示词（想自己验证时用）**

```text
请帮我验证 Codex 在不同思考等级下实际发给上游的参数。在本地起一个只记录请求体的 HTTP 服务器（返回 400 即可），然后对每个模型、每个等级（low、max、ultra、persistent）运行：
codex exec --skip-git-repo-check -c 'openai_base_url="http://127.0.0.1:端口/v1"' -m <模型> -c 'model_reasoning_effort="<等级>"' "say hi" </dev/null
记录请求体里的 reasoning 字段，以及 persistent 时多出来的 developer 消息。最后用表格告诉我结果。不要记录或打印 Authorization 头。
```

---

## 问题 5：原版 `$imagegen` 生图技能不见了，只剩第三方生图

**现象**
- 技能列表里没有 `imagegen`，只有卖家的 `openai-codex-image-skills`，或者别人帮你做的 `$image-gen`。
- 生图走的是卖家的中转。切回官方登录之后，还报"未找到图片 Provider 凭据，请检查 auth.json"。

**原因**
卖家的安装程序在装它自己的生图技能时，**删掉了** Codex 自带的 `~/.codex/skills/.system/imagegen`。它还把自己设成遇到生图请求就自动抢着用。Codex 本体里仍然带着原版技能，只是不会自己装回来。

**复制给 AI 的提示词**

```text
我的 Codex 里原版的 $imagegen 生图技能不见了，现在生图走的是第三方卖家的技能。我要用原版的生图（Codex 内置的 image_gen 工具，走我自己的官方账号额度）。

请这样做：
1. 检查 ~/.codex/skills/.system/ 下有没有 imagegen；查看 ~/.codex/skills/ 下的第三方生图技能，以及 ~/.codex/config.toml 里对应的 [mcp_servers.*]。
2. 恢复原版：把 ~/.codex/skills/.system/.codex-system-skills.marker 移到备份位置，然后运行一次 `codex debug prompt-input "hi" </dev/null`。Codex 会重新安装自带的系统技能。确认 .system/imagegen/SKILL.md 回来了。
3. 关掉第三方生图，但不要删文件：先备份 config.toml；在那个第三方 MCP 段里加 enabled = false；在文件末尾加
   [[skills.config]]
   path = "<第三方技能的 SKILL.md 绝对路径>"
   enabled = false
4. 再跑一次 `codex debug prompt-input`，确认技能列表里只有 imagegen，没有第三方生图技能。
5. 验证：用 `codex exec -m gpt-6-luna "Use $imagegen to generate one image of a teapot" </dev/null`，生成的图应该出现在 ~/.codex/generated_images/。
6. 告诉我需要完全退出再重开 ChatGPT。以后再运行卖家的工具，可能又会被删掉，到时候重复这些步骤。
```

---

## 问题 6：AI 说 "managed ImageGen isn't available"

**现象**
做项目时 Codex 说 *managed ImageGen isn't available in this session*，还叫你配置 `OPENAI_API_KEY`。

**原因**
你选的模型**没有图片输入**，所以 Codex 不给它生图工具。常见的是名字以 `OpenAI/` 开头的模型。那通常**不是官方 OpenAI**，而是之前装的另一个第三方中转，在 Codex 的设置里被标成了只支持文字。

**解决**
在同一个对话里打开模型选择器，换成下面任何一个，然后发"继续"：
- `GPT-6.3-Astra`（**没有前缀**的才是你的官方账号）
- `pro/gpt-6.3-astra`
- `anthropic/claude-opus-5-5` 等 Claude 模型

**不要**照它说的去配 `OPENAI_API_KEY`，那是另一条非原版的路。

**复制给 AI 的提示词（想确认某个模型能不能生图）**

```text
请帮我确认 Codex 里哪些模型能用原版生图工具。对每个模型运行：
codex exec --skip-git-repo-check -m <模型> -c 'model_reasoning_effort="low"' 'In exec run exactly: text("IMG="+ALL_TOOLS.filter(t=>/^image_gen/.test(t.name)).map(t=>t.name).join(",")). Reply with that output only.' </dev/null
有 image_gen__imagegen 的模型就能生图。再读 ~/.codex/models_cache.json，告诉我每个模型的 input_modalities，以及 ~/.opencodex/config.json 里每个带前缀的 provider 实际指向哪个域名（不要打印密钥）。
```

---

## 问题 7：切换登录后插件显示"未安装"

**现象**
换了登录方式之后，之前装的插件在 Codex 里显示未安装，或者它的技能不加载。

**复制给 AI 的提示词**

```text
我的 Codex 切换登录后，有些插件显示未安装。请用 Codex 命令行（Mac 在 /Applications/ChatGPT.app/Contents/Resources/codex-cli/bin/codex，Windows 用 where.exe codex 找）的 `plugin list` 列出插件状态，对显示未安装但 config.toml 里有 marketplace 的插件运行 `plugin add <名字>@<marketplace>` 重新安装，再用 `codex debug prompt-input "hi" </dev/null` 确认它们的技能出现在技能列表里。
```

---

## 问题 8：中转报 429 / 突然很慢

**原因**
429 是中转站在限速，不是你的电脑坏了。卖家的卡密通常有并发和额度限制，长时间的 Persistent 任务最容易撞上。

**能做的**
- 长任务改用官方账号的模型。
- 用 `ocx logs --provider pro --json` 看具体报错。
- 额度和续费问题只能找卖家。

---

## 问题 9：`/goal` 用不了：DeepSeek 等中转模型没有 Persistent

**现象**
想在 DeepSeek（或别的中转模型）上用 `/goal`，但思考等级里没有 Persistent，`/goal` 也开不起来。

**原因**
Codex 的 `/goal` 靠 Persistent 模式工作。opencodex 给中转模型的配置里没有 Persistent 这一档，也没有那段"坚持做完"的指令和时钟工具。

**解决思路**
和问题 3 类似，但**只补 Persistent 需要的三样东西**：Persistent 档位、persistent 指令、clock 工具。DeepSeek 自己的提示词和 1M 上下文保持不变。注意：provider 的名字可能会被改（例如从 `DeepSeek/` 变成 `chinese-model/`），所以要按模型名匹配，不要按 provider 名。

**复制给 AI 的提示词**

```text
我想在 Codex 里给 DeepSeek 模型（名字里有 deepseek-v4-pro 或 deepseek-v4.1-flash 的，不管前面的 provider 叫什么）加上真正的 Persistent 模式，这样才能用 /goal。

请这样做：
1. 先备份 ~/.codex/opencodex-catalog.json 和 ~/.codex/models_cache.json。
2. 写（或扩展问题 3 的）脚本：从官方 gpt-6.3-astra 条目里只复制三样给这些 DeepSeek 条目：supported_reasoning_levels 里 effort 为 persistent 的那一档；model_messages 里的 persistent_turn_budget 和 persistent_instructions；experimental_supported_tools 里加 clock。其它字段都不要动。按 "/" 后面的模型名匹配，不要按 provider 名。只在有变化时写文件，用临时文件加 os.replace 原子写入。
3. 连跑两次，第二次应该显示无需更改。
4. 让后台任务（Mac 用 launchd，Windows 用任务计划程序）在这两个文件变化时自动运行这个脚本，装之前先让我确认。
5. 用本地抓包服务器验证：codex exec -c 'openai_base_url="http://127.0.0.1:端口/v1"' -m <DeepSeek 模型> -c 'model_reasoning_effort="persistent"' hi </dev/null，请求里要有 "Be extremely persistent" 和 clock 工具。注意请求体可能是 zstd 压缩的，要先解压。
6. 告诉我需要完全退出再重开 ChatGPT，并新开对话。
```

> 注意：Persistent / `/goal` 模式下 Codex 发的思考等级是 `disabled`，opencodex 会丢掉它，所以 DeepSeek 在 `/goal` 里用的是默认思考强度，不是 max。"坚持做完"是真的，每一步的思考深度不是最高。

---

## 选模型速查表

| 模型名 | 走哪里 | 能生图 | 真 Persistent |
|---|---|---|---|
| `GPT-6.3-Astra`（无前缀） | 你的官方账号 | ✅ | ✅ |
| `pro/gpt-6.3-astra` | 卖家中转 | ✅ | ✅（按问题 3 修好后） |
| `anthropic/claude-opus-5-5` | 你的 Claude 订阅（经 opencodex） | ✅（图用官方账号额度） | ❌ |
| `OpenAI/...` | 通常是第三方中转 | ❌ | ❌ |
| DeepSeek（`.../deepseek-v4-pro`、`.../deepseek-v4.1-flash`） | 第三方中转 | ❌（只支持文字） | ✅（按问题 9 修好后，默认思考强度） |

改完配置后，**一律完全退出 ChatGPT 再打开**（Mac：Cmd+Q；Windows：托盘图标右键退出），新开对话才会生效。

---

## 免责声明

这份指南是一个用户整理的经验，与 OpenAI、Anthropic、opencodex 都没有关系。第三方中转有安全和账号风险，请自行判断。文中提到的模型名和版本以你自己电脑上看到的为准。
