from langchain.tools import tool 
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
import os 
from dotenv import load_dotenv, find_dotenv
from rich import print

dotenv_path = find_dotenv()
if dotenv_path:
    load_dotenv(dotenv_path)

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

@tool
def web_search(query: str) -> str:
    """Search the web for recent and reliable information on a topic. Returns Titles, URLs and snippets."""
    results = tavily.search(query=query, max_results=10)  # bumped 5->10, more sources

    out = []
    for r in results['results']:
        out.append(
            f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['content'][:500]}\n"  # 300->500
        )
    
    return "\n----\n".join(out)

@tool
def scrape_url(url: str) -> str:
    """Scrape and return clean, high-signal text content from a given URL for deeper reading."""
    try:
        resp = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
        soup = BeautifulSoup(resp.text, "html.parser")
        
        # Strip navigation, boilerplate, ads, scripts, and media metadata
        for tag in soup(["script", "style", "nav", "footer", "header", "aside", "form", "svg", "noscript"]):
            tag.decompose()
            
        # Target main content containers if present
        main_content = soup.find("article") or soup.find("main") or soup.find("body") or soup
        
        # Extract substantive paragraphs
        paragraphs = main_content.find_all(["p", "h2", "h3", "li"])
        extracted = []
        char_count = 0
        MAX_CHARS_PER_PAGE = 2200  # High-signal density per source to stay well below TPM ceilings
        
        for p in paragraphs:
            clean_p = p.get_text(separator=" ", strip=True)
            if len(clean_p) > 35:
                extracted.append(clean_p)
                char_count += len(clean_p)
                if char_count >= MAX_CHARS_PER_PAGE:
                    break
        
        if extracted:
            return "\n\n".join(extracted)[:MAX_CHARS_PER_PAGE]
            
        # Fallback to general text if no structured elements
        text = " ".join(main_content.get_text(separator=" ", strip=True).split())
        return text[:MAX_CHARS_PER_PAGE]
    except Exception as e:
        return f"Could not scrape URL: {str(e)}"