import base64
import html
import re
from pathlib import Path

import streamlit as st
from backend import classify_message

BEE_DIR = Path(__file__).parent / "bee"

st.set_page_config(page_title="스미싱 가디언", page_icon=str(BEE_DIR / "reading.png"), layout="centered")


@st.cache_data
def bee_css() -> str:
    """꿀벌 그림을 CSS에 한 번만 넣어 두고 클래스 이름으로 꺼내 쓴다."""
    rules = []
    for path in sorted(BEE_DIR.glob("*.png")):
        data = base64.b64encode(path.read_bytes()).decode()
        rules.append(f".bee-{path.stem}{{background-image:url(data:image/png;base64,{data})}}")
    return "".join(rules)


# UI 스타일 지정
st.markdown("<style>" + bee_css() + """
.block-container { max-width: 640px; padding-top: 3.5rem; padding-bottom: 2rem; }
.bee { background-repeat: no-repeat; background-position: center; background-size: contain; flex: none; }

.sg-head { display: flex; align-items: center; gap: 18px; margin-bottom: 14px; }
.sg-head .bee { width: 96px; height: 96px; }
.sg-head .title { font-weight: 700; font-size: 1.75rem; line-height: 1.3; letter-spacing: -0.03em; padding: 0; margin: 0; word-break: keep-all; }
.sg-head p { margin: 6px 0 0; opacity: 0.65; word-break: keep-all; }

.sg-me { display: flex; justify-content: flex-end; }
.sg-me div { max-width: 85%; padding: 12px 18px; border-radius: 22px 22px 6px 22px; background: #fff0b8;
             color: #3a2a1c; line-height: 1.55; overflow-wrap: anywhere; }

.sg-card { position: relative; display: flex; align-items: center; gap: 16px; margin: 26px 0 6px;
           padding: 24px 22px 24px 28px; border-radius: 28px; color: #3a2a1c; background: var(--soft); }
.sg-card .bee { width: 150px; height: 118px; margin-top: -44px; align-self: flex-start; }
.sg-card .txt { flex: 1; min-width: 0; }
.sg-card .title { font-weight: 700; font-size: 1.5rem; line-height: 1.3; letter-spacing: -0.03em; padding: 0; margin: 0; color: var(--deep); word-break: keep-all; }
.sg-card p { margin: 12px 0 0; line-height: 1.6; word-break: keep-all; overflow-wrap: anywhere; }
.sg-risk { display: flex; align-items: center; gap: 12px; margin-top: 12px; font-weight: 600; }
.sg-risk span { flex: 1; height: 10px; border-radius: 5px; background: #fff; overflow: hidden; }
.sg-risk i { display: block; height: 100%; border-radius: 5px; background: var(--main); }
.sg-scam    { --soft: #ffe6df; --main: #e4573d; --deep: #b5311b; }
.sg-safe    { --soft: #ddf4dd; --main: #35b24a; --deep: #1c7a31; }
.sg-reading { --soft: #e0efff; --main: #2f7de0; --deep: #1c5cb0; }
.sg-unknown { --soft: #fff3cc; --main: #d9a400; --deep: #7a5b00; }

@media (max-width: 480px) {
    .sg-head .bee { width: 72px; height: 72px; }
    .sg-head .title { font-size: 1.4rem; }
    .sg-card { flex-direction: column-reverse; align-items: stretch; gap: 8px; padding: 20px; }
    .sg-card .bee { width: 132px; height: 104px; margin-top: -36px; align-self: flex-end; }
}
@media (prefers-reduced-motion: no-preference) {
    .sg-wait .bee { animation: sg-bob 1.4s ease-in-out infinite; }
    @keyframes sg-bob { 50% { transform: translateY(-7px); } }
}
</style>""", unsafe_allow_html=True)


def to_html(text: str) -> str:
    """문자 내용을 글자 그대로 보여 준다. 스미싱 링크가 눌리는 링크로 바뀌지 않는다."""
    return html.escape(str(text).strip()).replace("\n", "<br>")


def verdict_of(label: str) -> str:
    """판단 결과를 scam, safe, unknown으로 나눈다. 분명하지 않으면 safe로 보지 않는다."""
    text = re.sub(r"[\s\d%*`'\".()\[\]]", "", label)
    if re.fullmatch(r"(정상|안전)(한?(문자|메시지))?(입니다|임)?|스미싱(이|은)?(아님|아닙니다|아니다)", text):
        return "safe"
    if re.search(r"없|않|아니|아님|실패", text):
        return "unknown"
    if re.search(r"스미싱|피싱|사기|의심|위험|비정상", text):
        return "scam"
    return "unknown"


def show_card(kind: str, bee: str, title: str, body: str, risk: str = "", wait: bool = False):
    bar = ""
    if risk:
        bar = f'<div class="sg-risk">위험도 {risk}%<span><i style="width:{min(float(risk), 100)}%"></i></span></div>'
    st.markdown(
        f'<div class="sg-card sg-{kind}{" sg-wait" if wait else ""}"><div class="txt"><div class="title" role="heading" aria-level="2">{title}</div>{bar}<p>{body}</p></div>'
        f'<div class="bee bee-{bee}"></div></div>',
        unsafe_allow_html=True,
    )


def show_result(result: dict):
    kind = verdict_of(result["label"])
    found = re.search(r"\d+(?:\.\d+)?", str(result["confidence"]))
    risk = f"{float(found.group()):g}" if found else ""
    reason = to_html(result["reason"].replace("**", ""))

    if kind == "scam":
        show_card("scam", "scam", "스미싱입니다" if risk == "100" else "스미싱으로 보입니다", reason, risk)
    elif kind == "safe":
        show_card("safe", "safe", "정상 문자로 보입니다", reason, risk)
    else:
        show_card("unknown", "reading", "판단하지 못했습니다",
                  "확인될 때까지 링크를 누르지 마시고, 잠시 후 다시 검사해 주세요.<br>" + reason)


def show_guide(idx: int):
    with st.expander("📢 대응 가이드 보기"):
        st.markdown("""
        - **문자에 포함된 링크를 클릭하지 마세요.**
        - **의심스러운 번호로 전화하지 마세요.**
        - 이미 클릭했다면 **금융 앱, 공인인증서 등을 삭제**하고,
          가까운 경찰서 또는 금융감독원에 신고하세요.
        """)
        st.button("📨 보호자에게 알리기", disabled=True, key=f"guardian_alert_{idx}")

    with st.expander("🔍 피해 여부 확인하기"):
        st.markdown("""
        이미 클릭했거나, 앱 설치 등이 의심된다면 아래를 확인해보세요.
        - 휴대폰에 알 수 없는 앱이 설치되어 있지 않나요?
        - 통신사, 은행으로부터 비정상적인 알림을 받지 않았나요?
        - 의심 문자 수신 후 **정보 유출 알림**을 받은 적 있나요?
        """)
        st.button("피해 점검 도구 연결 (준비 중)", disabled=True, key=f"check_tool_{idx}")

    with st.expander("🔎 링크 클릭 여부 확인"):
        clicked = st.radio(
            label="이 문자에 포함된 링크를 클릭하셨나요?",
            options=["아니요", "예, 클릭했습니다"],
            key=f"clicked_radio_{idx}"
        )

    with st.expander("📌 클릭 여부에 따른 대응 가이드"):
        if clicked == "아니요":
            st.markdown("""
            - 문자에 포함된 링크를 클릭하지 않은 경우에도 주의가 필요합니다.
            - 의심 번호로 전화하거나 회신하지 마세요.
            """)
        else:
            st.markdown("""
            - **즉시 비행기 모드 전환**
            - **모든 금융 앱 및 공인인증서 삭제**
            - **백신 앱 전체 검사 후 재부팅**
            - **은행 및 인증서 비밀번호 변경**
            - **가까운 경찰서 또는 금융감독원에 문의**
            """)


def show_message(idx: int, msg: dict):
    if msg["role"] == "user":
        st.markdown(f'<div class="sg-me"><div>{to_html(msg["content"])}</div></div>', unsafe_allow_html=True)
        # 사용자 메시지 아래에만 다시 검사 버튼 추가
        if st.button("🔁 다시 검사하기", key=f"retry_{idx}"):
            st.session_state["retry_trigger"] = msg["content"]
            st.rerun()
    else:
        show_result(msg["result"])
        show_guide(idx)


st.markdown(
    '<div class="sg-head"><div class="bee bee-reading"></div><div><div class="title" role="heading" aria-level="1">의심스러운 문자를 받으셨나요?</div>'
    '<p>AI가 실제 사례 기반으로 스미싱 가능성을 분석해드립니다.</p></div></div>',
    unsafe_allow_html=True,
)

# 세션 상태 초기화
if "messages" not in st.session_state:
    st.session_state["messages"] = []
if "retry_trigger" not in st.session_state:
    st.session_state["retry_trigger"] = None
messages = st.session_state["messages"]

# 사용자 입력 받기 또는 다시 검사 트리거
user_input = st.chat_input("✉️ 여기에 의심 문자를 붙여넣어 주세요")
target_input = user_input or st.session_state["retry_trigger"]
st.session_state["retry_trigger"] = None
if target_input:
    messages.append({"role": "user", "content": target_input})

# 지금까지의 메시지 출력
for idx, msg in enumerate(messages):
    show_message(idx, msg)

# 새 문자 검사: 읽는 동안 꿀벌을 보여 주고, 끝나면 결과로 바꾼다
if target_input:
    waiting = st.empty()
    with waiting.container():
        show_card("reading", "reading", "문자를 읽고 있습니다", "비슷한 스미싱 사례와 비교하고 있습니다.", wait=True)
    result = classify_message(target_input)
    waiting.empty()

    messages.append({"role": "assistant", "result": result})
    show_message(len(messages) - 1, messages[-1])
