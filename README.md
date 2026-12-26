<div align="center">

<img src="assets/bee.png" width="190" alt="A bee holding up a red X">

# Smishing Guard

**Got a strange text? Paste it in before you tap.**

Smishing Guard tells you whether a text message is a scam, how risky it is and why, and what to do if you already tapped the link.

![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?logo=streamlit&logoColor=white)
![IBM watsonx.ai](https://img.shields.io/badge/IBM-watsonx.ai-0F62FE?logo=ibm&logoColor=white)
![Chroma](https://img.shields.io/badge/Chroma-vector_search-FFD23E)
![LangChain](https://img.shields.io/badge/LangChain-1C3C3C?logo=langchain&logoColor=white)

<img src="assets/demo.gif" width="760" alt="A text with a known scam link is caught with a red X bee, the app shows what to do after tapping it, and a real delivery text gets a green O bee">

<sub>The app itself. The scam link is masked, and the AI's answer in the last scene is a written sample.</sub>

</div>

---

## In Short

**Smishing** is phishing by text message. In Korea it usually looks like something you were already waiting for: a parcel, a fine, a wedding invitation.

<img src="assets/scam_types.png" width="860" alt="The 712 scam texts by topic: parcel delivery 131, traffic fine 123, health insurance 114, holiday gift 113, wedding or funeral 94, everything else 137">

<sub>What the 712 scam texts in this repository pretend to be, with translated examples.</sub>

These texts are hard to tell from real ones, so Smishing Guard checks them in three steps and always gives the reason.

## How It Works

<img src="assets/how_it_works.png" width="900" alt="Step 1 looks for known scam links and texts, step 2 finds similar messages, step 3 asks the AI, and the answer is scam or normal">

1. **Known scams.** The link is looked up in a list of 35,000+ scam links, and the text among 712 known scams. Small differences such as `http://`, `www.` or `[.]` don't matter. A match is reported at once.
2. **Similar messages.** Otherwise the text is turned into a vector with IBM's multilingual Granite model, and Chroma returns the three closest of 748 labelled messages.
3. **AI verdict.** A watsonx.ai prompt reads the text together with those three and answers with a verdict, a risk in percent and the reason.

The bee shows the result: a red ❌ for a scam, a green ⭕ for a normal text. If the check fails or the answer is unclear, the app says so instead of guessing.

After the result, the app asks **whether you tapped the link**. If you did, it lists what to do right away: airplane mode, removing banking apps and certificates, a virus scan, new passwords, and who to call.

## Run It

You need Python 3.11 or 3.12 and an [IBM Cloud](https://cloud.ibm.com) account with watsonx.ai.

```bash
git clone https://github.com/seoseohee/smishing-guard.git
cd smishing-guard/backend
pip install -r requirements.txt
cp .env.example .env        # then fill in your keys
```

Start it from the `backend` folder:

```bash
# macOS and Linux
PYTHONPATH=. streamlit run ../frontend/app.py

# Windows PowerShell
$env:PYTHONPATH="."; streamlit run ../frontend/app.py
```

The first start turns all messages into vectors and saves them in `chroma_store/`. If you have a `chroma_store/` from an older version, delete it once so it is built again.

| In `.env` | What it is |
|---|---|
| `API_KEY`, `PROJECT_ID`, `IBM_CLOUD_URL` | Your watsonx.ai project |
| `ALERT_EMAIL`, `ALERT_EMAIL_APP_PASSWORD` | Gmail account that sends alerts to a family member |

<details>
<summary><b>Using your own watsonx.ai prompt</b></summary>

The two deployment addresses in `backend/backend.py` belong to our project. Deploy your own prompt in Prompt Lab with the variables `user_input` and `similar_cases`, and change the address. The app expects the answer in this form:

```text
1. 최종 판단: 스미싱
2. 판단 근거: ...
3. 위험도: 95%
```

</details>

## Files

```text
├── frontend/
│   ├── app.py                         # the app
│   ├── bee/                           # bees shown in the app
│   └── IMG_*.PNG                      # original bee artwork
├── backend/
│   ├── backend.py                     # the three checks
│   ├── Embedding.py                   # builds the message library
│   ├── email_alert.py                 # email to a family member
│   ├── app.py                         # earlier, simpler screen
│   ├── test.py                        # checks one message
│   ├── smishing_URL.csv               # known scam links (do not open them)
│   ├── labeled_smishing_messages.csv  # 712 scam texts by type
│   └── labeled_normal_messages.csv    # 36 normal texts
└── assets/                            # images for this page
```

## Good to Know

- **It can be wrong.** A "normal" result is not a guarantee. If a text asks for money, a password or an app install, check with the company by its official number. In Korea you can also call 118 (KISA) or 112 (police).
- **Few normal examples.** There are 712 scam texts but only 36 normal ones, so real messages may be judged too strictly.
- **Accuracy is not measured yet.** This repository has no test of the AI step on messages it has never seen.
- **Family alerts are not connected.** The email code is there, but the button in the app is still switched off.
