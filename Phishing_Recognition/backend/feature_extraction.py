import re
import socket
import requests
import pandas as pd
from urllib.parse import urlparse


def extract_features(url):
    features = {}
    try:
        # Standardize URL format
        parsed = urlparse(url if url.startswith("http") else "http://" + url)
        domain = parsed.netloc.replace("www.", "")
        if not domain:
            domain = parsed.path.split('/')[0]
    except:
        return pd.DataFrame()

    # --- 1. Address & Length Features ---
    try:
        socket.inet_aton(domain)
        features['having_IP_Address'] = -1
    except:
        features['having_IP_Address'] = 1

    length = len(url)
    if length < 54:
        features['URL_Length'] = 1
    elif 54 <= length <= 75:
        features['URL_Length'] = 0
    else:
        features['URL_Length'] = -1

    shortening_services = r"(bit\.ly|goo\.gl|tinyurl|t\.co|is\.gd|shorte\.st|ow\.ly)"
    features["Shortining_Service"] = -1 if re.search(shortening_services, url) else 1
    features["having_At_Symbol"] = -1 if "@" in url else 1
    features["double_slash_redirecting"] = -1 if url.count("//") > 1 else 1
    features["Prefix_Suffix"] = -1 if "-" in domain else 1

    dots = domain.count('.')
    if dots <= 1:
        features["having_Sub_Domain"] = 1
    elif dots == 2:
        features["having_Sub_Domain"] = 0
    else:
        features["having_Sub_Domain"] = -1

    features["SSLfinal_State"] = 1 if url.startswith("https") else -1

    # --- 2. Defaulting Content Features (Safe Defaults) ---
    # These are placeholders since real-time content scraping is slow
    features["Domain_registeration_length"] = 1
    features["Favicon"] = 1
    features["port"] = -1 if ":" in parsed.netloc else 1
    features["HTTPS_token"] = -1 if "https" in domain else 1
    features["Request_URL"] = 1
    features["URL_of_Anchor"] = 1
    features["Links_in_tags"] = 1
    features["SFH"] = 1
    features["Submitting_to_email"] = -1 if "mail()" in url or "mailto:" in url else 1
    features["Abnormal_URL"] = 1
    features["Redirect"] = 1 if url.count("//") <= 3 else -1
    features["on_mouseover"] = 1
    features["RightClick"] = 1
    features["popUpWindow"] = 1
    features["Iframe"] = 1
    features["age_of_domain"] = 1

    try:
        socket.gethostbyname(domain)
        features["DNSRecord"] = 1
    except:
        features["DNSRecord"] = -1

    features["web_traffic"] = 1
    features["Page_Rank"] = 1
    features["Google_Index"] = 1
    features["Links_pointing_to_page"] = 1
    features["Statistical_report"] = 1

    # Return as a DataFrame for the predictor to handle
    return pd.DataFrame([features])