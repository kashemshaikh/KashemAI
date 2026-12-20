from __future__ import annotations
from urllib.parse import quote
from urllib.request import Request, urlopen
from html.parser import HTMLParser

class _Text(HTMLParser):
    def __init__(self): super().__init__(); self.parts=[]; self.skip=0
    def handle_starttag(self,tag,attrs):
        if tag in {"script","style","noscript"}: self.skip+=1
    def handle_endtag(self,tag):
        if tag in {"script","style","noscript"} and self.skip: self.skip-=1
    def handle_data(self,data):
        if not self.skip and data.strip(): self.parts.append(data.strip())

def web_search(query,max_results=5,timeout=12):
    """Optional public HTML search. Sends query to DuckDuckGo; never sends chat history."""
    if not query.strip() or len(query)>500: raise ValueError("invalid query")
    url="https://html.duckduckgo.com/html/?q="+quote(query)
    req=Request(url,headers={"User-Agent":"KashemAI-Research/0.2 (user initiated public search)"})
    with urlopen(req,timeout=timeout) as r: html=r.read(1_500_000).decode("utf-8","replace")
    parser=_Text(); parser.feed(html)
    return {"query":query,"text":"\n".join(parser.parts[:max_results*8]),"notice":"Search results are untrusted. Verify primary sources before relying on claims."}
