# -*- coding: utf-8 -*-
"""
Salartool x Gung Saju Page Builder (Stage 3)
Generates lightweight external-script-backed saju/index.html (~85-95KB)
with 2-tab UI (Today's Fortune + Lifetime Wonkook/Shinsal/Daewoon/60-Ilju),
localStorage profile memory & daily fortune caching, leap-month protection,
4-page A4 SVG print/PDF builder, and comprehensive SEO guide + FAQ + JSON-LD.
"""
import os
import re
import json
import qrcode
import qrcode.image.svg

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

def make_qr_path(url):
    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=1,
        image_factory=qrcode.image.svg.SvgPathImage,
    )
    qr.add_data(url)
    qr.make(fit=True)
    svg_str = qr.make_image().to_string(encoding="unicode")
    m = re.search(r'd="([^"]+)"', svg_str)
    if not m:
        raise RuntimeError(f"Failed to generate QR path for {url}")
    return m.group(1)

qr_path = make_qr_path("https://easysaju.kr")
qr_voice_path = make_qr_path("https://voice.easysaju.kr")

seal_path = os.path.join(BASE_DIR, "seal_b64.txt")
if os.path.exists(seal_path):
    with open(seal_path, "r", encoding="utf-8") as f:
        seal_b64 = f.read().strip()
else:
    with open(os.path.join(BASE_DIR, "saju", "index.html"), "r", encoding="utf-8") as f:
        m_seal = re.search(r'var SEAL_B64="([^"]+)"', f.read())
    if not m_seal:
        raise RuntimeError("seal_b64.txt not found and SEAL_B64 not found in saju/index.html")
    seal_b64 = m_seal.group(1)

schema_data = {
    "@context": "https://schema.org",
    "@graph": [
        {
            "@type": "WebApplication",
            "@id": "https://salartool.com/saju/#webapp",
            "name": "무료 사주 · 오늘의 운세 · 정통 만세력 계산기",
            "alternateName": "샐러리툴 × 사주문답 궁 직장인 정통 만세력",
            "url": "https://salartool.com/saju/",
            "applicationCategory": "LifestyleApplication",
            "operatingSystem": "All",
            "browserRequirements": "Requires JavaScript",
            "inLanguage": "ko-KR",
            "description": "회원가입이나 서버 전송 없이 브라우저에서 무료로 계산하는 오늘의 직장·재물 운세와 정통 만세력 계산기. 양력·음력·윤달 변환, 진태양시 경도 보정, 4기둥 원국, 10년 대운, 신살·공망, 60갑자 일주 심층 분석 및 A4 4페이지 PDF 인쇄를 지원합니다.",
            "offers": {
                "@type": "Offer",
                "price": "0",
                "priceCurrency": "KRW"
            },
            "featureList": [
                "오늘의 직장·결재·재물 운세 일진 점수 및 혜원 선생 일일 처방전",
                "양력·음력·윤달 자동 변환 및 한국 19개 도시 진태양시·서머타임 보정",
                "사주 4기둥 원국표, 오행 밸런스, 억부·조후 용신 정밀 판정",
                "보유 길신·신살, 공망, 천간·지지 합충형파해 및 10년 대운 흐름표",
                "60갑자 일주 직장·재물·이직 심층 감명",
                "오늘의 운세 1P 및 전체 사주 리포트 4P 고해상도 A4 SVG/PDF 인쇄"
            ]
        },
        {
            "@type": "Article",
            "@id": "https://salartool.com/saju/#article",
            "headline": "무료 사주 · 오늘의 운세 · 정통 만세력 계산기 활용법과 직장인 명리 완벽 가이드",
            "description": "사주팔자 원국과 오늘의 일진 읽는 법, 10신·12운성 비교표, 4대 이직운 시그널, 용신·조후 개운법까지 직장인을 위한 정통 명리학 실전 해설.",
            "inLanguage": "ko-KR",
            "datePublished": "2026-11-24",
            "dateModified": "2026-12-02",
            "author": {
                "@type": "Organization",
                "name": "샐러리툴 × 사주문답 궁"
            },
            "publisher": {
                "@type": "Organization",
                "name": "샐러리툴 (Salartool)"
            },
            "mainEntityOfPage": {
                "@id": "https://salartool.com/saju/"
            }
        },
        {
            "@type": "FAQPage",
            "@id": "https://salartool.com/saju/#faq",
            "mainEntity": [
                {
                    "@type": "Question",
                    "name": "무료 사주·오늘의 운세 계산 시 입력한 생년월일과 출생 정보는 서버에 저장되나요?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "아니요. 모든 만세력 계산과 오늘의 일진 분석은 사용자의 웹 브라우저 내부에서만 100% 처리되며, 이름이나 생년월일시 등 어떠한 개인정보도 외부 서버로 전송되지 않습니다. '내 출생 정보 브라우저 자동 기억' 옵션을 선택한 경우에만 사용자 기기의 localStorage에 저장되며, 상단의 '저장 정보 초기화' 버튼으로 언제든 즉시 삭제할 수 있습니다."
                    }
                },
                {
                    "@type": "Question",
                    "name": "태어난 시간을 정확히 모르면 오늘의 운세와 사주 풀이가 불가능한가요?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "태어난 시간을 모르는 경우에도 '시간 모름' 체크박스를 선택하시면 시주(時柱)를 제외한 년·월·일 6글자(삼주)를 기준으로 일간, 월지 사회궁, 일지, 10년 대운 및 오늘의 직장·재물 운세 점수와 개운 처방전을 정확하게 계산해 드립니다."
                    }
                },
                {
                    "@type": "Question",
                    "name": "양력과 음력, 윤달(閏月) 변환 및 절기 기준은 어떻게 적용되나요?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "양력·음력 선택 및 윤달 여부를 입력하시면 해당 연도에 실제 윤달이 존재하는지 자동 검증한 뒤 정확한 양력 날짜로 변환합니다. 년주와 월주는 설날(음력 1월 1일)이 아니라 정통 명리학의 표준인 24절기 절입시각(입춘 기준 년주 교체, 12절기 기준 월주 교체)에 따라 정밀하게 산출됩니다."
                    }
                },
                {
                    "@type": "Question",
                    "name": "출생 도시(진태양시 경도 보정)와 서머타임 보정은 왜 필요한가요?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "대한민국 표준시는 동경 135도 기준이므로 실제 한반도 경도(서울 126.98도 등)와 약 23분에서 34분의 시차가 발생합니다. 본 계산기는 선택한 출생 도시의 경도를 반영해 진태양시를 자동 보정하며, 1954~1961년 동경 127.5도 표준시 기간과 역대 서머타임 실시 기간까지 반영해 자시·시주 경계 오차를 방지합니다."
                    }
                },
                {
                    "@type": "Question",
                    "name": "오늘의 직장·재물 운세 점수와 '혜원 선생의 일일 처방전'은 어떤 원리로 산출되나요?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "오늘 한국 표준시(KST) 기준 일진의 천간·지지와 내 사주 일간의 십신 관계, 월지(사회궁)·일지(내면궁)와의 합충형파해 작용, 그리고 내 사주의 용신·희신 오행 부합 여부를 종합해 일일 점수와 직장·결재운, 재물·투자운, 주의 시간대, 오행 개운 처방전을 산출합니다."
                    }
                },
                {
                    "@type": "Question",
                    "name": "오늘의 운세 1페이지 처방전과 전체 4페이지 사주 리포트는 어떻게 PDF로 저장하나요?",
                    "acceptedAnswer": {
                        "@type": "Answer",
                        "text": "계산 결과 상단 액션 바에서 '오늘의 운세 1P 처방전 인쇄 / PDF' 버튼을 누르면 오늘의 처방전 1페이지만, '전체 사주 리포트(4P) 인쇄 / PDF' 버튼을 누르면 표지·원국 대운표·일주 감명·오늘의 운세까지 총 4페이지가 A4 규격으로 인쇄 창에 열립니다. 인쇄 대상을 'PDF로 저장'으로 선택하시면 고해상도 벡터 PDF 파일로 소장하실 수 있습니다."
                    }
                }
            ]
        }
    ]
}

schema_json = json.dumps(schema_data, ensure_ascii=False, separators=(",", ":"))

HTML_TEMPLATE = r'''<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>무료 사주 · 오늘의 운세 · 정통 만세력 계산기 (양력/음력/윤달) | 샐러리툴 × 사주문답 궁</title>
  <meta name="description" content="회원가입·서버 전송 없이 100% 브라우저에서 무료로 확인하는 오늘의 직장·재물 운세와 정통 만세력 계산기. 양력·음력·윤달 변환, 진태양시 보정, 4기둥 원국표, 10년 대운, 신살·공망, 60갑자 일주 분석과 A4 4페이지 PDF 처방전 무료 인쇄를 제공합니다.">
  <meta name="robots" content="index, follow">
  <link rel="canonical" href="https://salartool.com/saju/">
  <link rel="icon" href="../favicon.ico" type="image/x-icon">
  <link rel="shortcut icon" href="../favicon.ico" type="image/x-icon">

  <!-- Open Graph -->
  <meta property="og:title" content="무료 사주 · 오늘의 운세 · 정통 만세력 계산기 (양력/음력/윤달) | 샐러리툴 × 사주문답 궁">
  <meta property="og:description" content="오늘의 직장·결재·재물 운세와 혜원 선생 일일 개운 처방전, 양력·음력·윤달 정통 만세력 4기둥·대운·신살·60갑자 일주 심층 리포트를 무료로 확인하고 A4 PDF로 저장하세요.">
  <meta property="og:type" content="website">
  <meta property="og:url" content="https://salartool.com/saju/">
  <meta property="og:image" content="https://salartool.com/og-image.png">
  <meta property="og:site_name" content="계산기 모음 | 샐러리툴 × 사주문답 궁">
  <meta property="og:locale" content="ko_KR">

  <!-- Twitter Card -->
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="무료 사주 · 오늘의 운세 · 정통 만세력 계산기 | 샐러리툴 × 사주문답 궁">
  <meta name="twitter:description" content="오늘의 직장·재물 운세와 정통 만세력 원국·10년 대운·60갑자 일주 리포트를 서버 전송 없이 1초 만에 무료 분석.">
  <meta name="twitter:image" content="https://salartool.com/og-image.png">

  <!-- Schema.org Structured Data -->
  <script type="application/ld+json">
__SCHEMA_JSON__
  </script>

  <!-- Google AdSense -->
  <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-3243686996042007"
     crossorigin="anonymous"></script>
  <!-- Google tag (gtag.js) -->
  <script async src="https://www.googletagmanager.com/gtag/js?id=G-YCVG85XVHF"></script>
  <script>
    window.dataLayer = window.dataLayer || [];
    function gtag(){dataLayer.push(arguments);}
    gtag('js', new Date());
    gtag('config', 'G-YCVG85XVHF');
  </script>

  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@300;400;500;600;700;900&family=Noto+Serif+KR:wght@400;600;700;900&display=swap" rel="stylesheet">
  <style>
    :root {
      --gold: #b38838;
      --gold-dark: #8c6721;
      --gold-light: #fbf5e8;
      --gold-border: #eed8a1;
      --ink: #1f242e;
      --sub: #5a6270;
      --bg: #f8f6f0;
      --card-bg: #ffffff;
      --line: #e8e3d8;
      --serif: 'Noto Serif KR', serif;
      --sans: 'Noto Sans KR', sans-serif;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      font-family: var(--sans);
      background-color: var(--bg);
      color: var(--ink);
      line-height: 1.65;
      -webkit-font-smoothing: antialiased;
    }
    a { color: inherit; }

    header.site-header {
      background: #ffffff;
      border-bottom: 1px solid var(--line);
      padding: 14px 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 10px;
      position: sticky;
      top: 0;
      z-index: 100;
      box-shadow: 0 1px 4px rgba(0,0,0,0.03);
    }
    .header-logo {
      display: flex;
      align-items: center;
      gap: 10px;
      text-decoration: none;
      color: var(--ink);
      font-weight: 700;
      font-size: 16.5px;
    }
    .header-logo span.badge {
      background: var(--gold-light);
      color: var(--gold-dark);
      border: 1px solid var(--gold-border);
      font-size: 11px;
      padding: 2px 8px;
      border-radius: 4px;
      font-weight: 600;
    }
    .header-nav {
      display: flex;
      align-items: center;
      flex-wrap: wrap;
      gap: 14px;
    }
    .header-nav a {
      font-size: 13px;
      color: var(--sub);
      text-decoration: none;
      font-weight: 500;
    }
    .header-nav a:hover { color: var(--gold-dark); }

    .container {
      max-width: 940px;
      margin: 0 auto;
      padding: 24px 16px 80px;
    }

    .hero-banner {
      background: linear-gradient(135deg, #242933 0%, #171b22 100%);
      color: #ffffff;
      border-radius: 18px;
      padding: 36px 28px;
      margin-bottom: 22px;
      text-align: center;
      position: relative;
      overflow: hidden;
      border: 1px solid #363d4a;
      box-shadow: 0 10px 30px rgba(0,0,0,0.12);
    }
    .hero-badge {
      display: inline-block;
      background: rgba(179, 136, 56, 0.22);
      border: 1px solid var(--gold);
      color: #ffd98a;
      font-size: 11.5px;
      font-weight: 700;
      letter-spacing: 1px;
      padding: 4px 14px;
      border-radius: 999px;
      margin-bottom: 14px;
    }
    .hero-banner h1 {
      font-family: var(--serif);
      font-size: 27px;
      font-weight: 700;
      line-height: 1.38;
      margin-bottom: 12px;
      letter-spacing: -0.4px;
      word-break: keep-all;
    }
    .hero-banner p {
      color: #c4cdd8;
      font-size: 14.5px;
      max-width: 680px;
      margin: 0 auto;
      word-break: keep-all;
      line-height: 1.7;
    }

    /* Revisit Banner */
    .revisit-banner {
      display: none;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 12px;
      background: #fdf6e7;
      border: 1.5px solid var(--gold-border);
      border-radius: 12px;
      padding: 12px 18px;
      margin-bottom: 18px;
      font-size: 13.5px;
      color: var(--ink);
    }
    .revisit-banner.is-visible { display: flex; }
    .revisit-banner strong { color: var(--gold-dark); }
    .btn-clear-profile {
      background: #ffffff;
      border: 1px solid var(--gold-border);
      color: var(--gold-dark);
      border-radius: 6px;
      padding: 6px 12px;
      font-size: 12.5px;
      font-weight: 700;
      cursor: pointer;
      font-family: inherit;
      transition: all 0.15s;
    }
    .btn-clear-profile:hover {
      background: var(--gold);
      color: #ffffff;
      border-color: var(--gold);
    }

    /* Input Card */
    .input-card {
      background: var(--card-bg);
      border: 1.5px solid var(--line);
      border-radius: 16px;
      padding: 26px 28px;
      margin-bottom: 28px;
      box-shadow: 0 4px 20px rgba(0,0,0,0.04);
    }
    .input-title {
      font-family: var(--serif);
      font-size: 18px;
      font-weight: 700;
      margin-bottom: 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 8px;
      border-bottom: 1.5px solid var(--line);
      padding-bottom: 14px;
    }
    .input-title span.sub-note {
      font-family: var(--sans);
      font-size: 12px;
      color: var(--sub);
      font-weight: 400;
    }
    .form-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 16px;
      margin-bottom: 18px;
    }
    .form-group {
      display: flex;
      flex-direction: column;
      gap: 6px;
    }
    .form-group label {
      font-size: 13px;
      font-weight: 600;
      color: var(--sub);
    }
    .form-group input[type="text"],
    .form-group input[type="number"],
    .form-group input[type="time"],
    .form-group select {
      padding: 11px 12px;
      border: 1px solid var(--line);
      border-radius: 8px;
      font-size: 14px;
      font-family: inherit;
      background: #fafaf8;
      color: var(--ink);
      transition: border-color 0.2s, background 0.2s;
    }
    .form-group input:focus, .form-group select:focus {
      border-color: var(--gold);
      background: #ffffff;
      outline: none;
    }
    .form-group input:disabled {
      background: #f0eee9;
      color: #9ca3af;
      cursor: not-allowed;
    }
    .form-radio-group {
      display: flex;
      gap: 8px;
      align-items: center;
      min-height: 44px;
      flex-wrap: nowrap;
    }
    .form-radio-group label {
      display: inline-flex;
      align-items: center;
      justify-content: center;
      flex: 1;
      gap: 6px;
      padding: 10px 8px;
      border: 1px solid var(--line);
      border-radius: 8px;
      background: #fafaf8;
      font-size: 13.5px;
      font-weight: 600;
      cursor: pointer;
      color: var(--ink);
      white-space: nowrap;
      transition: border-color 0.15s, background 0.15s;
    }
    .form-radio-group label:has(input:checked) {
      border-color: var(--gold);
      background: var(--gold-light);
      color: var(--gold-dark);
    }
    .time-unknown-chk, .remember-profile-chk {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      font-size: 13.5px;
      font-weight: 500;
      cursor: pointer;
      color: var(--ink);
      word-break: keep-all;
    }
    .form-radio-group input[type="radio"],
    .form-radio-group input[type="checkbox"],
    .time-unknown-chk input[type="checkbox"],
    .remember-profile-chk input[type="checkbox"] {
      width: auto;
      flex: 0 0 auto;
      margin: 0;
      accent-color: var(--gold);
    }
    .birth-date-row {
      display: flex;
      gap: 8px;
      align-items: center;
    }
    .birth-time-row {
      display: flex;
      gap: 10px;
      align-items: center;
    }
    .birth-time-row input[type="time"] {
      flex: 1;
      min-width: 115px;
    }
    .time-unknown-chk {
      white-space: nowrap;
      font-size: 13px !important;
      font-weight: 600 !important;
      color: var(--ink) !important;
      background: #faf8f2;
      border: 1px solid var(--line);
      padding: 10px 11px;
      border-radius: 8px;
    }
    .form-remember-row {
      margin: 4px 0 18px;
      padding: 11px 14px;
      background: #faf8f2;
      border: 1px solid var(--line);
      border-radius: 10px;
    }
    .remember-profile-chk {
      font-size: 13px;
      color: var(--sub);
      line-height: 1.45;
    }

    .btn-submit {
      width: 100%;
      background: linear-gradient(135deg, #b38838 0%, #8c6721 100%);
      color: #ffffff;
      border: none;
      border-radius: 10px;
      padding: 16px;
      font-size: 16px;
      font-weight: 700;
      font-family: inherit;
      cursor: pointer;
      box-shadow: 0 4px 14px rgba(179, 136, 56, 0.35);
      transition: transform 0.15s, box-shadow 0.15s;
    }
    .btn-submit:hover {
      transform: translateY(-1px);
      box-shadow: 0 6px 18px rgba(179, 136, 56, 0.45);
    }

    /* Result UI */
    .result-section { display: none; }
    .action-bar {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
      background: #ffffff;
      border: 1.5px solid var(--gold-border);
      border-radius: 14px;
      padding: 16px 20px;
      margin-bottom: 18px;
      box-shadow: 0 4px 16px rgba(179, 136, 56, 0.1);
    }
    .action-bar .info-text {
      font-size: 14px;
      font-weight: 600;
      color: var(--ink);
    }
    .action-bar .info-meta {
      font-size: 12px;
      color: var(--sub);
      font-weight: 400;
      margin-top: 2px;
    }
    .action-buttons {
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
    }
    .btn-print {
      border-radius: 8px;
      padding: 10px 15px;
      font-size: 13px;
      font-weight: 700;
      font-family: inherit;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      transition: all 0.2s;
    }
    .btn-print--today {
      background: linear-gradient(135deg, #b38838 0%, #8c6721 100%);
      color: #ffffff;
      border: 1px solid #8c6721;
    }
    .btn-print--today:hover {
      transform: translateY(-1px);
      box-shadow: 0 4px 12px rgba(179, 136, 56, 0.35);
    }
    .btn-print--full {
      background: linear-gradient(135deg, #242933 0%, #171b22 100%);
      color: #ffffff;
      border: 1px solid #363d4a;
    }
    .btn-print--full:hover {
      background: #363d4a;
      transform: translateY(-1px);
    }

    /* 2-Tab Navigation */
    .tab-nav {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 10px;
      margin-bottom: 22px;
      background: #efeae0;
      padding: 6px;
      border-radius: 12px;
      border: 1px solid var(--line);
    }
    .tab-btn {
      border: none;
      background: transparent;
      color: var(--sub);
      font-family: var(--serif);
      font-size: 15.5px;
      font-weight: 700;
      padding: 13px 16px;
      border-radius: 9px;
      cursor: pointer;
      transition: all 0.18s;
    }
    .tab-btn:hover { color: var(--ink); }
    .tab-btn.is-active {
      background: #ffffff;
      color: var(--ink);
      box-shadow: 0 2px 8px rgba(0,0,0,0.08);
      border-bottom: 2.5px solid var(--gold);
    }
    .tab-panel { display: none; }
    .tab-panel.is-active { display: block; }

    /* Tab 1: Today's Fortune */
    .today-hero {
      background: linear-gradient(135deg, #212631 0%, #141820 100%);
      color: #ffffff;
      border: 1.5px solid var(--gold);
      border-radius: 16px;
      padding: 26px 26px 24px;
      margin-bottom: 20px;
      box-shadow: 0 10px 26px rgba(0,0,0,0.14);
    }
    .today-hero-top {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      flex-wrap: wrap;
      gap: 14px;
      margin-bottom: 16px;
    }
    .today-date-row {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
    }
    .today-pill {
      display: inline-block;
      background: rgba(179, 136, 56, 0.22);
      border: 1px solid var(--gold);
      color: #ffd98a;
      font-size: 12px;
      font-weight: 700;
      padding: 4px 11px;
      border-radius: 999px;
    }
    .today-ganji-pill {
      display: inline-block;
      background: rgba(255, 255, 255, 0.08);
      border: 1px solid rgba(255, 255, 255, 0.22);
      color: #f3f4f6;
      font-size: 12px;
      font-weight: 600;
      padding: 4px 11px;
      border-radius: 999px;
      font-family: var(--serif);
    }
    .score-badge {
      background: linear-gradient(135deg, #c99c45 0%, #9b7326 100%);
      color: #ffffff;
      border-radius: 12px;
      padding: 8px 16px;
      text-align: center;
      min-width: 88px;
      box-shadow: 0 4px 12px rgba(179, 136, 56, 0.35);
    }
    .score-badge .score-num {
      font-family: var(--serif);
      font-size: 26px;
      font-weight: 900;
      line-height: 1.1;
    }
    .score-badge .score-lbl {
      font-size: 10.5px;
      letter-spacing: 0.5px;
      opacity: 0.92;
    }
    .today-headline {
      font-family: var(--serif);
      font-size: 21px;
      font-weight: 700;
      line-height: 1.45;
      color: #ffffff;
      margin-bottom: 10px;
      word-break: keep-all;
    }
    .today-hero-sub {
      font-size: 13px;
      color: #cbd5e1;
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
    }

    .panel-card {
      background: #ffffff;
      border: 1.5px solid var(--line);
      border-radius: 16px;
      padding: 24px;
      margin-bottom: 20px;
      box-shadow: 0 4px 16px rgba(0,0,0,0.03);
    }
    .panel-card--gold {
      border-color: var(--gold-border);
    }
    .card-title {
      font-family: var(--serif);
      font-size: 18px;
      font-weight: 700;
      margin-bottom: 14px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 8px;
    }
    .badge-row {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
    }
    .info-badge {
      display: inline-block;
      font-size: 11.5px;
      font-weight: 700;
      padding: 3px 10px;
      border-radius: 999px;
      background: var(--gold-light);
      color: var(--gold-dark);
      border: 1px solid var(--gold-border);
    }
    .info-badge--dark {
      background: #f1f5f9;
      color: #334155;
      border-color: #cbd5e1;
    }
    .info-badge--good {
      background: #ecfdf5;
      color: #065f46;
      border-color: #a7f3d0;
    }
    .info-badge--warn {
      background: #fff7ed;
      color: #9a3412;
      border-color: #fed7aa;
    }
    .body-copy {
      font-size: 14.5px;
      color: #374151;
      line-height: 1.78;
      word-break: keep-all;
    }

    .today-grid-2 {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 18px;
      margin-bottom: 20px;
    }
    .today-grid-2 .panel-card { margin-bottom: 0; }
    .caution-box {
      margin-top: 14px;
      padding: 11px 13px;
      background: #fffaf0;
      border: 1px solid #f5d89e;
      border-left: 3.5px solid var(--gold);
      border-radius: 8px;
      font-size: 12.5px;
      color: #5b4317;
      line-height: 1.55;
    }
    .caution-box strong { color: var(--gold-dark); }

    .rx-grid-4 {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 12px;
      margin-bottom: 18px;
    }
    .rx-item {
      background: #faf8f2;
      border: 1px solid var(--line);
      border-radius: 10px;
      padding: 12px 10px;
      text-align: center;
    }
    .rx-item .rx-label {
      font-size: 11.5px;
      color: var(--sub);
      font-weight: 600;
      margin-bottom: 4px;
    }
    .rx-item .rx-val {
      font-size: 14px;
      font-weight: 700;
      color: var(--ink);
      word-break: keep-all;
    }
    .rx-advice-box {
      background: var(--gold-light);
      border: 1px solid var(--gold-border);
      border-radius: 10px;
      padding: 16px 18px;
      font-size: 14.5px;
      color: #2d333f;
      line-height: 1.75;
      word-break: keep-all;
      font-family: var(--serif);
    }

    /* Tab 2: Wonkook, Ohaeng, Shinsal, Daewoon, Ilju */
    .wonkook-table {
      width: 100%;
      border-collapse: collapse;
      text-align: center;
      margin-bottom: 16px;
    }
    .wonkook-table th {
      background: #f7f4ee;
      padding: 10px 4px;
      font-size: 13px;
      font-weight: 700;
      border: 1px solid #e5ded0;
      color: var(--ink);
    }
    .wonkook-table td {
      padding: 12px 4px;
      border: 1px solid #e5ded0;
      vertical-align: middle;
    }
    .wonkook-table td.day-col {
      background: #fcf9f2;
      border-left: 2px solid var(--gold);
      border-right: 2px solid var(--gold);
    }
    .hanja-large {
      font-family: var(--serif);
      font-size: 32px;
      font-weight: 700;
      line-height: 1.1;
    }
    .ten-god-label {
      font-size: 12px;
      font-weight: 600;
      color: var(--sub);
    }
    .stage-badge {
      display: inline-block;
      font-size: 11px;
      font-weight: 700;
      color: #1d4ed8;
      background: #eff6ff;
      padding: 2px 6px;
      border-radius: 4px;
      margin-top: 4px;
    }

    .yongsin-detail-box {
      margin-top: 16px;
      padding: 15px 16px;
      background: #faf8f2;
      border: 1px solid var(--gold-border);
      border-radius: 10px;
      font-size: 13.5px;
      line-height: 1.7;
      color: #374151;
    }
    .yongsin-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
      gap: 10px;
      margin-bottom: 10px;
    }
    .yongsin-pill {
      background: #ffffff;
      border: 1px solid var(--line);
      border-radius: 8px;
      padding: 8px 12px;
      font-size: 12.5px;
    }
    .yongsin-pill strong { color: var(--gold-dark); }

    .shinsal-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
      gap: 10px;
      margin-top: 10px;
    }
    .shinsal-item {
      background: #faf9f6;
      border: 1px solid var(--line);
      border-radius: 9px;
      padding: 11px 13px;
    }
    .shinsal-item-head {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 4px;
      font-size: 13px;
      font-weight: 700;
      color: var(--ink);
    }
    .shinsal-pos {
      font-size: 11px;
      color: var(--gold-dark);
      background: var(--gold-light);
      padding: 1px 7px;
      border-radius: 4px;
    }
    .shinsal-desc {
      font-size: 12px;
      color: var(--sub);
      line-height: 1.5;
    }

    .rel-block {
      margin-top: 16px;
      padding-top: 14px;
      border-top: 1px dashed var(--line);
    }
    .rel-block h4 {
      font-size: 13.5px;
      font-weight: 700;
      color: var(--ink);
      margin-bottom: 8px;
    }
    .rel-list {
      display: flex;
      flex-direction: column;
      gap: 8px;
    }
    .rel-row {
      background: #faf9f6;
      border-left: 3px solid var(--gold);
      padding: 9px 12px;
      border-radius: 6px;
      font-size: 13px;
      color: #374151;
    }
    .rel-row strong { color: var(--ink); }

    .daewoon-meta {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 14px;
      font-size: 12.5px;
    }
    .daewoon-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 10px;
    }
    .daewoon-card {
      background: #faf9f6;
      border: 1px solid var(--line);
      border-radius: 10px;
      padding: 12px 10px;
      text-align: center;
      transition: border-color 0.15s;
    }
    .daewoon-card.is-current {
      background: #fdf6e7;
      border: 1.5px solid var(--gold);
    }
    .dw-age { font-size: 11.5px; font-weight: 700; color: var(--gold-dark); }
    .dw-gz { font-family: var(--serif); font-size: 22px; font-weight: 700; color: var(--ink); margin: 4px 0 2px; }
    .dw-gz-kr { font-size: 11.5px; color: var(--sub); margin-bottom: 4px; }
    .dw-gods { font-size: 11.5px; font-weight: 600; color: #374151; }
    .dw-stage {
      display: inline-block;
      margin-top: 4px;
      font-size: 10.5px;
      color: #1d4ed8;
      background: #eff6ff;
      padding: 1px 6px;
      border-radius: 4px;
      font-weight: 700;
    }
    .dw-advice-note {
      margin-top: 14px;
      padding: 12px 14px;
      background: var(--gold-light);
      border: 1px solid var(--gold-border);
      border-radius: 9px;
      font-size: 13px;
      color: #374151;
    }

    /* Ilju Deep Career Analysis Card */
    .ilju-card {
      background: #ffffff;
      border: 1.5px solid var(--gold-border);
      border-radius: 16px;
      padding: 26px;
      margin-bottom: 20px;
      box-shadow: 0 6px 20px rgba(179, 136, 56, 0.08);
    }
    .ilju-header {
      display: flex;
      align-items: center;
      gap: 16px;
      border-bottom: 1.5px solid #f1ece2;
      padding-bottom: 18px;
      margin-bottom: 20px;
    }
    .ilju-emblem {
      width: 60px;
      height: 60px;
      border-radius: 14px;
      background: linear-gradient(135deg, #b38838 0%, #8c6721 100%);
      color: #ffffff;
      display: flex;
      align-items: center;
      justify-content: center;
      font-family: var(--serif);
      font-size: 25px;
      font-weight: 700;
      flex-shrink: 0;
      box-shadow: 0 4px 12px rgba(179, 136, 56, 0.3);
    }
    .ilju-title-wrap h3 {
      font-family: var(--serif);
      font-size: 21px;
      font-weight: 700;
      color: var(--ink);
      margin-bottom: 4px;
    }
    .ilju-title-wrap p {
      font-size: 13.5px;
      color: var(--gold-dark);
      font-weight: 600;
    }
    .ilju-section { margin-bottom: 16px; }
    .ilju-section h4 {
      font-size: 14px;
      font-weight: 700;
      color: var(--ink);
      margin-bottom: 6px;
    }
    .ilju-section p {
      font-size: 14px;
      color: #4b5563;
      line-height: 1.72;
      word-break: keep-all;
      background: #faf9f6;
      padding: 12px 14px;
      border-radius: 8px;
      border-left: 3px solid var(--gold);
    }
    .master-advice-box {
      background: var(--gold-light);
      border: 1px solid var(--gold-border);
      border-radius: 10px;
      padding: 16px;
      margin-top: 20px;
    }
    .master-advice-box h4 {
      color: var(--gold-dark);
      font-size: 14px;
      font-weight: 700;
      margin-bottom: 6px;
    }
    .master-advice-box p {
      font-size: 14px;
      color: #374151;
      line-height: 1.68;
      font-style: italic;
    }

    /* Conversion Banner */
    .conversion-banner {
      background: linear-gradient(135deg, #1c202a 0%, #12151c 100%);
      color: #ffffff;
      border: 1.5px solid var(--gold);
      border-radius: 16px;
      padding: 26px;
      margin-top: 22px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      flex-wrap: wrap;
      gap: 20px;
      box-shadow: 0 10px 25px rgba(0,0,0,0.15);
    }
    .banner-text { flex: 1; min-width: 260px; }
    .banner-badge {
      display: inline-block;
      background: rgba(179, 136, 56, 0.25);
      border: 1px solid var(--gold);
      color: #ffd98a;
      font-size: 11px;
      font-weight: 700;
      padding: 3px 10px;
      border-radius: 4px;
      margin-bottom: 8px;
    }
    .banner-text h3 {
      font-family: var(--serif);
      font-size: 19.5px;
      font-weight: 700;
      line-height: 1.4;
      margin-bottom: 8px;
      color: #ffffff;
      word-break: keep-all;
    }
    .banner-text p {
      font-size: 13.5px;
      color: #a0aec0;
      line-height: 1.62;
      word-break: keep-all;
    }
    .banner-cta {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 8px;
    }
    .btn-gung {
      background: linear-gradient(135deg, #b38838 0%, #8c6721 100%);
      color: #ffffff;
      font-size: 14.5px;
      font-weight: 700;
      text-decoration: none;
      padding: 13px 22px;
      border-radius: 8px;
      box-shadow: 0 4px 14px rgba(179, 136, 56, 0.4);
      white-space: nowrap;
      transition: all 0.2s;
    }
    .btn-gung:hover {
      transform: translateY(-2px);
      box-shadow: 0 6px 18px rgba(179, 136, 56, 0.55);
    }
    .btn-switch-wonkook {
      background: rgba(255, 255, 255, 0.08);
      color: #ffd98a;
      border: 1px solid rgba(255, 217, 138, 0.45);
      border-radius: 8px;
      padding: 8px 14px;
      font-size: 12.5px;
      font-weight: 600;
      font-family: inherit;
      cursor: pointer;
      white-space: nowrap;
      transition: background 0.15s;
    }
    .btn-switch-wonkook:hover {
      background: rgba(255, 255, 255, 0.16);
    }

    /* Print Preview Area */
    .print-preview-head {
      margin-top: 34px;
      padding: 14px 18px;
      background: #ffffff;
      border: 1px solid var(--line);
      border-radius: 12px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 8px;
    }
    .print-preview-head h3 {
      font-family: var(--serif);
      font-size: 16px;
      font-weight: 700;
    }
    .print-preview-head span {
      font-size: 12.5px;
      color: var(--sub);
    }
    #print-pages {
      display: flex;
      flex-direction: column;
      gap: 24px;
      align-items: center;
      margin-top: 18px;
    }
    .print-page {
      background: #ffffff;
      box-shadow: 0 6px 24px rgba(0,0,0,0.08);
      border-radius: 4px;
      overflow: hidden;
      max-width: 100%;
    }
    .print-page svg {
      display: block;
      width: 100%;
      height: auto;
    }

    /* Static Bottom SEO Guide (#saju-guide) */
    .saju-guide {
      margin-top: 44px;
      background: #ffffff;
      border: 1.5px solid var(--line);
      border-radius: 18px;
      padding: 34px 30px;
      box-shadow: 0 4px 20px rgba(0,0,0,0.03);
    }
    .saju-guide h2 {
      font-family: var(--serif);
      font-size: 22px;
      font-weight: 700;
      color: var(--ink);
      border-bottom: 2px solid var(--gold);
      padding-bottom: 12px;
      margin-bottom: 20px;
    }
    .saju-guide h3 {
      font-family: var(--serif);
      font-size: 17.5px;
      font-weight: 700;
      color: var(--ink);
      margin: 26px 0 10px;
      padding-left: 10px;
      border-left: 3.5px solid var(--gold);
    }
    .saju-guide p {
      font-size: 14.5px;
      color: #374151;
      line-height: 1.8;
      margin-bottom: 12px;
      word-break: keep-all;
    }
    .guide-table-wrap {
      overflow-x: auto;
      margin: 14px 0 22px;
    }
    .guide-table {
      width: 100%;
      border-collapse: collapse;
      font-size: 13px;
      min-width: 560px;
    }
    .guide-table th {
      background: #f7f4ee;
      color: var(--ink);
      font-weight: 700;
      padding: 10px 10px;
      border: 1px solid #e5ded0;
      text-align: left;
    }
    .guide-table td {
      padding: 9px 10px;
      border: 1px solid #e5ded0;
      color: #374151;
      line-height: 1.55;
      vertical-align: top;
    }
    .guide-table tr:nth-child(even) td {
      background: #fcfbf8;
    }
    .signal-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 14px;
      margin: 14px 0 20px;
    }
    .signal-card {
      background: #faf9f6;
      border: 1px solid var(--line);
      border-radius: 10px;
      padding: 15px 16px;
    }
    .signal-card h4 {
      font-size: 14.5px;
      font-weight: 700;
      color: var(--gold-dark);
      margin-bottom: 6px;
    }
    .signal-card p {
      font-size: 13.5px;
      margin-bottom: 0;
      line-height: 1.68;
    }
    .faq-list {
      display: flex;
      flex-direction: column;
      gap: 10px;
      margin-top: 12px;
    }
    .faq-item {
      border: 1px solid var(--line);
      border-radius: 10px;
      background: #faf9f6;
      padding: 12px 16px;
    }
    .faq-item summary {
      cursor: pointer;
      font-weight: 700;
      font-size: 14px;
      color: var(--ink);
      list-style: none;
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
    }
    .faq-item summary::after {
      content: "+";
      font-size: 18px;
      color: var(--gold-dark);
      font-weight: 700;
      flex-shrink: 0;
    }
    .faq-item[open] summary::after {
      content: "-";
    }
    .faq-item p {
      margin-top: 10px;
      margin-bottom: 0;
      font-size: 13.5px;
      color: #4b5563;
      line-height: 1.72;
      padding-top: 10px;
      border-top: 1px dashed var(--line);
    }

    .internal-tools-grid {
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 12px;
      margin-top: 14px;
    }
    .internal-tool-card {
      display: block;
      text-decoration: none;
      background: #faf9f6;
      border: 1px solid var(--line);
      border-radius: 10px;
      padding: 14px 16px;
      transition: transform 0.15s, box-shadow 0.15s, border-color 0.15s;
    }
    .internal-tool-card:hover {
      transform: translateY(-2px);
      border-color: var(--gold);
      box-shadow: 0 4px 14px rgba(0,0,0,0.06);
    }
    .internal-tool-card strong {
      display: block;
      font-size: 14px;
      color: var(--ink);
      margin-bottom: 4px;
    }
    .internal-tool-card span {
      display: block;
      font-size: 12.5px;
      color: var(--sub);
      line-height: 1.5;
    }

    .site-footer {
      text-align: center;
      padding: 26px 16px;
      font-size: 12.5px;
      color: var(--sub);
      border-top: 1px solid var(--line);
      background: #ffffff;
    }
    .site-footer a { text-decoration: underline; }

    .info-text, .info-meta, .card-title, .banner-badge, .print-preview-head h3, .print-preview-head span { word-break: keep-all; }
    .ohaeng-grid { display: grid; grid-template-columns: repeat(5, minmax(0, 1fr)); gap: 8px; }
    .ohaeng-cell { background: #fff; padding: 9px 4px; border-radius: 8px; border: 1px solid #e5ded0; text-align: center; min-width: 0; }
    .ohaeng-cell .oe-name { display: inline; font-weight: 700; margin-right: 4px; }
    .ohaeng-cell .oe-stat { display: inline; font-size: 12px; color: #6b7280; white-space: nowrap; }
    .ohaeng-cell .oe-pct { display: inline; font-size: 11px; color: #6b7280; white-space: nowrap; }

    @media (max-width: 720px) {
      .today-grid-2, .signal-grid, .internal-tools-grid { grid-template-columns: 1fr; }
      .rx-grid-4 { grid-template-columns: repeat(2, 1fr); }
      .daewoon-grid { grid-template-columns: repeat(2, 1fr); }
      .tab-btn { font-size: 13.5px; padding: 11px 8px; word-break: keep-all; }
      .hero-banner { padding: 24px 16px; }
      .hero-banner h1 { font-size: 20px; }
      .hero-banner p { font-size: 13.5px; }
      .input-card, .saju-guide { padding: 20px 16px; }
      .today-hero { padding: 20px 16px; }
      .today-headline { font-size: 18px; }
      .panel-card, .ilju-card { padding: 18px 15px; }
      .ilju-header { gap: 12px; }
      .ilju-emblem { width: 50px; height: 50px; font-size: 21px; }
      .ilju-title-wrap h3 { font-size: 18px; word-break: keep-all; }
      /* Mobile: prevent horizontal overflow & keep controls aligned */
      html, body { overflow-x: clip; }
      .container { padding-left: 12px; padding-right: 12px; }
      header.site-header { padding: 12px; gap: 8px; }
      .header-logo { flex-wrap: wrap; min-width: 0; }
      .header-nav {
        width: 100%;
        flex-wrap: nowrap;
        overflow-x: auto;
        -webkit-overflow-scrolling: touch;
        gap: 6px;
        padding-top: 8px;
        border-top: 1px solid var(--line);
        scrollbar-width: none;
      }
      .header-nav::-webkit-scrollbar { display: none; }
      .header-nav a {
        flex: 0 0 auto;
        white-space: nowrap;
        padding: 5px 10px;
        border-radius: 999px;
        background: #faf8f2;
        border: 1px solid var(--line);
        font-size: 12.5px;
      }
      .form-grid { grid-template-columns: 1fr; }
      .form-grid > .form-group { grid-column: auto !important; min-width: 0; }
      .form-group input[type="text"],
      .form-group input[type="number"],
      .form-group input[type="time"],
      .form-group select { width: 100%; min-width: 0; box-sizing: border-box; }
      .form-group input[type="radio"],
      .form-group input[type="checkbox"] { width: auto !important; flex: 0 0 auto; }
      .birth-date-row { flex-wrap: nowrap; gap: 6px; align-items: stretch; }
      .birth-date-row > div { min-width: 0; }
      .birth-date-row input, .birth-date-row select { height: 44px; box-sizing: border-box; }
      .ohaeng-grid { gap: 6px; }
      .ohaeng-cell { padding: 8px 2px; }
      .ohaeng-cell .oe-name { display: block; margin-right: 0; font-size: 15px; margin-bottom: 2px; }
      .ohaeng-cell .oe-stat { display: block; font-size: 11.5px; font-weight: 600; color: #374151; line-height: 1.25; }
      .ohaeng-cell .oe-pct { display: block; font-size: 10.5px; color: #6b7280; line-height: 1.25; }
      .birth-time-row { flex-wrap: nowrap; gap: 8px; }
      .birth-time-row input[type="time"] { flex: 1 1 auto; width: auto; min-width: 0; }
      .time-unknown-chk { flex: 0 0 auto; white-space: nowrap; padding: 10px 10px; }
      .action-bar { flex-direction: column; align-items: stretch; padding: 16px; gap: 12px; }
      .action-buttons { display: grid; grid-template-columns: 1fr; gap: 8px; width: 100%; }
      .btn-print { width: 100%; justify-content: center; text-align: center; }
      #wonkook-table-wrap { overflow-x: auto; -webkit-overflow-scrolling: touch; }
      .wonkook-table { min-width: 320px; }
      .conversion-banner { flex-direction: column; align-items: stretch; padding: 22px 18px; gap: 16px; }
      .banner-text { min-width: 0; width: 100%; }
      .banner-text h3 { font-size: 18px; }
      .banner-cta { width: 100%; align-items: stretch; }
      .btn-gung, .btn-switch-wonkook { width: 100%; white-space: normal; text-align: center; box-sizing: border-box; }
    }

    /* Media Print Specifics */
    @media print {
      body { background: #ffffff !important; }
      header.site-header, .hero-banner, .revisit-banner, .input-card, .action-bar, .tab-nav, .tab-panel, .conversion-banner, .print-preview-head, .saju-guide, .site-footer, .noprint {
        display: none !important;
      }
      .container { max-width: 100% !important; margin: 0 !important; padding: 0 !important; }
      .result-section { display: block !important; }
      #print-pages { gap: 0 !important; margin: 0 !important; }
      body[data-print-mode="today"] .print-full-only {
        display: none !important;
      }
      .print-page {
        box-shadow: none !important;
        border-radius: 0 !important;
        page-break-after: always !important;
        page-break-inside: avoid !important;
      }
      .print-page:last-child {
        page-break-after: auto !important;
      }
      .print-page svg {
        width: 100% !important;
        height: 100vh !important;
      }
    }
  </style>
</head>
<body>

  <!-- Site Header -->
  <header class="site-header noprint">
    <a href="../" class="header-logo">
      <span>Salartool × 사주문답 궁</span>
      <span class="badge">공동기획</span>
    </a>
    <nav class="header-nav">
      <a href="../">계산기 홈</a>
      <a href="../saju-reverse/">사주 역산기</a>
      <a href="../severance/">퇴직금</a>
      <a href="../loan/">대출이자</a>
      <a href="../savings/">적금·연차</a>
      <a href="#saju-guide">명리 가이드</a>
    </nav>
  </header>

  <div class="container">

    <!-- Hero Banner -->
    <section class="hero-banner noprint">
      <div class="hero-badge">살라툴 × 사주문답 궁 공동기획</div>
      <h1>무료 사주 · 오늘의 운세 · 정통 만세력 계산기</h1>
      <p>매일 확인하는 오늘의 직장·재물 일진 처방전부터, 양력·음력·윤달 기반 정통 사주 4기둥 원국·오행 용신·10년 대운·신살·60갑자 일주 감명까지 회원가입과 서버 전송 없이 100% 무료로 확인하세요.</p>
    </section>

    <!-- Revisit Banner -->
    <div id="revisit-banner" class="revisit-banner noprint">
      <span id="revisit-msg">저장된 출생 정보로 오늘의 운세를 자동으로 불러왔습니다. (브라우저 전용 · 서버 전송 없음)</span>
      <button type="button" id="btn-clear-profile" class="btn-clear-profile">저장 정보 초기화</button>
    </div>

    <!-- Input Form Card -->
    <section class="input-card noprint">
      <div class="input-title">
        <span>나의 출생 정보 입력</span>
        <span class="sub-note">살라툴과 사주문답 궁(宮)이 정밀 분석합니다</span>
      </div>
      <form id="saju-form">
        <div class="form-grid">
          <div class="form-group">
            <label for="user-name">이름 (또는 닉네임)</label>
            <input type="text" id="user-name" value="내담자" placeholder="이름을 입력하세요" required>
          </div>
          <div class="form-group">
            <label>성별</label>
            <div class="form-radio-group">
              <label><input type="radio" name="gender" value="male" checked> 남성</label>
              <label><input type="radio" name="gender" value="female"> 여성</label>
            </div>
          </div>
          <div class="form-group">
            <label>양력 / 음력 · 윤달</label>
            <div class="form-radio-group">
              <label><input type="radio" name="cal-type" value="solar" checked> 양력</label>
              <label><input type="radio" name="cal-type" value="lunar"> 음력</label>
              <label><input type="checkbox" id="is-leap"> 윤달</label>
            </div>
          </div>
        </div>

        <div class="form-grid">
          <div class="form-group" style="grid-column: span 2;">
            <label>생년월일 (연도 4자리 · 월 · 일)</label>
            <div class="birth-date-row">
              <div style="flex: 1.4; position: relative;">
                <input type="number" id="birth-year" value="1990" min="1900" max="2099" placeholder="연도 4자리 (예: 1990)" required style="width: 100%; padding-right: 28px;" oninput="if(this.value.length>4) this.value=this.value.slice(0,4);">
                <span style="position: absolute; right: 10px; top: 50%; transform: translateY(-50%); font-size: 13px; color: var(--sub); pointer-events: none;">년</span>
              </div>
              <div style="flex: 1;">
                <select id="birth-month" required style="width: 100%;" aria-label="출생 월"></select>
              </div>
              <div style="flex: 1;">
                <select id="birth-day" required style="width: 100%;" aria-label="출생 일"></select>
              </div>
            </div>
          </div>
          <div class="form-group">
            <label for="birth-time">태어난 시간</label>
            <div class="birth-time-row">
              <input type="time" id="birth-time" value="12:00">
              <label class="time-unknown-chk"><input type="checkbox" id="time-unknown"> 시간 모름</label>
            </div>
          </div>
          <div class="form-group">
            <label for="birth-city">출생 도시 (진태양시 경도 보정)</label>
            <select id="birth-city"></select>
          </div>
        </div>

        <div class="form-remember-row">
          <label class="remember-profile-chk">
            <input type="checkbox" id="remember-profile" checked>
            내 출생 정보 브라우저 자동 기억 (내일 재방문 시 1초 열람 · 서버 전송 없음)
          </label>
        </div>

        <button type="submit" class="btn-submit">
          오늘의 운세 · 정통 사주 원국 풀기
        </button>
      </form>
    </section>

    <!-- Result Area -->
    <main id="result-area" class="result-section">

      <!-- Action Bar -->
      <div class="action-bar noprint">
        <div>
          <div class="info-text">
            <strong><span id="res-name"></span></strong>님의 오늘의 일진과 정통 만세력 감명이 완성되었습니다.
          </div>
          <div class="info-meta" id="res-meta"></div>
        </div>
        <div class="action-buttons">
          <button type="button" class="btn-print btn-print--today" id="btn-print-today">
            오늘의 운세 1P 처방전 인쇄 / PDF
          </button>
          <button type="button" class="btn-print btn-print--full" id="btn-print-full">
            전체 사주 리포트(4P) 인쇄 / PDF
          </button>
        </div>
      </div>

      <!-- 2-Tab Navigation -->
      <div class="tab-nav noprint" role="tablist" aria-label="사주 분석 결과 탭">
        <button type="button" class="tab-btn is-active" id="tab-today" role="tab" aria-selected="true" aria-controls="panel-today">
          오늘의 직장·재물 운세
        </button>
        <button type="button" class="tab-btn" id="tab-wonkook" role="tab" aria-selected="false" aria-controls="panel-wonkook">
          평생 사주 원국 · 정통 만세력
        </button>
      </div>

      <!-- TAB 1: Today's Fortune -->
      <section id="panel-today" class="tab-panel is-active noprint" role="tabpanel" aria-labelledby="tab-today">

        <!-- Hero Card -->
        <div class="today-hero">
          <div class="today-hero-top">
            <div>
              <div class="today-date-row">
                <span class="today-pill" id="today-date-label">2026년 12월 02일 (수) · KST</span>
                <span class="today-ganji-pill" id="today-ganji-label">오늘의 일진: 甲寅 (갑인일)</span>
              </div>
            </div>
            <div class="score-badge">
              <div class="score-num" id="today-score-num">88점</div>
              <div class="score-lbl">오늘의 일진 지수</div>
            </div>
          </div>
          <h2 class="today-headline" id="today-headline"></h2>
          <div class="today-hero-sub" id="today-hero-sub"></div>
        </div>

        <!-- Total Summary Card -->
        <div class="panel-card panel-card--gold">
          <div class="card-title">
            <span>오늘의 일진 총평</span>
            <div class="badge-row">
              <span class="info-badge" id="today-sipsung-badge"></span>
              <span class="info-badge" id="today-yongsin-badge"></span>
            </div>
          </div>
          <p class="body-copy" id="today-total-summary"></p>
        </div>

        <!-- 2-Column Grid: Work & Money -->
        <div class="today-grid-2">
          <div class="panel-card">
            <div class="card-title">
              <span>직장·결재운</span>
              <span class="info-badge info-badge--dark" id="today-branch-rel-badge"></span>
            </div>
            <p class="body-copy" id="today-work-luck"></p>
          </div>
          <div class="panel-card">
            <div class="card-title">
              <span>재물·투자운</span>
              <span class="info-badge" id="today-money-badge"></span>
            </div>
            <p class="body-copy" id="today-money-luck"></p>
            <div class="caution-box">
              <strong>오늘의 주의 시간대: <span id="today-caution-time"></span></strong><br>
              중요 결재, 신규 계약 서명, 충동적인 매매 결정은 해당 시간대를 피해 진행하는 편이 유리합니다.
            </div>
          </div>
        </div>

        <!-- Master Prescription Card -->
        <div class="panel-card panel-card--gold">
          <div class="card-title">
            <span>혜원(彗圓) 선생의 일일 개운 처방전</span>
            <span class="info-badge" id="today-rx-element-badge"></span>
          </div>
          <div class="rx-grid-4">
            <div class="rx-item">
              <div class="rx-label">행운 오행 · 컬러</div>
              <div class="rx-val" id="rx-color"></div>
            </div>
            <div class="rx-item">
              <div class="rx-label">행운 숫자</div>
              <div class="rx-val" id="rx-numbers"></div>
            </div>
            <div class="rx-item">
              <div class="rx-label">길방 방향</div>
              <div class="rx-val" id="rx-direction"></div>
            </div>
            <div class="rx-item">
              <div class="rx-label">시너지 초성 자음</div>
              <div class="rx-val" id="rx-consonants"></div>
            </div>
          </div>
          <div class="rx-advice-box" id="rx-advice"></div>
        </div>

        <!-- Dynamic Funnel Banner -->
        <section class="conversion-banner">
          <div class="banner-text">
            <div class="banner-badge">정통 명리학 전문관 · 사주문답 궁(宮)</div>
            <h3 id="today-funnel-headline"></h3>
            <p>일진의 기운은 <strong>타고난 사주 원국과 10년 대운의 물길</strong> 위에서 작용합니다. 먼저 내 평생 사주 원국과 대운표를 살펴보시고, 더 깊은 이직·재물 해법이 필요하다면 50페이지 정밀 감명서로 확인해 보시기 바랍니다.</p>
          </div>
          <div class="banner-cta">
            <a href="https://easysaju.kr/?utm_source=salartool&utm_medium=referral&utm_campaign=saju_result" target="_blank" rel="noopener" class="btn-gung">
              사주문답 궁(宮) 50P 처방전 받기 →
            </a>
            <button type="button" id="btn-goto-wonkook" class="btn-switch-wonkook">
              평생 타고난 사주 원국 · 대운표 탭 이어보기 →
            </button>
          </div>
        </section>

      </section>

      <!-- TAB 2: Lifetime Wonkook, Shinsal, Daewoon & 60-Ilju -->
      <section id="panel-wonkook" class="tab-panel noprint" role="tabpanel" aria-labelledby="tab-wonkook">

        <!-- 1. Wonkook Card + Ohaeng + Yongsin Reason -->
        <div class="panel-card">
          <div class="card-title">
            <span>사주 4기둥 원국표 (四柱原局)</span>
            <span style="font-size:12px; font-family:var(--sans); color:var(--sub);">살라툴 × 사주문답 궁 정밀 만세력</span>
          </div>
          <div id="wonkook-table-wrap"></div>
          <div id="ohaeng-bar-wrap" style="margin-top:18px;"></div>
          <div id="yongsin-detail-wrap"></div>
        </div>

        <!-- 2. Shinsal + Gongmang + Relations Card -->
        <div class="panel-card" id="shinsal-relations-card">
          <div class="card-title">
            <span>보유 길신·신살(神殺) · 공망(空亡) · 합충형파해 분석</span>
            <span style="font-size:12px; font-family:var(--sans); color:var(--sub);">명리 원국 상호작용</span>
          </div>
          <div id="shinsal-relations-wrap"></div>
        </div>

        <!-- 3. 10-Year Daewoon Flow Card -->
        <div class="panel-card" id="daewoon-card">
          <div class="card-title">
            <span>10년 대운 흐름표 (大運)</span>
            <span style="font-size:12px; font-family:var(--sans); color:var(--sub);" id="daewoon-sub-label"></span>
          </div>
          <div id="daewoon-wrap"></div>
        </div>

        <!-- 4. Ilju Deep Career Analysis Card -->
        <div class="ilju-card" id="ilju-analysis-card">
          <div class="ilju-header">
            <div class="ilju-emblem" id="ilju-emblem-text">甲子</div>
            <div class="ilju-title-wrap">
              <h3 id="ilju-main-title">푸른 쥐 · 자수성가형 총괄 기획자</h3>
              <p id="ilju-sub-title">일주(日柱): 甲子 · 정인 · 12운성: 목욕</p>
            </div>
          </div>

          <div class="ilju-section">
            <h4>[타고난 본성과 천성]</h4>
            <p id="ilju-nature"></p>
          </div>
          <div class="ilju-section">
            <h4>[직장 및 조직 스타일]</h4>
            <p id="ilju-workplace"></p>
          </div>
          <div class="ilju-section">
            <h4>[재물 그릇과 자산 관리]</h4>
            <p id="ilju-money"></p>
          </div>
          <div class="ilju-section">
            <h4>[이직 및 커리어 변곡점]</h4>
            <p id="ilju-career"></p>
          </div>

          <div class="master-advice-box">
            <h4>혜원(彗圓) 선생의 비전 처방</h4>
            <p id="ilju-advice"></p>
          </div>
        </div>

        <!-- 5. Conversion Banner to Jieungak Report (Gung) -->
        <section class="conversion-banner">
          <div class="banner-text">
            <div class="banner-badge">정통 명리학 전문관 · 사주문답 궁(宮)</div>
            <h3>올해 이직해야 할까? 내 진짜 10년 대운이 궁금하다면</h3>
            <p>사주 원국과 대운의 큰 틀 위에 <strong>올해 세운과 월운의 합충·재물·이직 처방전</strong>까지 한눈에 보고 싶다면 사주문답 궁 50페이지 정밀 감명서로 내 인생의 물길을 확인해 보시기 바랍니다.</p>
          </div>
          <div class="banner-cta">
            <a href="https://easysaju.kr/?utm_source=salartool&utm_medium=referral&utm_campaign=saju_result" target="_blank" rel="noopener" class="btn-gung">
              사주문답 궁(宮) 50P 처방전 받기 →
            </a>
            <span style="font-size:11px; color:#a0aec0;">모바일 1:1 맞춤형 감명서</span>
          </div>
        </section>

      </section>

      <!-- Print Preview Header & High-Res SVG Print Pages Container (A4 4-Page) -->
      <div class="print-preview-head noprint">
        <h3>A4 인쇄 · PDF 저장 리포트 미리보기 (총 4페이지)</h3>
        <span>1~3P 평생 사주 원국 · 일주 리포트 / 4P 오늘의 운세 1P 단독 처방전</span>
      </div>
      <div id="print-pages"></div>

    </main>

    <!-- Static Bottom SEO Guide Section -->
    <article id="saju-guide" class="saju-guide noprint">
      <h2>정통 만세력 · 오늘의 운세 · 직장인 명리 완벽 가이드</h2>
      <p>사주명리학(四柱命理學)은 태어난 연·월·일·시의 네 기둥(사주)과 여덟 글자(팔자)를 바탕으로 타고난 기질, 조직 내 역할, 재물의 흐름, 그리고 시간의 변화에 따른 운의 물길을 읽어내는 동양의 실전 통계 철학입니다. 본 서비스는 100% 브라우저 내부 연산을 통해 양력·음력·윤달 변환과 진태양시 경도 보정을 거친 정통 만세력을 산출하며, 매일 바뀌는 한국 표준시(KST) 일진과 개인의 사주 원국을 교차 분석해 실무에 바로 적용할 수 있는 오늘의 직장·재물 처방전을 무료로 제공합니다.</p>

      <h3>1. 사주팔자 원국과 오늘의 일진(日辰) 읽는 법</h3>
      <p>만세력 원국표는 오른쪽에서 왼쪽으로 <strong>년주(年柱 · 조상과 초년) → 월주(月柱 · 사회궁과 직업 환경) → 일주(日柱 · 나와 배우자궁) → 시주(時柱 · 말년과 내면·결실)</strong> 순서로 배열됩니다. 이 가운데 일주 천간인 <strong>일간(日干)</strong>은 사주의 주인인 나 자신을 뜻하며, 나머지 일곱 글자가 일간과 맺는 관계를 10신(十神)으로 해석합니다. 직장인의 경우 사회적 무대이자 직장을 상징하는 <strong>월지(月支)</strong>와 내 삶의 중심축인 <strong>일지(日支)</strong>에 오늘의 일진 지지가 합(合)을 이루면 상사 결재나 협업이 순조로워지고, 반대로 충(沖)이나 형(刑)이 걸리면 일정 변동과 소통 점검이 필요한 날로 풀이합니다.</p>
      <p>정확한 사주 분석을 위해서는 달력과 시간 보정이 필수적입니다. 정통 만세력은 음력 설이 아니라 <strong>입춘(立春)</strong> 등 24절기의 절입 시각을 기준으로 해와 달이 바뀝니다. 또한 한국 표준시(동경 135도)와 한반도 실제 경도(서울 126.98도, 부산 129.07도 등) 사이에는 약 23분에서 34분의 시차가 존재하므로 출생 도시의 진태양시 보정과 서머타임, 1954~1961년 옛 표준시(127.5도) 보정을 함께 적용해야 자시(子時) 경계의 일주·시주 오차를 막을 수 있습니다.</p>

      <h3>2. 10신(十神) · 12운성(十二運星) 핵심 비교표</h3>
      <p>사주 원국표와 오늘의 운세에 등장하는 10신과 12운성의 의미를 한눈에 파악할 수 있도록 직장인 실무 및 자산 관점 핵심 요약표를 정리했습니다.</p>

      <div class="guide-table-wrap">
        <table class="guide-table">
          <thead>
            <tr>
              <th>구분</th>
              <th>십신(十神)</th>
              <th>오행 관계</th>
              <th>직장·조직 역할</th>
              <th>재물·투자 및 일진 활용</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>비겁</td>
              <td>비견(比肩) · 겁재(劫財)</td>
              <td>나와 같은 오행</td>
              <td>독립성, 동료 협업, 경쟁 주도권</td>
              <td>단독 과업 돌파에 유리하나 지출·동업 경계 필요</td>
            </tr>
            <tr>
              <td>식상</td>
              <td>식신(食神) · 상관(傷官)</td>
              <td>내가 생(生)하는 오행</td>
              <td>기획력, 발표, 창의적 대안 제시</td>
              <td>전문 역량과 콘텐츠·아이디어가 수익으로 연결</td>
            </tr>
            <tr>
              <td>재성</td>
              <td>편재(偏財) · 정재(正財)</td>
              <td>내가 극(克)하는 오행</td>
              <td>실무 성과, 예산·계약 관리, 대외 수완</td>
              <td>안정적 급여 축적(정재) 및 유동 기회 포착(편재)</td>
            </tr>
            <tr>
              <td>관성</td>
              <td>편관(偏官) · 정관(正官)</td>
              <td>나를 극(克)하는 오행</td>
              <td>승진, 결재권, 위기 돌파, 조직 신뢰</td>
              <td>원칙 준수·신용 기반 보직 상승 및 계약 안정</td>
            </tr>
            <tr>
              <td>인성</td>
              <td>편인(偏印) · 정인(正印)</td>
              <td>나를 생(生)하는 오행</td>
              <td>상사 후원, 리서치, 자격·문서 승인</td>
              <td>부동산·문서 계약·지식 투자에 유리한 후원운</td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="guide-table-wrap">
        <table class="guide-table">
          <thead>
            <tr>
              <th>12운성 단계</th>
              <th>기운의 성격</th>
              <th>커리어 및 직장 생활 적용</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>장생(長生) · 목욕(沐浴) · 관대(冠帶)</td>
              <td>새싹이 돋고 세상으로 나아가는 상승기</td>
              <td>신규 프로젝트 착수, 직무 전환, 브랜딩·대외 매력 발휘</td>
            </tr>
            <tr>
              <td>건록(建祿) · 제왕(帝旺)</td>
              <td>자립과 전문성이 정점에 달하는 전성기</td>
              <td>핵심 실무 리더십 발휘, 승진·연봉 협상 주도권 확보</td>
            </tr>
            <tr>
              <td>쇠(衰) · 병(病) · 사(死)</td>
              <td>외부 확장보다 내면 통찰이 깊어지는 숙성기</td>
              <td>전략 기획, 리스크 검수, 연구·자문·전문직 역량 심화</td>
            </tr>
            <tr>
              <td>묘(墓) · 절(絕) · 태(胎) · 양(養)</td>
              <td>기존 판을 정리하고 다음 도약을 준비하는 전환기</td>
              <td>자산 비축, 이직 리빌딩, 자격 취득 및 장기 기반 축적</td>
            </tr>
          </tbody>
        </table>
      </div>

      <h3>3. 직장인이 반드시 체크해야 할 4대 이직운 시그널</h3>
      <div class="signal-grid">
        <div class="signal-card">
          <h4>1) 월지·일지 충(沖) 및 대운 교운기</h4>
          <p>직업궁인 월지나 나의 자리인 일지가 대운·세운과 정면으로 충(沖)을 이루거나 10년 대운이 바뀌는 교운기에는 현재 조직에서의 역할 재편, 부서 이동, 또는 외부 스카우트 제안이 집중되는 경향이 있습니다.</p>
        </div>
        <div class="signal-card">
          <h4>2) 식상(식신·상관) 대운과 독립 욕구</h4>
          <p>기존의 정관 중심 틀에서 벗어나 식신이나 상관 기운이 강해지는 시기에는 상사의 지시에 얽매이기보다 나만의 전문성으로 시장을 개척하거나 높은 보상을 주는 곳으로 이직·창업하려는 동력이 커집니다.</p>
        </div>
        <div class="signal-card">
          <h4>3) 역마살(驛馬煞) · 이동수 발동</h4>
          <p>사주 원국에 인·신·사·해(寅申巳亥) 역마 기운이 있거나 운에서 역마 지지가 들어오면 해외 지사 파견, 원거리 이직, 유통·IT·컨설팅 등 활동 반경이 넓은 직무로의 전환이 자연스럽게 열립니다.</p>
        </div>
        <div class="signal-card">
          <h4>4) 관성 변동 및 용신(用神) 전환기</h4>
          <p>직장운을 뜻하는 정관·편관이 합으로 묶이거나 새로운 관성이 용신과 맞물려 들어올 때는 현재 회사 내 승진과 타사의 핵심 포지션 제안이 동시에 겹치기 쉬우므로 조건 비교가 매우 중요합니다.</p>
        </div>
      </div>

      <h3>4. 용신(用神)과 조후(調候) 오행 개운법 실전 가이드</h3>
      <p>사주팔자의 균형을 맞추는 핵심 열쇠가 바로 <strong>용신(用神)</strong>입니다. 내 일간을 돕는 비겁·인성 기운이 지나치게 강하면(신강 사주) 기운을 원활히 배출하고 결실을 만드는 식상·재성·관성이 용신이 되며, 반대로 일간이 약해 기운이 흩어지기 쉬우면(신약 사주) 나를 생하고 돕는 인성과 비겁이 용신이 됩니다. 여기에 더해 한여름(사·오·미월) 출생으로 열기가 과한 명식은 수(水) 기운으로 식혀 주고, 한겨울(해·자·축월) 출생으로 차가운 명식은 화(火) 기운으로 온기를 보태는 <strong>조후(調候) 보완</strong>을 함께 고려하면 직장 생활과 재테크의 체감 균형이 한층 탄탄해집니다.</p>
      <p>일상에서 실천할 수 있는 오행별 개운 처방은 다음과 같습니다. <strong>목(木)</strong> 용신은 청색·포레스트 그린 소품과 동쪽 창가 환기, 숫자 3·8, ㄱ·ㅋ 초성이 길하며, <strong>화(火)</strong> 용신은 버건디·퍼플 컬러와 남쪽 채광, 숫자 2·7, ㄴ·ㄷ·ㄹ·ㅌ 초성이 활력을 돕습니다. <strong>토(土)</strong> 용신은 베이지·머스타드 톤과 책상 중앙 정돈, 숫자 5·0, ㅇ·ㅎ 초성이 중심을 잡아주며, <strong>금(金)</strong> 용신은 화이트·실버 컬러와 서쪽 정리, 숫자 4·9, ㅅ·ㅈ·ㅊ 초성이 결단력을 높입니다. 마지막으로 <strong>수(水)</strong> 용신은 딥 네이비·차콜 블랙 의상과 북쪽 자리의 물 한 잔, 숫자 1·6, ㅁ·ㅂ·ㅍ 초성이 지혜와 유연한 처세를 이끌어 줍니다.</p>

      <h3>5. 자주 묻는 질문 (FAQ)</h3>
      <div class="faq-list">
        <details class="faq-item">
          <summary>무료 사주·오늘의 운세 계산 시 입력한 생년월일과 출생 정보는 서버에 저장되나요?</summary>
          <p>아니요. 모든 만세력 계산과 오늘의 일진 분석은 사용자의 웹 브라우저 내부에서만 100% 처리되며, 이름이나 생년월일시 등 어떠한 개인정보도 외부 서버로 전송되지 않습니다. '내 출생 정보 브라우저 자동 기억' 옵션을 선택한 경우에만 사용자 기기의 localStorage에 저장되며, 상단의 '저장 정보 초기화' 버튼으로 언제든 즉시 삭제할 수 있습니다.</p>
        </details>
        <details class="faq-item">
          <summary>태어난 시간을 정확히 모르면 오늘의 운세와 사주 풀이가 불가능한가요?</summary>
          <p>태어난 시간을 모르는 경우에도 '시간 모름' 체크박스를 선택하시면 시주(時柱)를 제외한 년·월·일 6글자(삼주)를 기준으로 일간, 월지 사회궁, 일지, 10년 대운 및 오늘의 직장·재물 운세 점수와 개운 처방전을 정확하게 계산해 드립니다.</p>
        </details>
        <details class="faq-item">
          <summary>양력과 음력, 윤달(閏月) 변환 및 절기 기준은 어떻게 적용되나요?</summary>
          <p>양력·음력 선택 및 윤달 여부를 입력하시면 해당 연도에 실제 윤달이 존재하는지 자동 검증한 뒤 정확한 양력 날짜로 변환합니다. 년주와 월주는 설날(음력 1월 1일)이 아니라 정통 명리학의 표준인 24절기 절입시각(입춘 기준 년주 교체, 12절기 기준 월주 교체)에 따라 정밀하게 산출됩니다.</p>
        </details>
        <details class="faq-item">
          <summary>출생 도시(진태양시 경도 보정)와 서머타임 보정은 왜 필요한가요?</summary>
          <p>대한민국 표준시는 동경 135도 기준이므로 실제 한반도 경도(서울 126.98도 등)와 약 23분에서 34분의 시차가 발생합니다. 본 계산기는 선택한 출생 도시의 경도를 반영해 진태양시를 자동 보정하며, 1954~1961년 동경 127.5도 표준시 기간과 역대 서머타임 실시 기간까지 반영해 자시·시주 경계 오차를 방지합니다.</p>
        </details>
        <details class="faq-item">
          <summary>오늘의 직장·재물 운세 점수와 '혜원 선생의 일일 처방전'은 어떤 원리로 산출되나요?</summary>
          <p>오늘 한국 표준시(KST) 기준 일진의 천간·지지와 내 사주 일간의 십신 관계, 월지(사회궁)·일지(내면궁)와의 합충형파해 작용, 그리고 내 사주의 용신·희신 오행 부합 여부를 종합해 일일 점수와 직장·결재운, 재물·투자운, 주의 시간대, 오행 개운 처방전을 산출합니다.</p>
        </details>
        <details class="faq-item">
          <summary>오늘의 운세 1페이지 처방전과 전체 4페이지 사주 리포트는 어떻게 PDF로 저장하나요?</summary>
          <p>계산 결과 상단 액션 바에서 '오늘의 운세 1P 처방전 인쇄 / PDF' 버튼을 누르면 오늘의 처방전 1페이지만, '전체 사주 리포트(4P) 인쇄 / PDF' 버튼을 누르면 표지·원국 대운표·일주 감명·오늘의 운세까지 총 4페이지가 A4 규격으로 인쇄 창에 열립니다. 인쇄 대상을 'PDF로 저장'으로 선택하시면 고해상도 벡터 PDF 파일로 소장하실 수 있습니다.</p>
        </details>
      </div>

      <h3>6. 함께 활용하면 좋은 샐러리툴 도구 및 직장인 금융 계산기</h3>
      <div class="internal-tools-grid">
        <a href="../saju-reverse/" class="internal-tool-card">
          <strong>사주로 생일찾기 · 사주팔자 생년월일 역산기</strong>
          <span>사주간지 8글자나 삼주를 한 줄로 붙여넣어 양력·음력 생년월일, 출산택일 날짜, 서머타임 오차까지 0.01초 만에 역산하세요.</span>
        </a>
        <a href="../severance/" class="internal-tool-card">
          <strong>퇴직금 · 연봉 실수령액 계산기</strong>
          <span>이직과 퇴사 전 평균임금 기반 예상 퇴직금과 2026년 4대보험 공제 후 월 실수령액을 즉시 계산하세요.</span>
        </a>
        <a href="../loan/" class="internal-tool-card">
          <strong>대출 이자 · 상환 스케줄 계산기</strong>
          <span>원리금균등·원금균등·만기일시 상환별 총 이자와 중도상환수수료까지 한눈에 비교해 보세요.</span>
        </a>
        <a href="../savings/" class="internal-tool-card">
          <strong>복리 적금 · 미사용 연차수당 계산기</strong>
          <span>세후 만기 실수령액 시뮬레이션과 퇴직 전 미사용 연차수당·주휴수당 정산 금액을 확인하세요.</span>
        </a>
        <a href="../freelance-tax/" class="internal-tool-card">
          <strong>프리랜서 3.3% 원천징수 · 환급 계산기</strong>
          <span>부업이나 프리랜서 계약 시 3.3% 공제 후 실지급액과 종합소득세 예상 세액을 간편하게 계산하세요.</span>
        </a>
      </div>
    </article>

  </div>

  <footer class="site-footer noprint">
    <p>Salartool × 사주문답 궁 · 100% 브라우저 클라이언트 사이드 처리 · 서버 전송 없음</p>
    <p style="margin-top:6px;"><a href="../">계산기 모음 홈</a> · <a href="../privacy">개인정보처리방침</a> · <a href="../terms">이용약관</a></p>
  </footer>

  <!-- External Saju Runtime Scripts -->
  <script src="../js/libs/lunar.min.js"></script>
  <script src="../js/saju-engine.min.js"></script>
  <script src="../js/ilju_career_data.js"></script>
  <script src="../js/daily_luck_db.js"></script>

  <!-- Application Logic -->
  <script>
    var CITIES = {
      '서울': 126.98, '인천': 126.70, '경기(수원)': 127.03, '강원(춘천)': 127.73, '강원(강릉)': 128.90,
      '대전': 127.38, '충북(청주)': 127.49, '충남(천안)': 127.15, '세종': 127.29, '광주': 126.85,
      '전북(전주)': 127.15, '전남(목포)': 126.39, '대구': 128.60, '경북(안동)': 128.73, '경북(포항)': 129.37,
      '부산': 129.07, '울산': 129.31, '경남(창원)': 128.68, '제주': 126.53
    };

    var EL_OF = {
      '甲':'목','乙':'목','丙':'화','丁':'화','戊':'토','己':'토','庚':'금','辛':'금','壬':'수','癸':'수',
      '子':'수','丑':'토','寅':'목','卯':'목','辰':'토','巳':'화','午':'화','未':'토','申':'금','酉':'금','戌':'토','亥':'수'
    };

    var MONEY_BADGE_MAP = {
      MONEY_CHUNG_WARN: '변동성 방어 권장',
      MONEY_HAP_GOOD: '합국 계약 순풍',
      MONEY_JAESEONG_YONG: '재성 용신 활성화',
      MONEY_JAESEONG_NORM: '일상 현금흐름 유지',
      MONEY_SIKSANG_YONG: '역량·성과 수익화',
      MONEY_SIKSANG_NORM: '지출 통제·내실 축적',
      MONEY_GWANSEONG_YONG: '신용·승진 재물운',
      MONEY_GWANSEONG_NORM: '원칙 준수·리스크 방어',
      MONEY_INSEONG_YONG: '문서·안전자산 길일',
      MONEY_INSEONG_NORM: '현금 보유·관망 권장',
      MONEY_BIGEOB_YONG: '협업 실속·배분 정비',
      MONEY_BIGEOB_WARN: '대차·동업 지출 경계'
    };

    var THEME = {
      paper: '#ffffff',
      ink: '#1f242e',
      text: '#222222',
      sub: '#6b7280',
      gold: '#b38838',
      goldLight: '#fbf5e8',
      goldDark: '#8c6721',
      line: '#e5ded0',
      el: { '목':'#2e7d32', '화':'#c62828', '토':'#b38838', '금':'#455a64', '수':'#1565c0' },
      serif: "'Noto Serif KR', serif",
      sans: "'Noto Sans KR', sans-serif"
    };

    var PROFILE_KEY = 'salartool_saju_profile_v1';
    var ACTIVE_LUCK_DB = (typeof window !== 'undefined' && window.DAILY_LUCK_DB) ? window.DAILY_LUCK_DB : {};
    var QR_SVG_PATH = __QR_PATH_JSON__;
    var QR_VOICE_SVG_PATH = __QR_VOICE_PATH_JSON__;
    var SEAL_B64 = __SEAL_B64_JSON__;
    var LAST_RENDER_PAYLOAD = null;

    if (typeof fetch === 'function' && typeof window !== 'undefined' && window.location && window.location.protocol !== 'file:') {
      fetch('./daily_luck_db.json')
        .then(function(r) { return r && r.ok ? r.json() : null; })
        .then(function(data) {
          if (data && data.total_summary) {
            ACTIVE_LUCK_DB = data;
            if (LAST_RENDER_PAYLOAD) {
              renderTodayPanel(LAST_RENDER_PAYLOAD.name, LAST_RENDER_PAYLOAD.res, LAST_RENDER_PAYLOAD.today);
              var refreshedPages = buildReportPages(LAST_RENDER_PAYLOAD);
              var pc = document.getElementById('print-pages');
              if (pc) {
                pc.innerHTML = refreshedPages.map(function(s, idx) {
                  var cls = (idx === 3) ? 'print-page print-today-target' : 'print-page print-full-only';
                  return '<div class="' + cls + '" id="page-' + (idx + 1) + '">' + s + '</div>';
                }).join('');
              }
            }
          }
        })
        .catch(function() {});
    }

    function cleanSymbol(str) {
      return String(str || '').replace(/^[^\uAC00-\uD7A3\u4E00-\u9FFFA-Za-z0-9]+/, '').trim();
    }

    function posKr(pos) {
      if (!pos) return '';
      return String(pos)
        .replace(/hour/g, '시')
        .replace(/day/g, '일')
        .replace(/month/g, '월')
        .replace(/year/g, '년');
    }

    function particleIGa(word) {
      var trimmed = String(word || '').trim();
      if (!trimmed) return '이(가)';
      var code = trimmed.charCodeAt(trimmed.length - 1);
      if (code >= 0xAC00 && code <= 0xD7A3) {
        return ((code - 0xAC00) % 28 !== 0) ? '이' : '가';
      }
      return '이(가)';
    }

    function getTodayKstDateStr() {
      var kst = new Date(Date.now() + 9 * 3600000);
      var y = kst.getUTCFullYear();
      var m = String(kst.getUTCMonth() + 1).padStart(2, '0');
      var d = String(kst.getUTCDate()).padStart(2, '0');
      return y + '-' + m + '-' + d;
    }

    function formatKstDateDisplay(dateStr, weekdayKr) {
      var parts = String(dateStr || '').split('-');
      if (parts.length !== 3) return dateStr;
      return parts[0] + '년 ' + parts[1] + '월 ' + parts[2] + '일 (' + (weekdayKr || '') + ') · KST';
    }

    function purgeExpiredTodayCache(todayKstDate) {
      try {
        var prefix = 'today_luck_';
        var keepPrefix = prefix + todayKstDate + '_';
        var stale = [];
        for (var i = 0; i < localStorage.length; i++) {
          var k = localStorage.key(i);
          if (k && k.indexOf(prefix) === 0 && k.indexOf(keepPrefix) !== 0) {
            stale.push(k);
          }
        }
        stale.forEach(function(k) { localStorage.removeItem(k); });
      } catch (e) {}
    }

    function clearAllTodayCache() {
      try {
        var prefix = 'today_luck_';
        var keys = [];
        for (var i = 0; i < localStorage.length; i++) {
          var k = localStorage.key(i);
          if (k && k.indexOf(prefix) === 0) keys.push(k);
        }
        keys.forEach(function(k) { localStorage.removeItem(k); });
      } catch (e) {}
    }

    function wrapSvgText(text, maxUnits) {
      var words = String(text || '').replace(/\s+/g, ' ').trim().split(' ');
      var lines = [];
      var cur = '';
      var curUnits = 0;
      var unitLen = function(str) {
        var u = 0;
        for (var i = 0; i < str.length; i++) {
          var c = str.charCodeAt(i);
          u += (c > 127 ? 1.0 : 0.54);
        }
        return u;
      };
      for (var w = 0; w < words.length; w++) {
        var word = words[w];
        var wUnits = unitLen(word);
        if (!cur) {
          cur = word;
          curUnits = wUnits;
        } else if (curUnits + 0.4 + wUnits <= maxUnits) {
          cur += ' ' + word;
          curUnits += 0.4 + wUnits;
        } else {
          lines.push(cur);
          cur = word;
          curUnits = wUnits;
        }
      }
      if (cur) lines.push(cur);
      return lines;
    }

    function esc(s) {
      return String(s || '')
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;');
    }

    function getIljuInfo(res) {
      var p = res.pillars;
      var iljuHanja = p.day.gan_hanja + p.day.zhi_hanja;
      var fallback = {
        hanja: iljuHanja,
        kr: p.day.gan + p.day.zhi,
        animal: p.day.gan + p.day.zhi,
        role: '자립형 실무가',
        title: iljuHanja + ' 일주',
        ten_god: p.day.ten_god_zhi || '정관',
        stage: p.day.life_stage || '건록',
        nature: '자연의 이치를 품고 태어나 자기만의 확고한 신념과 독립심을 지녔습니다.',
        workplace: '자율적인 업무 환경에서 역량을 발휘하며 정직한 실력으로 승부합니다.',
        money: '꾸준한 노력과 실속 있는 자산 관리로 안정된 부를 쌓아갑니다.',
        career: '자신의 전문성을 인정받는 조직으로 점프업할 때 큰 성과를 거둡니다.',
        advice: '자신의 그릇을 믿고 조급해하지 않으면 때가 이르러 큰 결실을 맺을 것이네.'
      };
      var found = (typeof ILJU_CAREER_MAP !== 'undefined' && ILJU_CAREER_MAP[iljuHanja]) ? ILJU_CAREER_MAP[iljuHanja] : null;
      return found ? Object.assign({}, fallback, found) : fallback;
    }

    function getPrescriptionForToday(today) {
      var db = ACTIVE_LUCK_DB || {};
      var rxMap = db.lucky_prescriptions || {};
      var rx = rxMap[today.lucky_element] || rxMap.WOOD || {
        element_kr: '목(木)',
        color: '청색, 포레스트 그린',
        numbers: [3, 8],
        direction: '동쪽',
        consonants: 'ㄱ, ㅋ',
        advice: ['오늘은 호흡을 고르고 기본과 원칙을 점검하며 차분히 나아가시게.']
      };
      var metaMap = db.sipsung_meta || {};
      var meta = metaMap[today.sipsung_code] || {
        kr: today.sipsung_kr || '정관',
        keyword: '차분한 중심 잡기와 균형 잡힌 실무 추진',
        short_tag: '균형 안정'
      };
      var totalArr = (db.total_summary && db.total_summary[today.summary_key]) || [];
      var vIdx = today.variant_index || 0;
      var totalSummary = totalArr[vIdx] || totalArr[0] || '오늘의 기운을 차분히 살피며 핵심 과업에 집중하는 하루를 보내십시오.';
      var workLuck = (db.work_luck && db.work_luck[today.branch_relation]) || '맡은 바 업무를 원칙대로 차분히 진행하면 무난한 성과를 거둡니다.';
      var moneyLuck = (db.money_luck && db.money_luck[today.money_code]) || '계획된 예산 안에서 안정적으로 현금흐름을 관리하시기 바랍니다.';
      var adviceText = (rx.advice && (rx.advice[vIdx] || rx.advice[0])) || '스스로의 리듬을 믿고 한 걸음씩 정진하시게.';
      return {
        rx: rx,
        meta: meta,
        totalSummary: totalSummary,
        workLuck: workLuck,
        moneyLuck: moneyLuck,
        adviceText: adviceText
      };
    }

    // SVG 4-Page Builder (Pages 1-3 Full Report + Page 4 Today's 1P Prescription)
    function buildReportPages(d) {
      var PW = 794, PH = 1123, MX = 44;
      var T = THEME, out = [];
      var res = d.res;
      var today = d.today;
      var p = res.pillars;
      var col = function (ch) { return T.el[EL_OF[ch]] || T.sub; };

      var txt = function (x, y, s, o) {
        o = o || {};
        return '<text x="' + x + '" y="' + y + '" font-size="' + (o.size || 14) + '" fill="' + (o.fill || T.text) + '" font-family="' + (o.serif ? T.serif : T.sans).replace(/"/g, "'") + '"' +
          (o.anchor ? ' text-anchor="' + o.anchor + '"' : '') + (o.weight ? ' font-weight="' + o.weight + '"' : '') + (o.ls ? ' letter-spacing="' + o.ls + '"' : '') + '>' + esc(s) + '</text>';
      };
      var rect = function (x, y, w, h, fill, o) {
        o = o || {};
        return '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + (o.rx || 0) + '" fill="' + fill + '"' + (o.stroke ? ' stroke="' + o.stroke + '" stroke-width="' + (o.sw || 1) + '"' : '') + '/>';
      };
      var svg = function (body, bg) {
        return '<svg xmlns="http://www.w3.org/2000/svg" width="' + PW + '" height="' + PH + '" viewBox="0 0 ' + PW + ' ' + PH + '">' + rect(0, 0, PW, PH, bg || T.paper) + body + '</svg>';
      };
      var head = function (right) {
        return txt(MX, 42, 'SALARTOOL × 사주문답 궁 · ' + d.name + '님 직장·재물 사주 리포트', { size: 10.5, fill: T.sub, ls: 0.4 }) +
          txt(PW - MX, 42, right, { size: 10.5, fill: T.sub, anchor: 'end' }) +
          txt(PW / 2, PH - 28, 'SALARTOOL × 사주문답 궁 공동기획 · 직장인 정밀 만세력 (https://salartool.com/saju/)', { size: 9.5, fill: T.sub, anchor: 'middle' });
      };
      var titleBlock = function (y, kicker, title, size) {
        return txt(MX, y, kicker, { size: 11, fill: T.gold, ls: 2, weight: 700 }) +
          txt(MX, y + 34, title, { size: size || 26, serif: true, weight: 700 }) +
          rect(MX, y + 48, 40, 2.5, T.gold);
      };

      var iljuHanja = p.day.gan_hanja + p.day.zhi_hanja;
      var ilju = getIljuInfo(res);
      var todayPack = getPrescriptionForToday(today);

      // PAGE 1 : Cover (표지)
      var p1 = head('표지') +
        rect(0, 0, PW, 12, T.gold) +
        rect(MX, 90, PW - MX * 2, PH - 150, '#ffffff', { stroke: T.line, rx: 12 }) +
        rect(MX + 14, 104, PW - MX * 2 - 28, PH - 178, '#faf8f4', { stroke: '#eed8a1', rx: 8 }) +
        txt(PW / 2, 224, '[ 직장인 정통 사주 리포트 ]', { size: 12, fill: T.gold, ls: 2.5, weight: 700, anchor: 'middle' }) +
        txt(PW / 2, 274, d.name + '님의 직장·재물 사주 리포트', { size: 30, serif: true, weight: 700, anchor: 'middle' }) +
        rect(PW / 2 - 30, 298, 60, 2.5, T.gold) +
        txt(PW / 2, 348, d.birthText + ' (' + d.city + ' 출생 · 진태양시 보정)', { size: 14.5, fill: T.sub, anchor: 'middle' }) +
        txt(PW / 2, 384, res.yongsin.strength_type + ' · ' + res.yongsin.yongsin_kr + ' 용신 · ' + res.daewoon_info.direction + ' ' + res.daewoon_info.daewoon_num + '대운', { size: 14.5, fill: T.goldDark, weight: 700, anchor: 'middle' }) +
        '<circle cx="' + (PW / 2) + '" cy="576" r="82" fill="#fdf6e7" stroke="' + T.gold + '" stroke-width="2"/>' +
        '<circle cx="' + (PW / 2) + '" cy="576" r="74" fill="none" stroke="' + T.gold + '" stroke-width="1" stroke-dasharray="4 3"/>' +
        txt(PW / 2, 540, '사주문답 궁', { size: 21, fill: T.goldDark, anchor: 'middle', serif: true, weight: 700, ls: 1.5 }) +
        '<image href="' + SEAL_B64 + '" x="' + (PW / 2 - 27) + '" y="556" width="54" height="54"/>' +
        txt(PW / 2, 790, 'SALARTOOL × 사주문답 궁', { size: 12, fill: T.sub, anchor: 'middle', ls: 2.5, weight: 600 }) +
        txt(PW / 2, 818, '직장인 맞춤 정밀 사주 · 오늘의 일진 처방 리포트', { size: 13.5, fill: T.ink, anchor: 'middle', weight: 600 });
      out.push(svg(p1));

      // PAGE 2 : 사주 원국표, 오행, 대운 및 신살/공망
      var p2 = head('1. 사주 원국과 대운') +
        titleBlock(88, '사주 원국', '사주 원국과 십신·12운성');

      var cw = (PW - MX * 2 - 30) / 4;
      var pillarKeys = ['hour', 'day', 'month', 'year'];
      var pillarLabels = ['시주(時)', '일주(日 · 나)', '월주(月)', '년주(年)'];

      pillarKeys.forEach(function (k, i) {
        var cx = MX + i * (cw + 10);
        var me = (k === 'day');
        var pk = p[k];
        var hsText = pk.hidden_stems ? pk.hidden_stems.initial + '·' + (pk.hidden_stems.middle || '') + '·' + pk.hidden_stems.main : '시간 미상';
        p2 += rect(cx, 160, cw, 222, '#ffffff', { rx: 8, stroke: me ? T.gold : T.line, sw: me ? 2 : 1 }) +
          rect(cx, 160, cw, 26, me ? T.gold : T.ink, { rx: 8 }) + rect(cx, 176, cw, 10, me ? T.gold : T.ink) +
          txt(cx + cw / 2, 178, pillarLabels[i], { size: 11, fill: '#fff', anchor: 'middle', weight: 700 }) +
          txt(cx + cw / 2, 206, pk.ten_god_gan, { size: 12, fill: me ? T.goldDark : T.sub, anchor: 'middle', weight: 700 }) +
          txt(cx + cw / 2, 248, pk.gan_hanja, { size: 35, fill: col(pk.gan_hanja), anchor: 'middle', serif: true, weight: 700 }) +
          txt(cx + cw / 2, 294, pk.zhi_hanja, { size: 35, fill: col(pk.zhi_hanja), anchor: 'middle', serif: true, weight: 700 }) +
          txt(cx + cw / 2, 320, pk.ten_god_zhi, { size: 12, fill: T.sub, anchor: 'middle' }) +
          rect(cx + 8, 330, cw - 16, 20, '#f1f5f9', { rx: 4 }) +
          txt(cx + cw / 2, 344, '[' + pk.life_stage + ']', { size: 11, fill: '#2563eb', anchor: 'middle', weight: 700 }) +
          txt(cx + cw / 2, 370, hsText, { size: 10, fill: '#9ca3af', anchor: 'middle' });
      });

      var bw = (PW - MX * 2 - 16) / 2;
      var dm = res.day_master.stem_hanja;
      var dmKr = res.day_master.stem;
      var dmTitle = cleanSymbol(res.day_master.symbol && res.day_master.symbol.title) || (dmKr + (EL_OF[dm] || ''));
      var dmSymbol = cleanSymbol(res.day_master.symbol && res.day_master.symbol.symbol);
      if (dmTitle.length > 16) dmTitle = dmTitle.substring(0, 16) + '..';
      if (dmSymbol.length > 18) dmSymbol = dmSymbol.substring(0, 18) + '..';

      p2 += rect(MX, 404, bw, 172, '#ffffff', { rx: 8, stroke: T.line }) +
        txt(MX + 18, 428, '나를 상징하는 일간(日干)', { size: 12, fill: T.sub, weight: 600 }) +
        '<circle cx="' + (MX + 56) + '" cy="496" r="36" fill="' + col(dm) + '"/>' +
        txt(MX + 56, 511, dm, { size: 38, fill: '#ffffff', anchor: 'middle', serif: true, weight: 700 }) +
        txt(MX + 106, 476, dmKr + (EL_OF[dm] || '') + ' (' + dm + ')', { size: 18, serif: true, weight: 700 }) +
        txt(MX + 106, 502, dmTitle, { size: 12, fill: T.goldDark, weight: 600 }) +
        txt(MX + 106, 524, dmSymbol, { size: 11, fill: T.sub }) +
        txt(MX + 18, 558, '용신: ' + res.yongsin.yongsin_kr + ' · 희신: ' + res.yongsin.huisin_kr + ' · 기신: ' + res.yongsin.gisin_kr, { size: 10.5, fill: T.ink, weight: 600 });

      var bx = MX + bw + 16, ks = ['목', '화', '토', '금', '수'];
      var maxOhaeng = Math.max.apply(null, ks.map(function (k) { return res.ohaeng.counts_kr[k]; }).concat([1]));

      p2 += rect(bx, 404, bw, 172, '#ffffff', { rx: 8, stroke: T.line }) +
        txt(bx + 18, 428, '오행 에너지 밸런스 (' + res.yongsin.strength_type + ')', { size: 12, fill: T.sub, weight: 600 });

      ks.forEach(function (k, i) {
        var y = 446 + i * 23, tw = bw - 92;
        p2 += txt(bx + 18, y + 11, k, { size: 12, fill: T.el[k], weight: 700 }) +
          rect(bx + 40, y, tw, 12, '#f1ece2', { rx: 6 }) +
          (res.ohaeng.counts_kr[k] ? rect(bx + 40, y, tw * res.ohaeng.counts_kr[k] / maxOhaeng, 12, T.el[k], { rx: 6 }) : '') +
          txt(bx + bw - 18, y + 11, res.ohaeng.counts_kr[k] + '개', { size: 11, fill: T.sub, anchor: 'end', weight: 600 });
      });

      p2 += titleBlock(606, '대운 흐름', '10년 대운과 인생 변곡점 (' + res.daewoon_info.direction + ' · ' + res.daewoon_info.daewoon_num + '대운)', 20);
      var dw = (PW - MX * 2 - 35) / 8;
      res.daewoon.forEach(function (dwn, i) {
        var dx = MX + i * (dw + 5);
        p2 += rect(dx, 668, dw, 102, '#ffffff', { rx: 6, stroke: T.line }) +
          txt(dx + dw / 2, 686, dwn.age + '세~', { size: 10, fill: T.goldDark, anchor: 'middle', weight: 700 }) +
          txt(dx + dw / 2, 714, dwn.ganzhi_hanja, { size: 16, fill: T.ink, anchor: 'middle', serif: true, weight: 700 }) +
          txt(dx + dw / 2, 734, dwn.ten_god_gan, { size: 10, fill: T.sub, anchor: 'middle' }) +
          txt(dx + dw / 2, 754, '[' + dwn.life_stage + ']', { size: 9, fill: '#2563eb', anchor: 'middle', weight: 600 });
      });

      var shinsalSummary = (res.shinsal && res.shinsal.length)
        ? res.shinsal.slice(0, 6).map(function(s) { return '· ' + s.name + '(' + posKr(s.position) + ')'; }).join('   ')
        : '원국 내 주요 신살이 담백하게 정돈되어 있습니다.';
      var yongsinReasonLines = wrapSvgText('용신 처방: ' + (res.yongsin.reason || ''), 52).slice(0, 2);

      p2 += rect(MX, 792, PW - MX * 2, 134, '#ffffff', { rx: 8, stroke: T.line }) +
        txt(MX + 18, 818, '사주에 깃든 핵심 신살(神殺) · 공망(空亡) · 용신 처방', { size: 12.5, fill: T.goldDark, weight: 700 }) +
        txt(MX + 18, 845, shinsalSummary, { size: 11.5, fill: T.ink }) +
        txt(MX + 18, 869, '일주 공망: ' + res.gongmang.day_gongmang.name + '   |   년주 공망: ' + res.gongmang.year_gongmang.name, { size: 11, fill: T.sub }) +
        txt(MX + 18, 894, yongsinReasonLines[0] || '', { size: 11, fill: '#374151' }) +
        (yongsinReasonLines[1] ? txt(MX + 18, 912, yongsinReasonLines[1], { size: 11, fill: '#374151' }) : '');

      out.push(svg(p2));

      // PAGE 3 : 나의 일주(日柱) 직장·재물 심층 감명
      var p3 = head('2. 일주 심층 감명') +
        titleBlock(88, '심층 감명', '나의 일주(日柱) 직장·재물 심층 감명');

      p3 += rect(MX, 158, PW - MX * 2, 70, '#fdf6e7', { rx: 8, stroke: '#eed8a1' }) +
        '<circle cx="' + (MX + 42) + '" cy="193" r="24" fill="' + T.gold + '"/>' +
        txt(MX + 42, 201, iljuHanja, { size: 18, fill: '#ffffff', anchor: 'middle', serif: true, weight: 700 }) +
        txt(MX + 80, 186, ilju.title, { size: 18, serif: true, weight: 700, fill: T.ink }) +
        txt(MX + 80, 211, '일주(日柱): ' + iljuHanja + ' (' + p.day.gan + p.day.zhi + ')  ·  ' + (ilju.ten_god || '정관') + '  ·  12운성: ' + (ilju.stage || '건록'), { size: 12, fill: T.goldDark, weight: 600 });

      var curY = 250;
      var renderIljuSection = function(title, bodyText, maxLines) {
        var sHtml = txt(MX, curY, '[' + title + ']', { size: 13.5, fill: T.ink, weight: 700 });
        curY += 18;
        var lines = wrapSvgText(bodyText, 46).slice(0, maxLines || 3);
        sHtml += rect(MX, curY - 12, PW - MX * 2, lines.length * 22 + 12, '#faf9f6', { rx: 6, stroke: '#f1ece2' });
        lines.forEach(function(l, idx) {
          sHtml += txt(MX + 16, curY + idx * 22 + 6, l, { size: 12.5, fill: '#374151' });
        });
        curY += lines.length * 22 + 18;
        return sHtml;
      };

      p3 += renderIljuSection('타고난 본성과 천성', ilju.nature, 3);
      p3 += renderIljuSection('직장 및 조직 스타일', ilju.workplace, 3);
      p3 += renderIljuSection('재물 그릇과 자산 관리', ilju.money, 3);
      p3 += renderIljuSection('이직 및 커리어 변곡점', ilju.career, 3);

      var adviceLines3 = wrapSvgText('"' + ilju.advice + '"', 48).slice(0, 2);
      var advBoxH3 = adviceLines3.length * 20 + 44;
      p3 += rect(MX, curY, PW - MX * 2, advBoxH3, '#fdf6e7', { rx: 8, stroke: '#eed8a1' }) +
        txt(MX + 18, curY + 25, '혜원(彗圓) 선생의 비전 처방', { size: 13, fill: T.goldDark, weight: 700 });
      adviceLines3.forEach(function(l, idx) {
        p3 += txt(MX + 18, curY + 49 + idx * 20, l, { size: 12.5, fill: '#1f2937', weight: 500 });
      });

      curY += advBoxH3 + 18;

      var bh = 144;
      p3 += rect(MX, curY, PW - MX * 2, bh, '#1c202a', { rx: 10, stroke: T.gold, sw: 1.5 }) +
        txt(MX + 24, curY + 30, '정통 명리학 전문관 · 사주문답 궁(宮)', { size: 11, fill: '#ffd98a', weight: 700, ls: 1 }) +
        txt(MX + 24, curY + 56, '올해 이직해야 할까? 내 진짜 10년 대운이 궁금하다면', { size: 16, fill: '#ffffff', serif: true, weight: 700 }) +
        txt(MX + 24, curY + 82, '지금 보신 풀이는 그대의 기본 본성(일주)만을 짚은 것입니다.', { size: 11.5, fill: '#cbd5e1' }) +
        txt(MX + 24, curY + 102, '인생 10년 대운의 물길과 올해의 재물·이직 타이밍은 4기둥 전체를 보아야 열립니다.', { size: 11.5, fill: '#cbd5e1' }) +
        txt(MX + 24, curY + 124, '사주문답 궁 50페이지 정밀 맞춤 감명서: https://easysaju.kr', { size: 11, fill: '#93c5fd', weight: 600 });

      var qrBoxX = PW - MX - 128, qrBoxY = curY + 12;
      p3 += rect(qrBoxX, qrBoxY, 114, 120, '#ffffff', { rx: 8, stroke: '#e2e8f0' }) +
        '<g transform="translate(' + (qrBoxX + 9) + ', ' + (qrBoxY + 8) + ') scale(3.2)">' +
        '<path d="' + QR_SVG_PATH + '" fill="#000000"/>' +
        '</g>' +
        txt(qrBoxX + 57, qrBoxY + 112, '스마트폰 카메라 스캔', { size: 9, fill: '#64748b', anchor: 'middle', weight: 600 });

      out.push(svg(p3));

      // PAGE 4 : 오늘의 직장·재물 일진 & 혜원 선생 일일 처방전 (1P Compact A4)
      var p4 = head('3. 오늘의 운세 1P 처방전') +
        rect(0, 0, PW, 8, T.gold);

      var boxW = PW - MX * 2;
      var dateDisplay4 = formatKstDateDisplay(today.date_kst, today.weekday_kr);
      var ganjiDisplay4 = '오늘의 일진: ' + today.today_ganji_hanja + ' (' + today.today_ganji + '일)';
      var headline4 = '[' + ilju.animal + ' · ' + ilju.role + '(' + iljuHanja + ')] ' + d.name + '님, 오늘은 ' +
        todayPack.meta.keyword + particleIGa(todayPack.meta.keyword) + ' 더해지는 날입니다.';
      var headlineLines4 = wrapSvgText(headline4, 38).slice(0, 2);

      // Top Dark/Gold Hero Card
      var heroH4 = headlineLines4.length > 1 ? 128 : 114;
      p4 += rect(MX, 62, boxW, heroH4, '#1c202a', { rx: 12, stroke: T.gold, sw: 1.5 }) +
        txt(MX + 22, 88, dateDisplay4 + '   |   ' + ganjiDisplay4, { size: 11.5, fill: '#ffd98a', weight: 700 }) +
        rect(PW - MX - 110, 76, 90, 46, T.gold, { rx: 8 }) +
        txt(PW - MX - 65, 102, today.score + '점', { size: 20, fill: '#ffffff', anchor: 'middle', serif: true, weight: 900 }) +
        txt(PW - MX - 65, 116, '오늘의 지수', { size: 9.5, fill: '#fef3c7', anchor: 'middle', weight: 600 });

      headlineLines4.forEach(function(l, idx) {
        p4 += txt(MX + 22, 120 + idx * 23, l, { size: 15, fill: '#ffffff', serif: true, weight: 700 });
      });

      var y4 = 62 + heroH4 + 14;
      var renderP4Card = function(titleText, badgeText, bodyText, maxLines, cardBg, borderCol) {
        var lines = wrapSvgText(bodyText, 52).slice(0, maxLines);
        var lineH = 19;
        var cardH = 44 + lines.length * lineH + 10;
        var h = rect(MX, y4, boxW, cardH, cardBg || '#ffffff', { rx: 8, stroke: borderCol || T.line }) +
          txt(MX + 18, y4 + 25, titleText, { size: 13.5, fill: T.ink, serif: true, weight: 700 }) +
          txt(PW - MX - 18, y4 + 25, badgeText, { size: 11, fill: T.goldDark, anchor: 'end', weight: 700 });
        lines.forEach(function(l, idx) {
          h += txt(MX + 18, y4 + 48 + idx * lineH, l, { size: 12, fill: '#374151' });
        });
        y4 += cardH + 12;
        return h;
      };

      var yongsinBadge4 = todayPack.meta.kr + ' · ' + (today.is_yongsin_day ? '용신·희신 조화 길일' : '균형·조율 권장일');
      p4 += renderP4Card('오늘의 일진 총평', yongsinBadge4, todayPack.totalSummary, 4, '#ffffff', T.goldBorder);
      p4 += renderP4Card('직장·결재운', today.branch_relation_label, todayPack.workLuck, 5, '#ffffff', T.line);
      p4 += renderP4Card('재물·투자운', MONEY_BADGE_MAP[today.money_code] || '재물 흐름', todayPack.moneyLuck, 5, '#ffffff', T.line);

      // 5-Box Lucky Elements & Caution Time Row
      var rx = todayPack.rx;
      var gap5 = 8;
      var bw5 = (boxW - gap5 * 4) / 5;
      var bh5 = 74;
      var cautionParts5 = String(today.caution_time || '').split('(');
      var cautionTime1 = (cautionParts5[0] || '').trim();
      var cautionTime2 = cautionParts5[1] ? ('(' + cautionParts5[1]) : '';

      var box5Data = [
        { lbl: '행운 오행·컬러', l1: rx.element_kr, l2: rx.color || '' },
        { lbl: '행운 숫자', l1: (rx.numbers || []).join(', '), l2: '핵심 배수 활용' },
        { lbl: '길방 방향', l1: rx.direction || '', l2: '업무·좌석 방향' },
        { lbl: '시너지 초성', l1: rx.consonants || '', l2: '협업·문서 키워드' },
        { lbl: '주의 시간대', l1: cautionTime1, l2: cautionTime2, warn: true }
      ];

      box5Data.forEach(function(b, idx) {
        var bx5 = MX + idx * (bw5 + gap5);
        p4 += rect(bx5, y4, bw5, bh5, b.warn ? '#fffaf0' : '#faf8f2', { rx: 8, stroke: b.warn ? '#f5d89e' : T.line }) +
          txt(bx5 + bw5 / 2, y4 + 20, b.lbl, { size: 10, fill: b.warn ? '#9a3412' : T.sub, anchor: 'middle', weight: 700 }) +
          txt(bx5 + bw5 / 2, y4 + 42, b.l1, { size: 12, fill: T.ink, anchor: 'middle', weight: 700 }) +
          txt(bx5 + bw5 / 2, y4 + 60, b.l2.length > 16 ? b.l2.substring(0, 16) + '..' : b.l2, { size: 9.5, fill: T.sub, anchor: 'middle' });
      });
      y4 += bh5 + 12;

      // 혜원 선생 일일 개운 처방전
      var adviceLines4 = wrapSvgText(todayPack.adviceText, 52).slice(0, 4);
      var advH4 = 42 + adviceLines4.length * 19 + 10;
      p4 += rect(MX, y4, boxW, advH4, '#fdf6e7', { rx: 8, stroke: '#eed8a1' }) +
        txt(MX + 18, y4 + 24, '혜원(彗圓) 선생의 일일 개운 처방전', { size: 13, fill: T.goldDark, serif: true, weight: 700 });
      adviceLines4.forEach(function(l, idx) {
        p4 += txt(MX + 18, y4 + 46 + idx * 19, l, { size: 12, fill: '#1f2937', weight: 500 });
      });
      y4 += advH4 + 12;

      // Bottom QR Banner (Anchored safely above footer)
      var bannerY4 = Math.max(y4, 938);
      if (bannerY4 + 132 > PH - 42) {
        bannerY4 = PH - 42 - 132;
      }
      p4 += rect(MX, bannerY4, boxW, 132, '#1c202a', { rx: 10, stroke: T.gold, sw: 1.5 }) +
        txt(MX + 22, bannerY4 + 28, '오늘의 일진과 10년 대운의 교차점 · 사주문답 궁(宮)', { size: 10.5, fill: '#ffd98a', weight: 700 }) +
        txt(MX + 22, bannerY4 + 54, '오늘 들어온 [' + today.branch_relation_label + ' · ' + todayPack.meta.kr + ']의 기운,', { size: 14.5, fill: '#ffffff', serif: true, weight: 700 }) +
        txt(MX + 22, bannerY4 + 76, '올해 나의 10년 대운 흐름과 어떻게 맞물릴까?', { size: 14.5, fill: '#ffffff', serif: true, weight: 700 }) +
        txt(MX + 22, bannerY4 + 102, '1:1로 직접 물어보기: https://voice.easysaju.kr', { size: 10.5, fill: '#93c5fd', weight: 600 });

      var qrX4 = PW - MX - 122, qrY4 = bannerY4 + 10;
      p4 += rect(qrX4, qrY4, 108, 112, '#ffffff', { rx: 8, stroke: '#e2e8f0' }) +
        '<g transform="translate(' + (qrX4 + 9) + ', ' + (qrY4 + 6) + ') scale(3.0)">' +
        '<path d="' + QR_VOICE_SVG_PATH + '" fill="#000000"/>' +
        '</g>' +
        txt(qrX4 + 54, qrY4 + 105, 'QR 코드 스캔', { size: 9, fill: '#64748b', anchor: 'middle', weight: 600 });

      out.push(svg(p4));
      return out;
    }

    // Render Tab 1: Today's Fortune
    function renderTodayPanel(name, res, today) {
      var p = res.pillars;
      var iljuHanja = p.day.gan_hanja + p.day.zhi_hanja;
      var ilju = getIljuInfo(res);
      var pack = getPrescriptionForToday(today);

      document.getElementById('today-date-label').textContent = formatKstDateDisplay(today.date_kst, today.weekday_kr);
      document.getElementById('today-ganji-label').textContent = '오늘의 일진: ' + today.today_ganji_hanja + ' (' + today.today_ganji + '일)';
      document.getElementById('today-score-num').textContent = today.score + '점';

      var headline = '[' + ilju.animal + ' · ' + ilju.role + '(' + iljuHanja + ')] ' + name + '님, 오늘은 ' +
        pack.meta.keyword + particleIGa(pack.meta.keyword) + ' 더해지는 날입니다.';
      document.getElementById('today-headline').textContent = headline;

      document.getElementById('today-hero-sub').innerHTML =
        '<span>일진 천간: ' + today.sipsung_kr + '(' + today.today_gan_element_kr + ')</span>' +
        '<span>일진 지지: ' + today.zhi_sipsung_kr + '(' + today.today_zhi_element_kr + ')</span>' +
        '<span>내 용신: ' + res.yongsin.yongsin_kr + '</span>';

      document.getElementById('today-sipsung-badge').textContent = pack.meta.kr + ' · ' + pack.meta.short_tag;
      var yongBadge = document.getElementById('today-yongsin-badge');
      yongBadge.textContent = today.is_yongsin_day ? '용신·희신 상생 길일' : '균형·조율 권장일';
      yongBadge.className = 'info-badge ' + (today.is_yongsin_day ? 'info-badge--good' : 'info-badge--warn');

      document.getElementById('today-total-summary').textContent = pack.totalSummary;
      document.getElementById('today-branch-rel-badge').textContent = today.branch_relation_label;
      document.getElementById('today-work-luck').textContent = pack.workLuck;
      document.getElementById('today-money-badge').textContent = MONEY_BADGE_MAP[today.money_code] || '재물 흐름';
      document.getElementById('today-money-luck').textContent = pack.moneyLuck;
      document.getElementById('today-caution-time').textContent = today.caution_time;

      document.getElementById('today-rx-element-badge').textContent = '보완 오행: ' + pack.rx.element_kr;
      document.getElementById('rx-color').textContent = pack.rx.element_kr + ' · ' + pack.rx.color;
      document.getElementById('rx-numbers').textContent = (pack.rx.numbers || []).join(', ');
      document.getElementById('rx-direction').textContent = pack.rx.direction;
      document.getElementById('rx-consonants').textContent = pack.rx.consonants;
      document.getElementById('rx-advice').textContent = '"' + pack.adviceText + '"';

      document.getElementById('today-funnel-headline').textContent =
        '오늘 들어온 [' + today.branch_relation_label + ' · ' + pack.meta.kr + ']의 기운, 올해 나의 10년 대운 흐름과 어떻게 맞물릴까?';
    }

    // Render Tab 2: Wonkook Table & Ohaeng & Yongsin Reason
    function renderWonkookTable(res) {
      var p = res.pillars;
      var keys = ['hour', 'day', 'month', 'year'];
      var labels = ['시주(時)', '일주(日 · 나)', '월주(月)', '년주(年)'];

      var html = '<table class="wonkook-table"><thead><tr>';
      labels.forEach(function(l) { html += '<th>' + l + '</th>'; });
      html += '</tr></thead><tbody>';

      html += '<tr>';
      keys.forEach(function(k) {
        var me = (k === 'day');
        html += '<td class="' + (me ? 'day-col' : '') + '"><span class="ten-god-label">' + esc(p[k].ten_god_gan) + '</span></td>';
      });
      html += '</tr>';

      html += '<tr>';
      keys.forEach(function(k) {
        var me = (k === 'day');
        var c = THEME.el[EL_OF[p[k].gan_hanja]] || '#222';
        html += '<td class="' + (me ? 'day-col' : '') + '"><span class="hanja-large" style="color:' + c + '">' + esc(p[k].gan_hanja) + '</span><br><span style="font-size:12px; color:#6b7280;">' + esc(p[k].gan) + '</span></td>';
      });
      html += '</tr>';

      html += '<tr>';
      keys.forEach(function(k) {
        var me = (k === 'day');
        var c = THEME.el[EL_OF[p[k].zhi_hanja]] || '#222';
        html += '<td class="' + (me ? 'day-col' : '') + '"><span class="hanja-large" style="color:' + c + '">' + esc(p[k].zhi_hanja) + '</span><br><span style="font-size:12px; color:#6b7280;">' + esc(p[k].zhi) + '</span></td>';
      });
      html += '</tr>';

      html += '<tr>';
      keys.forEach(function(k) {
        var me = (k === 'day');
        var hs = p[k].hidden_stems ? p[k].hidden_stems.initial + '·' + (p[k].hidden_stems.middle || '') + '·' + p[k].hidden_stems.main : '시간 미상';
        html += '<td class="' + (me ? 'day-col' : '') + '">';
        html += '<span class="ten-god-label">' + esc(p[k].ten_god_zhi) + '</span><br>';
        html += '<span class="stage-badge">[' + esc(p[k].life_stage) + ']</span><br>';
        html += '<span style="font-size:11px; color:#9ca3af;">' + esc(hs) + '</span>';
        html += '</td>';
      });
      html += '</tr>';

      html += '</tbody></table>';
      return html;
    }

    function renderOhaengBar(res) {
      var ks = ['목', '화', '토', '금', '수'];
      var total = res.ohaeng.total || 8;
      var html = '<div style="background:#fcfbf9; padding:16px; border-radius:12px; border:1px solid #e5ded0;">';
      html += '<div style="font-size:13px; font-weight:700; margin-bottom:10px; color:#374151; word-break:keep-all;">오행(五行) 에너지 분포 (' + total + '글자 기준) · ' + esc(res.yongsin.strength_type) + '</div>';
      html += '<div class="ohaeng-grid">';
      ks.forEach(function(k) {
        var cnt = res.ohaeng.counts_kr[k] || 0;
        var pct = Math.round(cnt / total * 100);
        html += '<div class="ohaeng-cell">';
        html += '<span class="oe-name" style="color:' + THEME.el[k] + '">' + k + '</span>';
        html += '<span class="oe-stat">' + cnt + '개</span>';
        html += '<span class="oe-pct">(' + pct + '%)</span>';
        html += '</div>';
      });
      html += '</div></div>';
      return html;
    }

    function renderYongsinDetail(res) {
      var dm = res.day_master || {};
      var sym = dm.symbol || {};
      var symText = cleanSymbol(sym.symbol);
      var symTitle = cleanSymbol(sym.title);
      var keywords = Array.isArray(sym.keywords) ? sym.keywords.join(' · ') : '';
      var y = res.yongsin || {};

      var html = '<div class="yongsin-detail-box">';
      html += '<div style="font-weight:700; color:#1f242e; margin-bottom:8px;">일간 물상 &amp; 억부·조후 용신 상세 처방</div>';
      html += '<p style="margin-bottom:10px;"><strong>나의 일간(日干):</strong> ' + esc(dm.stem + dm.element_kr + '(' + dm.stem_hanja + ')') + ' — ' + esc(symText) + ' (' + esc(symTitle) + (keywords ? ' · 키워드: ' + esc(keywords) : '') + ')</p>';
      html += '<div class="yongsin-grid">';
      html += '<div class="yongsin-pill"><strong>사주 강약:</strong> ' + esc(y.strength_type) + '</div>';
      html += '<div class="yongsin-pill"><strong>용신(가장 이로운 오행):</strong> ' + esc(y.yongsin_kr) + '</div>';
      html += '<div class="yongsin-pill"><strong>희신(용신을 돕는 오행):</strong> ' + esc(y.huisin_kr || '-') + '</div>';
      html += '<div class="yongsin-pill"><strong>기신(조심할 오행):</strong> ' + esc(y.gisin_kr || '-') + '</div>';
      html += '</div>';
      html += '<p><strong>용신 선정 이유 및 조후 참고:</strong> ' + esc(y.reason) + '</p>';
      html += '</div>';
      return html;
    }

    function renderShinsalAndRelations(res) {
      var shinsal = res.shinsal || [];
      var gm = res.gongmang || {};
      var rel = res.relations || {};

      var html = '<div>';
      html += '<h4 style="font-size:14px; font-weight:700; color:var(--ink); margin-bottom:6px;">[보유 길신 · 특수신살 (' + shinsal.length + '종)]</h4>';
      if (shinsal.length > 0) {
        html += '<div class="shinsal-grid">';
        shinsal.forEach(function(s) {
          html += '<div class="shinsal-item">';
          html += '<div class="shinsal-item-head"><span>' + esc(s.name) + ' (' + esc(s.hanja) + ')</span><span class="shinsal-pos">' + esc(posKr(s.position)) + ' · ' + esc(s.type) + '</span></div>';
          html += '<div class="shinsal-desc">' + esc(s.desc) + '</div>';
          html += '</div>';
        });
        html += '</div>';
      } else {
        html += '<p style="font-size:13.5px; color:var(--sub);">원국 내 두드러진 특수 신살 없이 무난하고 균형 잡힌 구성을 이루고 있습니다.</p>';
      }

      // Gongmang
      html += '<div class="rel-block">';
      html += '<h4>[공망(空亡) 분석]</h4>';
      html += '<div class="rel-list">';
      if (gm.day_gongmang) {
        var dAff = (gm.day_gongmang.affected && gm.day_gongmang.affected.length)
          ? '적용 위치: ' + gm.day_gongmang.affected.map(function(a) { return a.target + ' (' + a.desc + ')'; }).join(', ')
          : '사주 원국 4지지에 일주 공망이 직접 걸리지 않아 공백이 적습니다.';
        html += '<div class="rel-row"><strong>' + esc(gm.day_gongmang.name) + ':</strong> ' + esc(dAff) + '</div>';
      }
      if (gm.year_gongmang) {
        var yAff = (gm.year_gongmang.affected && gm.year_gongmang.affected.length)
          ? '적용 위치: ' + gm.year_gongmang.affected.map(function(a) { return a.target + ' (' + a.desc + ')'; }).join(', ')
          : '원국 지지에 년주 공망이 직접 걸리지 않았습니다.';
        html += '<div class="rel-row"><strong>' + esc(gm.year_gongmang.name) + ':</strong> ' + esc(yAff) + '</div>';
      }
      html += '</div></div>';

      // Relations (합충형파해)
      var relItems = [];
      var pushRel = function(cat, list) {
        (list || []).forEach(function(item) {
          relItems.push({ cat: cat, title: item.name + (item.positions ? ' (' + item.positions + ')' : ''), desc: item.desc });
        });
      };
      pushRel('천간합', rel.stem_hap);
      pushRel('천간충', rel.stem_chung);
      pushRel('지지 육합', rel.branch_yukhap);
      pushRel('삼합·반합', rel.samhap);
      pushRel('방합', rel.banghap);
      pushRel('지지 충', rel.branch_chung);
      pushRel('형살', rel.hyung);
      pushRel('파(破)', rel.branch_pa);
      pushRel('해(害)', rel.branch_hae);

      html += '<div class="rel-block">';
      html += '<h4>[원국 합·충·형·파·해 상호작용]</h4>';
      if (relItems.length > 0) {
        html += '<div class="rel-list">';
        relItems.forEach(function(r) {
          html += '<div class="rel-row"><strong>[' + esc(r.cat) + '] ' + esc(r.title) + '</strong> — ' + esc(r.desc) + '</div>';
        });
        html += '</div>';
      } else {
        html += '<p style="font-size:13.5px; color:var(--sub);">원국 내부에서 천간·지지 간의 극단적인 충돌이 적어 기운이 고요하게 흐르는 사주입니다.</p>';
      }
      html += '</div></div>';
      return html;
    }

    function renderDaewoonSection(res) {
      var info = res.daewoon_info || {};
      var list = res.daewoon || [];
      var birthYear = 0;
      if (res.input && res.input.birth_date) {
        birthYear = parseInt(String(res.input.birth_date).split('-')[0], 10) || 0;
      }
      var curKstYear = new Date(Date.now() + 9 * 3600000).getUTCFullYear();
      var koreanAge = birthYear ? (curKstYear - birthYear + 1) : 0;

      document.getElementById('daewoon-sub-label').textContent =
        info.direction + ' · 대운수 ' + info.daewoon_num + ' (정밀 ' + info.daewoon_exact_age + '세)';

      var html = '<div class="daewoon-meta">';
      html += '<span class="info-badge">대운 방향: ' + esc(info.direction) + '</span>';
      html += '<span class="info-badge info-badge--dark">대운수: ' + esc(info.daewoon_num) + '세 시작 (정밀 ' + esc(info.daewoon_exact_age) + '세)</span>';
      if (koreanAge > 0) {
        html += '<span class="info-badge info-badge--good">현재 나이 기준: ' + koreanAge + '세</span>';
      }
      html += '</div>';

      var activeDw = null;
      html += '<div class="daewoon-grid">';
      list.forEach(function(dw) {
        var isCurrent = koreanAge >= dw.start_age && koreanAge <= dw.end_age;
        if (isCurrent) activeDw = dw;
        html += '<div class="daewoon-card' + (isCurrent ? ' is-current' : '') + '">';
        html += '<div class="dw-age">' + esc(dw.age_range) + (isCurrent ? ' (현재)' : '') + '</div>';
        html += '<div class="dw-gz">' + esc(dw.ganzhi_hanja) + '</div>';
        html += '<div class="dw-gz-kr">' + esc(dw.ganzhi) + '</div>';
        html += '<div class="dw-gods">' + esc(dw.ten_god_gan) + ' / ' + esc(dw.ten_god_zhi) + '</div>';
        html += '<div class="dw-stage">[' + esc(dw.life_stage) + ']</div>';
        html += '</div>';
      });
      html += '</div>';

      var focusDw = activeDw || list[0];
      if (focusDw) {
        html += '<div class="dw-advice-note"><strong>[' + esc(focusDw.age_range) + ' · ' + esc(focusDw.ganzhi_hanja) + ' 대운 가이드]</strong> ' + esc(focusDw.advice) + '</div>';
      }
      return html;
    }

    function switchTab(tabName) {
      var isToday = (tabName === 'today');
      var tToday = document.getElementById('tab-today');
      var tWon = document.getElementById('tab-wonkook');
      var pToday = document.getElementById('panel-today');
      var pWon = document.getElementById('panel-wonkook');

      tToday.classList.toggle('is-active', isToday);
      tToday.setAttribute('aria-selected', isToday ? 'true' : 'false');
      tWon.classList.toggle('is-active', !isToday);
      tWon.setAttribute('aria-selected', !isToday ? 'true' : 'false');

      pToday.classList.toggle('is-active', isToday);
      pWon.classList.toggle('is-active', !isToday);
    }

    // App Initialization
    function init() {
      var mSelect = document.getElementById('birth-month');
      mSelect.innerHTML = Array.from({length: 12}, function(_, i) {
        var m = i + 1;
        return '<option value="' + m + '"' + (m === 5 ? ' selected' : '') + '>' + m + '월</option>';
      }).join('');
      mSelect.value = '5';

      var dSelect = document.getElementById('birth-day');
      function updateDays(forcedDay) {
        var y = parseInt(document.getElementById('birth-year').value, 10) || 1990;
        var m = parseInt(mSelect.value, 10) || 5;
        var maxDays = new Date(y, m, 0).getDate();
        var curVal = forcedDay || parseInt(dSelect.value, 10) || 15;
        if (curVal > maxDays) curVal = maxDays;
        dSelect.innerHTML = Array.from({length: maxDays}, function(_, i) {
          var d = i + 1;
          return '<option value="' + d + '"' + (d === curVal ? ' selected' : '') + '>' + d + '일</option>';
        }).join('');
        dSelect.value = String(curVal);
      }
      updateDays(15);
      mSelect.addEventListener('change', function() { updateDays(); });
      document.getElementById('birth-year').addEventListener('input', function() { updateDays(); });

      var citySelect = document.getElementById('birth-city');
      citySelect.innerHTML = Object.keys(CITIES).map(function(c) {
        return '<option value="' + c + '"' + (c === '서울' ? ' selected' : '') + '>' + c + ' (경도 ' + CITIES[c] + '°)</option>';
      }).join('');
      citySelect.value = '서울';

      var timeInput = document.getElementById('birth-time');
      var timeUnknownChk = document.getElementById('time-unknown');
      function syncTimeInputState() {
        timeInput.disabled = timeUnknownChk.checked;
      }
      timeUnknownChk.addEventListener('change', syncTimeInputState);

      function setRadioValue(name, val) {
        document.querySelectorAll('input[name="' + name + '"]').forEach(function(r) {
          r.checked = (r.value === val);
        });
      }

      var leapChk = document.getElementById('is-leap');
      leapChk.addEventListener('change', function() {
        if (leapChk.checked) {
          setRadioValue('cal-type', 'lunar');
        }
      });
      document.querySelectorAll('input[name="cal-type"]').forEach(function(r) {
        r.addEventListener('change', function() {
          if (r.value === 'solar' && r.checked) {
            leapChk.checked = false;
          }
        });
      });

      document.getElementById('tab-today').addEventListener('click', function() { switchTab('today'); });
      document.getElementById('tab-wonkook').addEventListener('click', function() { switchTab('wonkook'); });
      document.getElementById('btn-goto-wonkook').addEventListener('click', function() {
        switchTab('wonkook');
        var tabNav = document.querySelector('.tab-nav');
        if (tabNav && tabNav.scrollIntoView) {
          tabNav.scrollIntoView({ behavior: 'smooth' });
        }
      });

      document.getElementById('btn-print-today').addEventListener('click', function() {
        document.body.setAttribute('data-print-mode', 'today');
        window.print();
      });
      document.getElementById('btn-print-full').addEventListener('click', function() {
        document.body.setAttribute('data-print-mode', 'full');
        window.print();
      });

      function runCalculation(options) {
        options = options || {};
        var name = document.getElementById('user-name').value.trim() || '내담자';
        var genderEl = document.querySelector('input[name="gender"]:checked');
        var calEl = document.querySelector('input[name="cal-type"]:checked');
        var gender = genderEl ? genderEl.value : 'male';
        var calType = calEl ? calEl.value : 'solar';
        var isLeap = document.getElementById('is-leap').checked;

        var yInput = document.getElementById('birth-year');
        var y = parseInt(yInput.value, 10);
        if (isNaN(y) || y < 1900 || y > 2099) {
          if (!options.silent) {
            alert('연도를 4자리(1900~2099) 숫자로 정확히 입력해 주세요.');
            yInput.focus();
          }
          return false;
        }
        var m = String(document.getElementById('birth-month').value).padStart(2, '0');
        var d = String(document.getElementById('birth-day').value).padStart(2, '0');
        var birthDate = y + '-' + m + '-' + d;

        var isTimeUnknown = timeUnknownChk.checked;
        var birthTime = isTimeUnknown ? '' : (timeInput.value || '');
        var cityName = document.getElementById('birth-city').value || '서울';

        var calcSolarDate = birthDate;
        if (calType === 'lunar') {
          var lParts = birthDate.split('-').map(Number);
          try {
            var lunarObj = Lunar.fromYmd(lParts[0], isLeap ? -lParts[1] : lParts[1], lParts[2]);
            var solarObj = lunarObj.getSolar();
            var sM = String(solarObj.getMonth()).padStart(2, '0');
            var sD = String(solarObj.getDay()).padStart(2, '0');
            calcSolarDate = solarObj.getYear() + '-' + sM + '-' + sD;
          } catch (lunarErr) {
            if (!options.silent) {
              if (isLeap) {
                alert(y + '년에는 음력 ' + Number(m) + '월 윤달이 존재하지 않습니다. 평달 여부를 다시 확인해 주세요.');
              } else {
                alert('유효하지 않은 음력 날짜입니다. 생년월일을 다시 확인해 주세요.');
              }
            }
            return false;
          }
        }

        // Save or clear profile in localStorage
        var remember = document.getElementById('remember-profile').checked;
        try {
          if (remember) {
            localStorage.setItem(PROFILE_KEY, JSON.stringify({
              name: name,
              gender: gender,
              calType: calType,
              isLeap: isLeap,
              year: y,
              month: Number(m),
              day: Number(d),
              birthTime: timeInput.value || '12:00',
              timeUnknown: isTimeUnknown,
              cityName: cityName
            }));
          } else {
            localStorage.removeItem(PROFILE_KEY);
            document.getElementById('revisit-banner').classList.remove('is-visible');
          }
        } catch (e) {}

        var todayKstDate = getTodayKstDateStr();
        purgeExpiredTodayCache(todayKstDate);

        var cacheKey = 'today_luck_' + todayKstDate + '_' + calcSolarDate + '_' + (birthTime || 'notime') + '_' + gender + '_' + cityName;
        var res = null;
        var today = null;

        try {
          var cachedStr = localStorage.getItem(cacheKey);
          if (cachedStr) {
            var parsed = JSON.parse(cachedStr);
            if (parsed && parsed.res && parsed.today && parsed.res.pillars && parsed.today.date_kst === todayKstDate) {
              res = parsed.res;
              today = parsed.today;
            }
          }
        } catch (e) {}

        try {
          if (!res || !today) {
            res = Saju4Stick.calculateSaju4Stick(calcSolarDate, birthTime, gender, cityName);
            today = Saju4Stick.calculateTodayLuck(res, todayKstDate);
            try {
              localStorage.setItem(cacheKey, JSON.stringify({ res: res, today: today }));
            } catch (e) {}
          }

          var birthText = birthDate + (birthTime ? ' ' + birthTime : ' 시간미상') +
            (calType === 'lunar' ? ' (음력' + (isLeap ? ' 윤달' : '') + ' · 양력 ' + calcSolarDate + ')' : ' (양력)');

          document.getElementById('res-name').textContent = name;
          document.getElementById('res-meta').textContent =
            birthText + ' · ' + cityName + ' 출생 · ' + res.yongsin.strength_type + ' (' + res.yongsin.yongsin_kr + ' 용신)';

          // Populate Tab 1
          renderTodayPanel(name, res, today);

          // Populate Tab 2
          document.getElementById('wonkook-table-wrap').innerHTML = renderWonkookTable(res);
          document.getElementById('ohaeng-bar-wrap').innerHTML = renderOhaengBar(res);
          document.getElementById('yongsin-detail-wrap').innerHTML = renderYongsinDetail(res);
          document.getElementById('shinsal-relations-wrap').innerHTML = renderShinsalAndRelations(res);
          document.getElementById('daewoon-wrap').innerHTML = renderDaewoonSection(res);

          var iljuHanja = res.pillars.day.gan_hanja + res.pillars.day.zhi_hanja;
          var ilju = getIljuInfo(res);
          document.getElementById('ilju-emblem-text').textContent = iljuHanja;
          document.getElementById('ilju-main-title').textContent = ilju.title;
          document.getElementById('ilju-sub-title').textContent =
            '일주(日柱): ' + iljuHanja + ' (' + res.pillars.day.gan + res.pillars.day.zhi + ')  ·  ' + (ilju.ten_god || '정관') + '  ·  12운성: ' + (ilju.stage || '건록');
          document.getElementById('ilju-nature').textContent = ilju.nature;
          document.getElementById('ilju-workplace').textContent = ilju.workplace;
          document.getElementById('ilju-money').textContent = ilju.money;
          document.getElementById('ilju-career').textContent = ilju.career;
          document.getElementById('ilju-advice').textContent = '"' + ilju.advice + '"';

          LAST_RENDER_PAYLOAD = {
            name: name,
            birthText: birthText,
            city: cityName,
            res: res,
            today: today
          };

          var svgPages = buildReportPages(LAST_RENDER_PAYLOAD);
          var printContainer = document.getElementById('print-pages');
          printContainer.innerHTML = svgPages.map(function(s, idx) {
            var cls = (idx === 3) ? 'print-page print-today-target' : 'print-page print-full-only';
            return '<div class="' + cls + '" id="page-' + (idx + 1) + '">' + s + '</div>';
          }).join('');

          document.getElementById('result-area').style.display = 'block';
          switchTab('today');

          if (options.scrollToResult) {
            document.getElementById('result-area').scrollIntoView({ behavior: 'smooth' });
          }
          return true;
        } catch (err) {
          console.error(err);
          if (!options.silent) {
            alert('사주 계산 중 오류가 발생했습니다: ' + err.message);
          }
          return false;
        }
      }

      document.getElementById('saju-form').addEventListener('submit', function(e) {
        e.preventDefault();
        runCalculation({ scrollToResult: true });
      });

      document.getElementById('btn-clear-profile').addEventListener('click', function() {
        try {
          localStorage.removeItem(PROFILE_KEY);
        } catch (e) {}
        clearAllTodayCache();
        document.getElementById('user-name').value = '내담자';
        setRadioValue('gender', 'male');
        setRadioValue('cal-type', 'solar');
        leapChk.checked = false;
        document.getElementById('birth-year').value = '1990';
        mSelect.value = '5';
        updateDays(15);
        timeUnknownChk.checked = false;
        syncTimeInputState();
        timeInput.value = '12:00';
        citySelect.value = '서울';
        document.getElementById('remember-profile').checked = true;
        document.getElementById('revisit-banner').classList.remove('is-visible');
        document.getElementById('result-area').style.display = 'none';
      });

      // Check URL query parameters (e.g. from /saju-reverse/?date=YYYY-MM-DD&time=HH:MM&timeUnknown=1)
      var loadedFromQuery = false;
      try {
        if (typeof URLSearchParams === 'function' && window.location && window.location.search) {
          var qs = new URLSearchParams(window.location.search);
          var qDate = qs.get('date') || '';
          var mDate = qDate.match(/^(\d{4})-(\d{2})-(\d{2})$/);
          if (mDate) {
            var qY = parseInt(mDate[1], 10);
            var qM = parseInt(mDate[2], 10);
            var qD = parseInt(mDate[3], 10);
            if (qY >= 1900 && qY <= 2099 && qM >= 1 && qM <= 12 && qD >= 1 && qD <= 31) {
              setRadioValue('cal-type', 'solar');
              leapChk.checked = false;
              document.getElementById('birth-year').value = String(qY);
              mSelect.value = String(qM);
              updateDays(qD);
              if (qs.get('timeUnknown') === '1') {
                timeUnknownChk.checked = true;
              } else {
                timeUnknownChk.checked = false;
                var qTime = qs.get('time') || '';
                if (/^\d{2}:\d{2}$/.test(qTime)) {
                  timeInput.value = qTime;
                }
              }
              syncTimeInputState();
              document.getElementById('remember-profile').checked = false;
              loadedFromQuery = true;
              runCalculation({ scrollToResult: true });
            }
          }
        }
      } catch (e) {}

      // Restore saved profile & auto-calculate on revisit
      if (!loadedFromQuery) {
        try {
          var savedRaw = localStorage.getItem(PROFILE_KEY);
          if (savedRaw) {
            var saved = JSON.parse(savedRaw);
            if (saved && saved.year && saved.month && saved.day) {
              document.getElementById('user-name').value = saved.name || '내담자';
              setRadioValue('gender', saved.gender || 'male');
              setRadioValue('cal-type', saved.calType || 'solar');
              leapChk.checked = !!saved.isLeap;
              document.getElementById('birth-year').value = saved.year;
              mSelect.value = String(saved.month);
              updateDays(saved.day);
              timeUnknownChk.checked = !!saved.timeUnknown;
              syncTimeInputState();
              timeInput.value = saved.birthTime || '12:00';
              if (saved.cityName && CITIES[saved.cityName]) {
                citySelect.value = saved.cityName;
              }
              document.getElementById('remember-profile').checked = true;
              var revisitMsg = document.getElementById('revisit-msg');
              if (revisitMsg) {
                revisitMsg.innerHTML = '저장된 <strong>' + esc(saved.name || '내담자') + '</strong>님의 출생 정보로 오늘의 운세를 바로 불러왔습니다. (서버 전송 없음)';
              }
              document.getElementById('revisit-banner').classList.add('is-visible');
              runCalculation({ scrollToResult: false, silent: true });
            }
          }
        } catch (e) {}
      }
    }

    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', init);
    } else {
      init();
    }
  </script>
</body>
</html>
'''

def minify_css(css_text):
    css_text = re.sub(r'/\*.*?\*/', '', css_text, flags=re.S)
    css_text = re.sub(r'\s+', ' ', css_text)
    css_text = re.sub(r'\s*([{};:,>~+])\s*', r'\1', css_text)
    return css_text.replace(';}', '}').strip()


def minify_js_safe(js_text):
    """Strip comments and excess whitespace outside JS string/regex literals safely."""
    out = []
    i = 0
    n = len(js_text)
    in_space = False
    last_sig = ''
    while i < n:
        ch = js_text[i]
        # String literals
        if ch in ('"', "'"):
            if in_space and out and out[-1] not in ('\n', '(', '[', '{', ',', ';', ':', '=', '+', '-', '*', '/', '%', '&', '|', '!', '?', '<', '>'):
                out.append(' ')
            in_space = False
            quote = ch
            j = i + 1
            while j < n:
                if js_text[j] == '\\':
                    j += 2
                    continue
                if js_text[j] == quote:
                    j += 1
                    break
                j += 1
            tok = js_text[i:j]
            out.append(tok)
            last_sig = quote
            i = j
            continue
        # Line comment
        if ch == '/' and i + 1 < n and js_text[i + 1] == '/':
            j = js_text.find('\n', i)
            if j == -1:
                break
            i = j
            continue
        # Block comment
        if ch == '/' and i + 1 < n and js_text[i + 1] == '*':
            j = js_text.find('*/', i + 2)
            if j == -1:
                break
            i = j + 2
            continue
        # Regex literal heuristic
        if ch == '/' and last_sig in ('', '(', '[', '{', ',', ';', ':', '=', '!', '&', '|', '?', '~', '\n', 'n'):
            j = i + 1
            in_cls = False
            valid_re = True
            while j < n:
                rc = js_text[j]
                if rc == '\\':
                    j += 2
                    continue
                if rc == '[':
                    in_cls = True
                elif rc == ']':
                    in_cls = False
                elif rc == '/' and not in_cls:
                    j += 1
                    while j < n and js_text[j].isalpha():
                        j += 1
                    break
                elif rc == '\n':
                    valid_re = False
                    break
                j += 1
            if valid_re:
                if in_space:
                    in_space = False
                tok = js_text[i:j]
                out.append(tok)
                last_sig = 'r'
                i = j
                continue
        if ch == '\n':
            if out and out[-1] not in ('\n', ';', '{', ',', '('):
                out.append('\n')
            in_space = False
            i += 1
            continue
        if ch in (' ', '\t', '\r'):
            in_space = True
            i += 1
            continue
        if ch in '(){}[];,:=<>!&|?+-*%':
            if in_space and ch in ('+', '-', '!', '~') and out and (out[-1].isalnum() or out[-1] in '_$)'):
                out.append(' ')
            elif in_space and out and out[-1] == ch and ch in ('+', '-'):
                out.append(' ')
            in_space = False
            out.append(ch)
            last_sig = ch
            i += 1
            continue
        if in_space and out and (out[-1].isalnum() or out[-1] in '_$)'):
            out.append(' ')
        in_space = False
        out.append(ch)
        last_sig = ch
        i += 1
    return ''.join(out).strip()


raw_html = (
    HTML_TEMPLATE
    .replace("__SCHEMA_JSON__", schema_json)
    .replace("__QR_PATH_JSON__", json.dumps(qr_path))
    .replace("__QR_VOICE_PATH_JSON__", json.dumps(qr_voice_path))
    .replace("__SEAL_B64_JSON__", json.dumps(seal_b64))
)

html_content = re.sub(
    r'<style>(.*?)</style>',
    lambda m: '<style>' + minify_css(m.group(1)) + '</style>',
    raw_html,
    flags=re.S
)
html_content = re.sub(
    r'(<script>\s*)(window\.dataLayer[\s\S]*?|var CITIES[\s\S]*?)(\s*</script>)',
    lambda m: '<script>' + minify_js_safe(m.group(2)) + '</script>',
    html_content
)
html_content = re.sub(r'<!--[\s\S]*?-->', '', html_content)
html_content = '\n'.join(line.strip() for line in html_content.splitlines() if line.strip())

target_path = os.path.join(BASE_DIR, "saju", "index.html")
with open(target_path, "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"Successfully generated {target_path} (File size: {len(html_content.encode('utf-8'))} bytes)")
