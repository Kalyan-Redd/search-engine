import os
from flask import Flask, request, render_template
from whoosh import index
from whoosh.qparser import QueryParser

# full path of the index folder (next to this file), so it also works on a server
INDEX_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "indexdir")

# Start the web app with:  python app.py
# Then open http://127.0.0.1:5000 in the browser.
# (Run crawler.py before, so the index exists.)

app = Flask(__name__)


def search(words):
    """Search the index and return a list of results and a spelling suggestion."""
    ix = index.open_dir(INDEX_DIR)
    print("Pages in the index:", ix.doc_count())   # shows in the terminal, helps to find problems
    with ix.searcher() as searcher:
        # the query parser turns the text into a query.
        # By default all words must be in the page (AND).
        query = QueryParser("content", ix.schema).parse(words)
        results = searcher.search(query, limit=20)

        # Extra: "Did you mean ...?" if a word is spelled wrong
        corrected = searcher.correct_query(query, words)
        suggestion = None
        if corrected.query != query:
            suggestion = corrected.string

        found = []
        for r in results:
            # teaser = short part of the text with the search words in it
            teaser = r.highlights("content")
            found.append({"url": r["url"], "title": r["title"], "teaser": teaser})
        return found, suggestion


@app.route("/")
def start():
    return render_template("start.html")


@app.route("/search")
def search_page():
    q = request.args.get("q", "")
    results, suggestion = search(q)
    return render_template("results.html", q=q, results=results, suggestion=suggestion)


if __name__ == "__main__":
    app.run(debug=True)
