import re
from collections import Counter
from urllib.parse import urlparse

import streamlit as st
from anthropic import Anthropic
import google.generativeai as genai


DOMAIN_RE = re.compile(r'https?://(?:www\.)?([a-zA-Z0-9.-]+\.[a-zA-Z]{2,})')


def extract_target_domain(url: str) -> str:
    if not url.startswith("http"):
        url = "https://" + url
    return urlparse(url).netloc.replace("www.", "").lower()


def extract_domains(responses, exclude=""):
    domains = []
    for resp in responses:
        for match in DOMAIN_RE.findall(resp):
            domain = match.lower().replace("www.", "")
            if exclude and exclude in domain:
                continue
            domains.append(domain)
    return Counter(domains)


def is_mentioned(response: str, target_domain: str) -> bool:
    target_root = target_domain.split(".")[0]
    text = response.lower()
    return target_domain in text or target_root in text


def query_anthropic(api_key: str, prompt: str) -> str:
    client = Anthropic(api_key=api_key)
    msg = client.messages.create(
        model="claude-haiku-4-5-20251001",
        max_tokens=1024,
        messages=[{
            "role": "user",
            "content": f"請推薦 5 個關於「{prompt}」的優質繁中網站或部落格,列出網址、名稱與一句話介紹。",
        }],
    )
    return msg.content[0].text


def query_gemini(api_key: str, prompt: str) -> str:
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-2.0-flash-exp")
    response = model.generate_content(
        f"請推薦 5 個關於「{prompt}」的優質繁中網站或部落格,列出網址、名稱與一句話介紹。"
    )
    return response.text


def generate_suggestions(anthropic_rate: float, gemini_rate: float):
    suggestions = []
    avg = (anthropic_rate + gemini_rate) / 2

    if avg < 20:
        suggestions.append(
            "🚨 **引用率極低（< 20%）** — 你的網站幾乎沒被 AI 看見。優先補：\n"
            "  1. 申請 Wikipedia / Wikidata 條目（最強訓練語料）\n"
            "  2. 在 Reddit / PTT / Mobile01 / 知乎累積品牌提及\n"
            "  3. 加上 Schema.org 結構化資料（FAQ / Article schema）"
        )
    elif avg < 50:
        suggestions.append(
            "📊 **引用率中等（20-50%）** — 主要差距在內容深度。建議：\n"
            "  1. 把熱門關鍵字寫成 pillar page（2000+ 字深度長文）\n"
            "  2. 第一段就給結論（answer-first writing）\n"
            "  3. H2/H3 階層清晰,方便 LLM 切片"
        )
    else:
        suggestions.append(
            "✅ **引用率良好（> 50%）** — 你已被 AI 看見。優化方向：\n"
            "  1. 監測競品變動（升級 Pro 自動追蹤）\n"
            "  2. 補英文版本（LLM 訓練語料英文權重高於中文）\n"
            "  3. 部署 llms.txt（2024 新興標準）"
        )

    if anthropic_rate > gemini_rate * 1.5:
        suggestions.append(
            "🤖 **Claude 引用 > Gemini** — 你的內容在 Anthropic 訓練語料中較強,"
            "但傳統 SEO（Google 抓取）較弱。加強：頁面結構、Schema、反向連結。"
        )
    elif gemini_rate > anthropic_rate * 1.5:
        suggestions.append(
            "🤖 **Gemini 引用 > Claude** — 你的傳統 SEO 不錯（Google 有抓到),"
            "但訓練語料權重不夠。加強：媒體報導、PR、Wikipedia 條目。"
        )

    suggestions.append(
        "\n---\n"
        "💎 **想要每月自動追蹤 + 競品變動警報?** [升級 Pro →](#)\n\n"
        "🎓 **想要人工解讀 + 客製改善路徑?** [預約 30 分鐘諮詢 →](#)"
    )
    return suggestions


st.set_page_config(page_title="GEO Checker", page_icon="🔍", layout="wide")

st.sidebar.title("🔑 API Keys")
st.sidebar.caption("⚠️ 僅本次 session 使用,不會寫入伺服器。關閉視窗即清空。")

anthropic_key = st.sidebar.text_input("Anthropic API Key", type="password")
gemini_key = st.sidebar.text_input(
    "Gemini API Key",
    type="password",
    help="推薦從 Gemini 開始 — Google 帳號即可申請,免費額度最大",
)

st.sidebar.markdown("---")
st.sidebar.markdown("**怎麼拿 API Key?**")
st.sidebar.markdown("- [Anthropic →](https://console.anthropic.com/)")
st.sidebar.markdown("- [Gemini (推薦) →](https://aistudio.google.com/)")

st.sidebar.markdown("---")
st.sidebar.info(
    "💎 **不想自己管 Key?**\n\n"
    "[升級 Pro NT$990/月 →](#)\n"
    "我們代付 API + 自動排程"
)

st.title("🔍 GEO Checker")
st.caption("檢測你的網站會不會被 AI 引用,並提供改善建議")

col1, col2 = st.columns([3, 1])
with col1:
    target_url = st.text_input("你的網站 URL", placeholder="https://yoursite.com")
with col2:
    n_samples = st.slider("取樣次數", 3, 10, 5, help="次數越多越穩定,但 API 成本越高")

prompts_input = st.text_area(
    "查詢關鍵字（每行一個,最多 10 個）",
    placeholder="ETF 入門推薦\n被動投資是什麼\n全球資產配置怎麼做",
    height=120,
)

if st.button("🚀 開始檢測", type="primary", use_container_width=True):
    if not (anthropic_key or gemini_key):
        st.error("請至少在 sidebar 提供一個 API key")
        st.stop()
    if not target_url:
        st.error("請輸入網站 URL")
        st.stop()

    target_domain = extract_target_domain(target_url)
    prompts = [p.strip() for p in prompts_input.split("\n") if p.strip()][:10]

    if not prompts:
        st.error("請輸入至少一個查詢關鍵字")
        st.stop()

    progress = st.progress(0.0)
    status = st.empty()
    results = []
    enabled_count = sum([bool(anthropic_key), bool(gemini_key)])
    total = len(prompts) * n_samples * enabled_count
    done = 0

    for prompt in prompts:
        prompt_results = {"prompt": prompt, "anthropic": [], "gemini": []}

        for i in range(n_samples):
            if anthropic_key:
                status.text(f"Claude 查詢中:{prompt} ({i+1}/{n_samples})")
                try:
                    prompt_results["anthropic"].append(query_anthropic(anthropic_key, prompt))
                except Exception as e:
                    st.warning(f"Anthropic 錯誤:{e}")
                done += 1
                progress.progress(done / total)

            if gemini_key:
                status.text(f"Gemini 查詢中:{prompt} ({i+1}/{n_samples})")
                try:
                    prompt_results["gemini"].append(query_gemini(gemini_key, prompt))
                except Exception as e:
                    st.warning(f"Gemini 錯誤:{e}")
                done += 1
                progress.progress(done / total)

        results.append(prompt_results)

    status.empty()
    progress.empty()

    st.markdown("---")
    st.header("📊 檢測結果")

    for r in results:
        st.subheader(f"關鍵字:{r['prompt']}")
        col_a, col_g = st.columns(2)

        with col_a:
            st.markdown("**🤖 Claude (Anthropic)**")
            if r["anthropic"]:
                mentions = sum(1 for resp in r["anthropic"] if is_mentioned(resp, target_domain))
                rate = mentions / len(r["anthropic"]) * 100
                st.metric("引用率", f"{rate:.0f}%", f"{mentions}/{len(r['anthropic'])} 次")

                competitors = extract_domains(r["anthropic"], exclude=target_domain)
                with st.expander(f"競品列表（{len(competitors)} 個）"):
                    for comp, count in competitors.most_common(10):
                        st.write(f"- `{comp}` × {count}")
            else:
                st.caption("未啟用")

        with col_g:
            st.markdown("**🤖 Gemini (Google)**")
            if r["gemini"]:
                mentions = sum(1 for resp in r["gemini"] if is_mentioned(resp, target_domain))
                rate = mentions / len(r["gemini"]) * 100
                st.metric("引用率", f"{rate:.0f}%", f"{mentions}/{len(r['gemini'])} 次")

                competitors = extract_domains(r["gemini"], exclude=target_domain)
                with st.expander(f"競品列表（{len(competitors)} 個）"):
                    for comp, count in competitors.most_common(10):
                        st.write(f"- `{comp}` × {count}")
            else:
                st.caption("未啟用")

    st.markdown("---")
    st.header("💡 改善建議")

    total_a = sum(len(r["anthropic"]) for r in results)
    total_g = sum(len(r["gemini"]) for r in results)
    mentions_a = sum(
        sum(1 for resp in r["anthropic"] if is_mentioned(resp, target_domain))
        for r in results
    )
    mentions_g = sum(
        sum(1 for resp in r["gemini"] if is_mentioned(resp, target_domain))
        for r in results
    )

    rate_a = (mentions_a / total_a * 100) if total_a else 0
    rate_g = (mentions_g / total_g * 100) if total_g else 0

    col1, col2 = st.columns(2)
    col1.metric("Claude 整體引用率", f"{rate_a:.0f}%")
    col2.metric("Gemini 整體引用率", f"{rate_g:.0f}%")

    for s in generate_suggestions(rate_a, rate_g):
        st.markdown(s)
