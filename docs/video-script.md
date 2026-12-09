# Demo Video Script — Long-Tail Lens (≤ 3 minutes)

Total runtime target: **2:45–2:55**. Record screen + voiceover (your own voice
is best; a TTS voice is acceptable). Upload to YouTube (unlisted is fine, link
must be viewable by anyone) or Loom, then paste the link into the Earn
submission form's "Demo video" field.

准备工作（录之前）：
- 终端窗口调大字体（18pt+），在项目目录里预先跑通一次命令确认网络正常。
- 打开两个浏览器标签页备用：本仓库的 GitHub 页面、`examples/bonk-report.md` 渲染页。
- 样例地址提前复制好：BONK `DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263`；新币 `5VfCasazMfZrh3yyvhGgnwtpfnjLcdV1jp2jPmcXbmDb`（录制当天也可以去 GeckoTerminal 的 new pools 现挑一个更新的）。

---

## 0:00–0:25 — The problem

**画面**：打开 GeckoTerminal 的 Solana new pools 页面，快速滚动——满屏几分钟内新建的池子。

**English voiceover:**
> "Thousands of new tokens launch on Solana every week. Most research tools only cover the top hundred coins — the long tail is where the scams and the gems both hide, and checking a token by hand means five tabs and twenty minutes. So I built an agent that does the whole due-diligence pass for you, from one address."

**中文说明**：这一段讲痛点：长尾代币没人覆盖、人工尽调慢。语速正常，滚动画面不用停。

## 0:25–1:05 — Run it on BONK (the known token)

**画面**：切到终端，粘贴并运行：
`python3 run.py DezXAZ8z7PnrnRJjz3wXBoRgixCa6xjnB7YaB1pPB263 --out examples/bonk-report.md`
等终端打出摘要（约 30–40 秒；录制时可以把等待部分剪掉或加速）。

**English voiceover:**
> "Give the agent any Solana token address. It queries the CoinGecko API and GeckoTerminal for price, market cap, liquidity and pool data, and reads the mint directly from Solana — checking whether the mint and freeze authorities are still active, verifying the supply on-chain, and measuring holder concentration. Then it writes a structured memo where every number is labelled with its source."

**中文说明**：强调三点：CoinGecko 数据、链上直读、每个数字标来源。终端摘要出现时停顿一下让观众看清 Risk 行。

## 1:05–1:45 — Walk through the report

**画面**：打开生成的 `bonk-report.md`（GitHub 渲染页或本地预览），从上往下慢慢滚：Key metrics 表 → Mint security → Risk flags → "Why is it moving?"。

**English voiceover:**
> "The memo grades the token's risk and shows its work. For BONK: mint and freeze authorities are revoked, liquidity is deep — but the agent still flags that 24-hour volume is nearly thirteen times the on-chain DEX liquidity, and its 'why is it moving' section points out the move is happening on below-average volume, so the price level is fragile. No invented numbers — if a data source doesn't answer, the memo says so."

**中文说明**：滚到 Risk flags 和 Why is it moving 两节时放慢。这段是评审看"数据是否真实"的核心镜头。

## 1:45–2:25 — Run it on a token that launched minutes ago

**画面**：回终端，运行第二个地址（新币）：
`python3 run.py 5VfCasazMfZrh3yyvhGgnwtpfnjLcdV1jp2jPmcXbmDb --out examples/new-token-report.md`
打开新报告，停在 Risk flags。

**English voiceover:**
> "Now the real test — a token whose pool was created minutes ago, with no CoinGecko listing at all. The agent still covers it, through CoinGecko's on-chain data, GeckoTerminal and Solana RPC. The verdict is very different: liquidity under twenty thousand dollars, every pool brand new, risk flagged high. Same agent, same checks — the long tail is exactly where they matter."

**中文说明**：两个样例的对比是全片卖点：一个成熟币、一个刚出生几分钟的币。数字以录制当天实际跑出的为准，口播里的金额可以现场改成屏幕上的数字。

## 2:25–2:55 — How it works + close

**画面**：切到 GitHub 仓库 README，滚过 "How CoinGecko API is used" 和 "How Solana is used" 两节，最后停在仓库首页顶部。

**English voiceover:**
> "Under the hood it's dependency-free Python: CoinGecko's API is the market-data backbone, Solana RPC is the ground truth, and the analysis layer turns raw data into flags and explanations a human can act on. Clone it, add your own CoinGecko key, and run it on any token — the README takes you from zero to a full memo in one command. Thanks for watching."

**中文说明**：收尾强调可复现性（评审会照着 README 跑）。说完停 2 秒再结束录制，总时长控制在 3 分钟内。

---

录制检查清单：
- [ ] 全程 ≤ 3:00（表单硬要求）
- [ ] 终端和报告里的地址、数字清晰可读
- [ ] 没有露出任何 API key（.env 不要打开；终端历史里也不要出现 key）
- [ ] 上传后把链接设为"知道链接的人可看"，自己用无痕窗口打开验证一次
