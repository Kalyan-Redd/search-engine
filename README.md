# Search Engine (Task 2)

A small search engine that crawls one website and lets you search it in the browser.

## The four parts

1. **Crawler** (`crawler.py`): a separate program. It starts at one URL, downloads
   each page, and follows all links that stay on the same server. It only uses HTML pages.
2. **Index** (folder `indexdir`): the crawler saves the URL, title and text of every
   page in a Whoosh index.
3. **Query parser and search** (`search()` in `app.py`): Whoosh's `QueryParser` reads
   the words and finds the pages that contain all of them.
4. **Frontend** (`app.py` + `templates`): a Flask web app.
   - `/` shows the search form
   - `/search?q=...` shows the results as links with title and teaser text

## How to run it

1. Install the libraries:
   ```
   pip install -r requirements.txt
   ```
2. Run the crawler (this creates the `indexdir` folder):
   ```
   python crawler.py
   ```
   To crawl another website, change `start_url` at the top of `crawler.py`.
3. Start the web app:
   ```
   python app.py
   ```
4. Open http://127.0.0.1:5000 in the browser and search.

Note: the crawler stops after 200 pages so the crawl finishes quickly.
To crawl more pages, change the number 200 in `crawler.py`.
The CERN start URL uses `http://` because the HTTPS certificate of that site has expired.

## Week 1: in-memory index (`week1_index.py`)

Before using Whoosh, I built a simple index in memory:
a dictionary with **words as keys** and **lists of URLs** as values.
The function `search(["word1", "word2"])` returns the URLs of all pages
that contain all the words. In Week 2 this was replaced by the Whoosh index.

Run it with:
```
python week1_index.py
```
It crawls up to 50 pages and prints the results of some test searches.

## Extras

- **Search extra:** "Did you mean ...?" If a word is spelled wrong, a corrected
  search is suggested.
- **UI extras:** a simple design with CSS, teaser text with the search words
  highlighted in yellow, the number of results, and a search box on the results page.

## Screenshot

![Search results for "web"](screenshots/results.png.png)
