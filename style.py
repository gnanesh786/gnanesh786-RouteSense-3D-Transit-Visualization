"""Professional dark theme (colours are also set in .streamlit/config.toml)."""

CSS = """
<style>
.block-container {padding-top: 3.5rem; max-width: 1200px;}
h1 {font-size: 2rem !important; letter-spacing: -.01em;}
/* page switcher shown as tabs */
.st-key-view [role=radiogroup] {gap: 4px; border-bottom: 1px solid #2b3156; padding-bottom: 8px;}
.st-key-view [role=radiogroup] label {padding: 8px 18px; border-radius: 8px; margin: 0;}
.st-key-view label[data-testid=stRadioOption] > div > div:first-child:not([data-testid]) {display: none;}
.st-key-view [role=radiogroup] label[data-selected=true] {background: #262c52;}
/* route cards */
[class*="st-key-card_"] {background: #181c36; border-radius: 12px; animation: rise .45s ease-out both;
                         transition: translate .2s;}
[class*="st-key-card_"]:hover {translate: 0 -3px;}
.st-key-card_fastest h3 {color: #5ccfe6;}
.st-key-card_cheapest h3 {color: #f5c969;}
.st-key-card_changes h3 {color: #f28ac0;}
[class*="st-key-card_"] h3 {font-size: 1rem !important;}
.big {font-size: 2.6rem; font-weight: 700; line-height: 1.1;}
.big small {font-size: 1rem; font-weight: 400; color: #a9b1d6;}
@keyframes rise {from {opacity: 0; transform: translateY(12px);} to {opacity: 1; transform: none;}}
@media (prefers-reduced-motion: reduce) {* {animation: none !important; transition: none !important;}}
</style>
"""
