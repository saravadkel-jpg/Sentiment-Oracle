ENABLE_ONCHAIN = False
import pandas as pd
import nltk
from nltk.sentiment import SentimentIntensityAnalyzer
nltk.download("vader_lexicon")
data = pd.read_csv("tweets.csv", sep=";", on_bad_lines="skip")
tweets = data["tweet_content"]







#Sara's part begins here

import re
import string

# =============================
# DOMAIN RULES
# =============================

DOMAIN_RULES = {
    "cryptocurrency": {
        "keywords": [
            "crypto", "bitcoin", "btc", "eth", "exchange",
            "trading", "wallet", "fees", "withdrawal",
            "deposit", "liquidity", "staking", "token",
            "hack", "security", "regulation"
        ],
        "sarcasm_map": {
            "very safe": "The platform presents security concerns",
            "totally decentralized": "The system relies on centralized control",
            "works flawlessly": "The platform experienced operational issues",
            "great fees": "The transaction fees are higher than expected",
            "amazing service": "The service quality was poor",
            "instant withdrawals": "Withdrawals may be delayed"
        }
    },
    "general": {
        "sarcasm_map": {
            "yeah sure": "",
            "as if": "",
            "love how": "It is frustrating that",
            "nice one": "The action was unhelpful"
        }
    }
}

# =============================
# OPINION SOFTENING
# =============================

OPINION_MAP = {
    "sucks": "has significant shortcomings",
    "terrible": "performed poorly",
    "awful": "was highly unsatisfactory",
    "bad": "was substandard",
    "worst": "was among the least effective",
    "hate": "am dissatisfied with",
    "broken": "not functioning correctly",
    "useless": "did not provide value"
}

# =============================
# RISK & REGULATORY
# =============================

RISK_KEYWORDS = {
    "hack": 30,
    "withdrawal": 15,
    "frozen": 25,
    "regulation": 20,
    "security": 10,
    "delay": 10
}

INTENSIFIERS = [
    "very", "extremely", "totally",
    "completely", "absolutely",
    "100", "never", "always"
]

# =============================
# CLEANING FUNCTIONS
# =============================

def remove_emojis(text):
    emoji_pattern = re.compile(
        "["
        "\U0001F600-\U0001F64F"
        "\U0001F300-\U0001F5FF"
        "\U0001F680-\U0001F6FF"
        "\U0001F1E0-\U0001F1FF"
        "]+",
        flags=re.UNICODE
    )
    return emoji_pattern.sub("", text)


def remove_noise(text):
    text = re.sub(r"http\S+", "", text)
    text = re.sub(r"@\w+", "", text)
    return text


def extract_hashtags(text):
    return re.findall(r"#\w+", text)


def normalize_text(text):
    text = text.lower()
    text = text.translate(str.maketrans("", "", string.punctuation))
    return text.strip()

# =============================
# DOMAIN & DETECTION
# =============================

def detect_domain(text):
    for domain, rules in DOMAIN_RULES.items():
        if domain == "general":
            continue
        for keyword in rules.get("keywords", []):
            if keyword in text:
                return domain
    return "general"


def detect_prediction(text):
    return any(p in text for p in ["nothing is going to", "will never", "100"])


def calculate_risk_score(text):
    score = 0
    for word, weight in RISK_KEYWORDS.items():
        if word in text:
            score += weight
    return min(score, 100)


def detect_regulatory_concern(text):
    return any(word in text for word in ["regulation", "ban", "illegal"])

# =============================
# INTERPRETATION
# =============================

def interpret_sarcasm(text, domain):
    maps = {
        **DOMAIN_RULES["general"]["sarcasm_map"],
        **DOMAIN_RULES.get(domain, {}).get("sarcasm_map", {})
    }
    for phrase, meaning in maps.items():
        if phrase in text:
            return meaning
    return None


def confidence_score(text, risk_score):
    base = 50

    for word in INTENSIFIERS:
        if word in text:
            base += 10

    base += risk_score // 2
    return max(0, min(base, 100))


def analyst_verdict(confidence, risk, regulatory):
    if regulatory:
        return "Elevated regulatory risk detected."

    if risk > 40:
        return "High-risk concerns expressed by users."

    if confidence > 70:
        return "Strong concerns or assertions detected."

    return "Moderate concerns or opinions expressed."

# =============================
# CORE PIPELINE
# =============================

def simplify_tweet(raw_text):
    text = remove_emojis(raw_text)
    text = remove_noise(text)

    hashtags = extract_hashtags(text)
    normalized = normalize_text(text)
    domain = detect_domain(normalized)

    sarcasm = interpret_sarcasm(normalized, domain)
    if sarcasm:
        result = sarcasm + "."
    elif detect_prediction(normalized):
        result = "A strong performance expectation has been stated."
    else:
        for word, replacement in OPINION_MAP.items():
            normalized = normalized.replace(word, replacement)
        result = normalized.capitalize() + "."

    if hashtags:
        result += " " + " ".join(hashtags)

    return result


def analyze_crypto_tweet(tweet):
    clean_text = simplify_tweet(tweet)
    normalized = normalize_text(tweet)

    risk = calculate_risk_score(normalized)
    regulatory = detect_regulatory_concern(normalized)
    confidence = confidence_score(normalized, risk)
    verdict = analyst_verdict(confidence, risk, regulatory)

    return [
        clean_text,     # Professional rewritten text
        confidence,     # 0–100 confidence
        risk,           # 0–100 risk score
        regulatory,     # True / False
        verdict         # Analyst summary
    ]

# =============================
# INPUT HANDLER (LIST ONLY)
# =============================

def analyze(tweets):
    if not isinstance(tweets, list):
        raise TypeError("Input must be a list of tweet strings")

    return [analyze_crypto_tweet(tweet) for tweet in tweets]

# =============================
# OPTIONAL TEST
# =============================



#ends here









sia = SentimentIntensityAnalyzer()
bullish = 0
bearish = 0
neutral = 0

for tweet in tweets:   
    score = sia.polarity_scores(tweet)
    c = score["compound"]

    if c >= 0.05:
        bullish += 1
    elif c <= -0.05:
        bearish += 1
    else:
        neutral += 1

total = bullish + bearish + neutral
bullish = round((bullish / total) * 100, 2)
bearish = round((bearish / total) * 100, 2)
neutral= round((neutral / total) * 100, 2)


if bullish > bearish and bullish > neutral:
    overall_mood = "Bullish"
elif bearish > bullish and bearish > neutral:
    overall_mood = "Bearish"
else:
    overall_mood = "Neutral"

print("Overall Market Mood:", overall_mood)
result = {
    "bullish": bullish,
    "bearish": bearish,
    "neutral": neutral,
    "overall_mood": overall_mood
}

print(result)
import json

with open("UIinput.json", "w") as f:
    json.dump(result, f)



if ENABLE_ONCHAIN:
    from web3 import Web3

    RPC_URL = "https://sepolia.infura.io/v3/YOUR_KEY"
    PRIVATE_KEY = "0xYOUR_PRIVATE_KEY"
    CONTRACT_ADDRESS = "0xYOUR_CONTRACT_ADDRESS"

    ABI = [
        {
            "inputs": [
                {"internalType": "uint256", "name": "_bullish", "type": "uint256"},
                {"internalType": "uint256", "name": "_bearish", "type": "uint256"},
                {"internalType": "uint256", "name": "_neutral", "type": "uint256"},
                {"internalType": "string", "name": "_mood", "type": "string"}
            ],
            "name": "updateSentiment",
            "outputs": [],
            "stateMutability": "nonpayable",
            "type": "function"
        }
    ]

    w3 = Web3(Web3.HTTPProvider(RPC_URL))

    if not w3.is_connected():
        print("⚠️ Blockchain not connected")
    else:
        account = w3.eth.account.from_key(PRIVATE_KEY)
        contract = w3.eth.contract(
            address=Web3.to_checksum_address(CONTRACT_ADDRESS),
            abi=ABI
        )

        tx = contract.functions.updateSentiment(
            int(bullish_pct),
            int(bearish_pct),
            int(neutral_pct),
            overall_mood
        ).build_transaction({
            "from": account.address,
            "nonce": w3.eth.get_transaction_count(account.address),
            "gas": 200000,
            "gasPrice": w3.to_wei("10", "gwei")
        })

        signed_tx = w3.eth.account.sign_transaction(tx, PRIVATE_KEY)
        tx_hash = w3.eth.send_raw_transaction(signed_tx.rawTransaction)

        print("✅ On-chain TX:", w3.to_hex(tx_hash))
else:
    print("⚠️ On-chain disabled (demo mode)")