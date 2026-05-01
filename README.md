# GEO Checker

檢測你的網站會不會被 AI 引用 (Generative Engine Optimization),並提供改善建議。

## 為什麼

SEO ≠ GEO。Google 排第一不代表 ChatGPT / Claude / Gemini 會引用你。
這個工具讓你 30 秒看到自己的網站在主要 LLM 上的引用率,並依據演算法原則給可執行的改善清單。

## 商業模式

- **BYOK Free**:使用者自帶 API key (NT$0,完整功能)
- **Pro 代管**:NT$990/月 (站方代付 API + 月度自動排程 + mail 報告)
- **諮詢**:NT$3,000/次 (人工解讀 + 客製改善路徑 + 30min Zoom)

詳見 `landing.md`。

## 快速開始

### 本機

```bash
pip install -r requirements.txt
streamlit run geo_checker.py
```

開啟 http://localhost:8501

### Streamlit Cloud 一鍵部署

1. Push to GitHub
2. https://share.streamlit.io → New app
3. 選 repo, Main file: `geo_checker.py`

## 使用流程 (BYOK)

1. Sidebar 填入 Anthropic / Gemini API Key (至少一個)
2. 主頁輸入網站 URL + 查詢關鍵字 (每行一個)
3. 點「開始檢測」,等候 N 次取樣完成
4. 看引用率、競品列表、改善建議

## 安全性

- API key 只存在 Streamlit `session_state`,**伺服器不寫入**
- 關閉視窗即清空
- 程式碼開源,可驗證 key 流向

## 路線圖

- [x] MVP: Anthropic + Gemini
- [ ] OpenAI ChatGPT (with web search)
- [ ] Perplexity (citation 解析最完整)
- [ ] Stripe 訂閱整合 (Pro)
- [ ] Calendly 諮詢預約
- [ ] GitHub Actions 月度排程
- [ ] Supabase 帳號 + 加密 key 儲存 (Pro)
- [ ] 教學文章 4 篇 (拿 API key SOP)

## 技術棧

- Streamlit (前端 + Hosting)
- Anthropic SDK / Google Generative AI SDK
- Python 3.10+

## License

MIT (待補)
