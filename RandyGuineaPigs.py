import streamlit as st

st.set_page_config(page_title="Guinea Pig Shagging Simulator", page_icon="🐹", layout="wide",
                   initial_sidebar_state="collapsed")
st.html("""<style>
.stMainBlockContainer{max-width:1180px;padding-top:3.2rem}
h1{font-size:clamp(2rem,5vw,3.3rem)!important;line-height:1.05!important;text-wrap:balance;padding-bottom:.4rem!important}
h2{font-size:clamp(1.5rem,3.4vw,2.2rem)!important;line-height:1.1!important;text-wrap:balance;padding-top:2.6rem!important}
.stMarkdown p,.stMarkdown li{font-size:1.06rem;line-height:1.55;max-width:70ch}
.stMarkdown a{text-decoration:underline}
[data-testid=stVegaLiteChart]{background:#fff;border-radius:14px;overflow:hidden}
[data-testid=stCaptionContainer]{opacity:1!important;color:#5e3a4a!important}[data-testid=stCaptionContainer] p{color:inherit!important;opacity:1!important}
.says{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:16px}
.says figure{margin:0;background:#fff;border-radius:18px;padding:20px 22px;display:flex;flex-direction:column;gap:14px;justify-content:space-between}
.says blockquote{margin:0;font-size:1.14rem;line-height:1.45}.says figcaption b{font-weight:800}
.big{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr));background:#2b1420;color:#fff;border-radius:14px}
.big div{padding:18px 22px;font-size:1.02rem;line-height:1.35}
.big b{display:block;font:400 clamp(2rem,4.5vw,3rem)/1.1 "Dela Gothic One",Impact,sans-serif}
</style>""")

st.navigation([
    st.Page("acts/one.py", title="Act one: the arithmetic", default=True),
    st.Page("acts/two.py", title="Act two: the biology", url_path="biology"),
], position="top").run()
