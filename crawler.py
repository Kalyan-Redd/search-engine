import os
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urldefrag, urlparse
from whoosh.index import create_in
from whoosh.fields import Schema, TEXT, ID


# It saves all pages into the folder "indexdir". The web app reads this folder.

# where to start crawling
start_url = "http://info.cern.ch/hypertext/WWW/TheProject.html"
server = urlparse(start_url).netloc   # e.g. "info.cern.ch"

# Structure of the index: url, title and text of each page.
# stored=True means we can show it later in the results.
schema = Schema(url=ID(stored=True), title=TEXT(stored=True), content=TEXT(stored=True))

# creates the index folder and an empty index in it
if not os.path.exists("indexdir"):
    os.mkdir("indexdir")
ix = create_in("indexdir", schema)
writer = ix.writer()

agenda = [start_url]   # pages we still have to visit
visited = []           # pages we already visited

while agenda and len(visited) < 200:   # stops after 200 pages
    url = agenda.pop()
    if url in visited:
        continue
    visited.append(url)

    # Get the page (if a page gives an error, skip it and continue with the next one)
    try:
        r = requests.get(url, headers={"User-Agent": "AIWebPageCheck/1.0"}, timeout=15)
    except Exception as e:
        print("Error", url, e)
        continue
    print("Get", r.status_code, url)

    # skip the page if it is not OK or not an HTML page
    if r.status_code != 200 or "text/html" not in r.headers.get("Content-Type", ""):
        continue

    # Parse the page
    soup = BeautifulSoup(r.content, "html.parser")

    # get the title (or use the url if the page has no title)
    if soup.title and soup.title.string:
        title = soup.title.string.strip()
    else:
        title = url

    # get the text of the page
    text = soup.get_text(" ", strip=True)

    # add the page to the index
    writer.add_document(url=url, title=title, content=text)

    # find all links on the page
    for link in soup.select("a[href]"):
        # make the link absolute and remove the part after #
        target, _ = urldefrag(urljoin(r.url, link["href"]))
        # only follow links on the same server
        if urlparse(target).netloc == server and target not in visited:
            agenda.append(target)

# save the index
writer.commit()
print("Finished.", len(visited), "pages visited.")
