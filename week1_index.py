import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urldefrag, urlparse

# Week 1: a simple IN-MEMORY index (a Python dictionary).
# Later (Week 2) we replaced it with the Whoosh index in crawler.py.
#
# Run it with:  python week1_index.py

start_url = "http://info.cern.ch/hypertext/WWW/TheProject.html"
server = urlparse(start_url).netloc

# The index: each word is a key, the value is a list of URLs of pages with that word
# example: {"hypertext": ["http://.../page1.html", "http://.../page2.html"], ...}
index = {}


def crawl(start_url, max_pages=50):
    """Crawl the pages on the same server and add their words to the index."""
    agenda = [start_url]
    visited = []

    while agenda and len(visited) < max_pages:
        url = agenda.pop()
        if url in visited:
            continue
        visited.append(url)

        try:
            r = requests.get(url, headers={"User-Agent": "AIWebPageCheck/1.0"}, timeout=15)
        except Exception as e:
            print("Error", url, e)
            continue
        print("Get", r.status_code, url)

        # only process OK HTML pages
        if r.status_code != 200 or "text/html" not in r.headers.get("Content-Type", ""):
            continue

        soup = BeautifulSoup(r.content, "html.parser")

        # add every word of the page to the index
        for word in soup.get_text(" ").lower().split():
            word = word.strip(".,:;!?()[]\"'")   # remove punctuation around the word
            if word == "":
                continue
            if word not in index:
                index[word] = []
            if url not in index[word]:
                index[word].append(url)

        # follow links on the same server only
        for link in soup.select("a[href]"):
            target, _ = urldefrag(urljoin(r.url, link["href"]))
            if urlparse(target).netloc == server and target not in visited:
                agenda.append(target)


def search(words):
    """Return a list of URLs of the pages that contain ALL the words in the list."""
    result = None
    for word in words:
        urls = set(index.get(word.lower(), []))   # pages with this word
        if result is None:
            result = urls
        else:
            result = result & urls                 # keep only pages that have all words
    return list(result or [])


# Test the functionality
if __name__ == "__main__":
    crawl(start_url)
    print("\nWords in the index:", len(index))

    for test in [["hypertext"], ["world", "wide", "web"], ["notawordxyz"]]:
        found = search(test)
        print("\nsearch(", test, ") ->", len(found), "pages")
        for url in found:
            print("  ", url)
