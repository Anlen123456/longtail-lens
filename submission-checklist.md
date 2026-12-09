# 提交清单 — Long Tail 黑客松 · AI Agents 赛道

**赛事**：Long Tail: AI Agents with Coingecko Data（Superteam Earn）
**提交截止**：2026-12-15 23:59 UTC = **北京时间 2026-12-16 07:59**
**结果公布**：2026-12-22
**奖金**：1st $3,000 / 2nd $2,000 / 3rd $1,250 USDC（4th、5th 为 CoinGecko API 订阅，非现金）
**现状参考**：listing 页显示已有约 313 份提交（2026-12-09 数据）。FAQ 已确认研究报告类智能体属于本赛道（"Research, monitoring and reporting agents are just as welcome"）。

---

## 一、你要做的操作（按顺序）

### 1. Superteam Earn 账号 ✅ 已完成
- 已注册：用户名 **@purple-christian-47**（显示名 joy Alen）。
- 提交前确认一次：个人资料里已绑定你的 Solana 钱包地址（Phantom）——奖金 USDC 打到这个地址，别填错。

### 2. 领 CoinGecko Analyst key（⚠️ 单独死线：12月12日 23:59 UTC = 北京时间 12月13日 07:59）
- 表单：**https://tally.so/r/4arjxO**（也在 listing 页 "How to get started" 第 1 步和 FAQ 里）
- 表单要填：邮箱（key 发到这里）、姓名、**Superteam Earn 个人主页链接**（必填，先打开自己主页复制）、X handle（选填）、GitHub 主页链接（选填）、居住国家（必填，按实填）。
- key 通过邮件发放，Analyst 套餐，有效期到 **2026-12-31**。
- 拿到后：在项目本地 `.env` 里填 `COINGECKO_API_KEY=<你的key>`、`COINGECKO_API_PLAN=pro`。**不要把 key 发给任何人、不要截图、不要提交进 GitHub**（官方明文：泄露 key 直接取消资格）。填好后告诉我，我用带 key 的模式重跑两份样例报告（能解锁长尾代币的 CoinGecko 链上数据和 top holders 持仓集中度）。

### 3. GitHub 仓库
- 用你的 GitHub 账号新建一个 **public** 仓库（名字建议 `longtail-lens` 或 `solana-dd-agent`）。
- 把本目录全部文件推上去（`.env` 已被 .gitignore 排除，推之前确认仓库里没有 .env 和任何 key）。
- 打开仓库首页确认 README 渲染正常、三张截图能显示。

### 4. 演示视频（≤ 3 分钟）
- 脚本在 `docs/video-script.md`（英文口播稿 + 中文操作说明，按时间轴排好）。
- 录制：屏幕录制 + 配音，运行两个样例代币各一次。
- 上传到 YouTube（或 Loom），链接设为公开/知道链接可看，自己用无痕窗口验证能打开。

### 5. 在 Earn 提交（截止北京时间 12月16日 07:59，建议提前一天交）
- 打开 https://superteam.fun/earn/listing/long-tail-ai-agents-with-coingecko-data/ → 点 **Submit Now**。
- 表单字段逐项填法见第二节，英文文案已全部写好，直接粘贴。

### 6.（选填）发推
- 发一条 build-in-public 推文介绍项目，带上仓库链接，tag **@coingecko_api** 和 **@superteam**。
- 把推文链接填进表单的选填项 Tweet Link。

---

## 二、提交表单字段逐项（已核实）+ 可粘贴文案

### 必填项

**1. Link to your Submission**（最有用的链接）
→ 填 GitHub 仓库链接（本项目无 UI，官方说明无 UI 的智能体就填仓库）。

**2. Public GitHub repository**
→ 同上，填仓库链接。

**3. Demo video**（≤3 分钟，YouTube/Loom/X，公开可看）
→ 填第 4 步的视频链接。

**4. Project name and one-line pitch** → 直接粘贴：

```
Long-Tail Lens — Solana Token Due-Diligence Agent

Paste any Solana token address and get a source-linked due-diligence memo in under a minute: live price, liquidity and holder data, on-chain mint-risk checks, severity-ranked red flags, and a data-backed explanation of why the token is moving.
```

**5. What role does Coingecko API play in your project** → 直接粘贴：

```
CoinGecko's API is the agent's market-data backbone — the report cannot be produced without it. With the hackathon Analyst key, the agent calls CoinGecko's on-chain endpoints (/onchain/networks/solana/tokens/{address}, /info and /top_holders) to cover the long tail of Solana tokens that have no classic CoinGecko listing. For listed tokens it also uses the keyless coin endpoints: /coins/solana/contract/{address} for categories, ATH and 7d/30d changes, and /coins/{id}/market_chart for the 14-day volume baseline behind the report's "volume vs average" signal. GeckoTerminal, CoinGecko's on-chain data network, supplies pool-level liquidity, per-pool volume and age, new-pool detection and the GT Score. Every figure in the generated memo is labelled with the CoinGecko/GeckoTerminal source it came from, and both are credited in every report.
```

**6. How does your project use Solana** → 直接粘贴：

```
The agent reads each token's mint directly from the Solana blockchain via JSON-RPC and uses it as the ground truth that market data is checked against. getAccountInfo (parsed) reveals whether the mint authority is still active (supply can be inflated) and whether the freeze authority is still active (accounts can be frozen — a classic honeypot pattern), plus decimals and the token program (SPL Token vs Token-2022). getTokenSupply provides the live supply straight from the mint, printed next to the API-reported figure. getTokenLargestAccounts returns the 20 largest token accounts, from which the agent computes holder concentration (top 1/5/10/20 share of supply). The agent's entire subject matter — Solana tokens and their Solana DEX pools — is Solana data end to end.
```

**7. Team members' X handles**
→ 填你自己的 X handle（如没有 X 账号，提交前告诉我，我们确认表单是否允许填 "N/A" 或先注册一个）。

### 选填项

**8. Tweet Link**
→ 第 6 步发了推就填，没发就空着。

**9. API 使用反馈（feedback on the CoinGecko API）** → 可直接粘贴（基于真实开发体验写的）：

```
The on-chain token endpoint made long-tail coverage possible in a single call, and having GeckoTerminal share the same data model kept integration simple. Two things would help builders: the on-chain endpoints return 401 without a key, so a small keyless sample tier would make evaluation and hackathon onboarding smoother; and holder-count history (not just the current count) would enable trend signals in reports like ours. Rate limits on the free tiers were predictable and easy to back off from.
```

---

## 三、提交前最后核对

- [ ] 仓库是 public，README 里截图正常显示，仓库内搜不到任何真实 API key
- [ ] 视频 ≤ 3 分钟、无痕窗口能打开、画面里没有 .env 或 key
- [ ] Earn 资料里的 Solana 钱包地址是你的 Phantom 地址
- [ ] 表单 7 个必填项都填了，链接全部点开验证过
- [ ] 在北京时间 12月16日 07:59 之前提交（建议 12月15日晚交完）
