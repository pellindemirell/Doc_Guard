STYLE = """
<style>
:root {--ds-ink:#172b45;--ds-teal:#087f8c;}
.stMainBlockContainer {max-width:1480px;padding-top:2.5rem;padding-bottom:2rem;}
header[data-testid="stHeader"] {background:transparent;}
.ds-brand {display:flex;align-items:center;gap:12px;margin-bottom:20px;}
.ds-brand svg {width:38px;height:44px;}
.ds-wordmark {font-size:1.65rem;font-weight:750;letter-spacing:-.04em;color:var(--ds-ink);}
.ds-brand small {font-size:0.875rem;color:#465b72;margin-left:12px;letter-spacing:0;font-weight:500;}
.ds-title {font-size:clamp(1.8rem,3vw,2.8rem);line-height:1.15;letter-spacing:-.035em;font-weight:720;margin:10px 0 14px;color:var(--ds-ink);}
.ds-subtitle {font-size:1rem;line-height:1.6;color:#465b72;max-width:760px;margin-bottom:24px;}
.ds-steps {padding:16px 0;border-top:1px solid #d5dfe8;border-bottom:1px solid #d5dfe8;font-size:.95rem;color:#465b72;margin:20px 0 24px;}
.ds-mode {display:inline-block;background:#e0f1f2;color:#075d67;border:1px solid #b0dadd;padding:6px 12px;border-radius:5px;font-size:.875rem;font-weight:650;}
.ds-footer {border-top:1px solid #d5dfe8;margin-top:32px;padding-top:20px;color:#465b72;font-size:.875rem;line-height:1.6;}
div[data-testid="stButton"] button,div[data-testid="stDownloadButton"] button {min-height:44px;}
@media(max-width:700px){.stMainBlockContainer{padding-top:1.5rem;}.ds-brand small{display:none;}.ds-steps{line-height:1.9;}}
</style>
"""

BRAND = """<div class="ds-brand"><svg viewBox="0 0 40 48" aria-hidden="true"><path d="M20 2L36 8V24C36 34 29 41 20 46C11 41 4 34 4 24V8Z" fill="#087f8c"/><path d="M13 15H27V19H13ZM13 23H27V27H13ZM13 31H22V35H13Z" fill="white"/></svg><span class="ds-wordmark">DocGuard <small>Intelligent Sensitive Data Redaction Studio</small></span></div>"""
