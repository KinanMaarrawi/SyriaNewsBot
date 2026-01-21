import feedparser
import datetime
import re
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


SOURCES = {
    "https://sana.sy/en/?feed=rss2": 2,
    "https://www.nytimes.com/svc/collections/v1/publish/http://www.nytimes.com/topic/destination/syria/rss.xml": 5,
    "https://www.dailymail.co.uk/news/syria/index.rss": 1,
    "https://www.theguardian.com/world/syria/rss": 4,
    "https://www.ajplus.net/rss": 3,
    "https://english.alarabiya.net/feed/rss2/en/News.xml": 3,
    "https://feeds.bbci.co.uk/news/world/middle_east/rss.xml": 4,
}

KEYWORD_GROUPS = {
    "syria": ["syria"],
    "jolani": ["al-sharaa", "sharaa", "jolani", "golani"],
    "regions": [
        "damascus",
        "homs",
        "tartus",
        "latakia",
        "hama",
        "idlib",
        "aleppo",
        "raqqa",
        "deir ez-zor",
        "hasaka",
        "al hasaka",
        "al-hasaka",
        "daraa",
        "qunietra",
        "sweida",
        "suwayda",
    ],
    "sects": ["druze", "alawite"],
    "actors": ["assad", "israel", "iran", "russia", "usa", "america", "trump"],
}


def normalize(text):
    return re.sub(r"[-–—]", " ", text.lower())


def freshness_score(entry):
    if not hasattr(entry, "published_parsed") or not entry.published_parsed:
        return 0

    published = datetime.datetime(*entry.published_parsed[:6])
    hours_old = (datetime.datetime.utcnow() - published).total_seconds() / 3600

    if hours_old < 6:
        return 5
    if hours_old < 24:
        return 3
    if hours_old < 72:
        return 1
    return 0


def relevance_score(text):
    score = 0
    for group in KEYWORD_GROUPS.values():
        if any(k in text for k in group):
            score += 2
    return score


def deduplicate_articles(articles, threshold=0.75):
    if len(articles) <= 1:
        return articles

    texts = [(a["title"] + " " + a.get("summary", "")).lower() for a in articles]

    tfidf = TfidfVectorizer(stop_words="english")
    vectors = tfidf.fit_transform(texts)

    similarity = cosine_similarity(vectors)

    kept = []
    used = set()

    for i in range(len(articles)):
        if i in used:
            continue

        group = [i]
        for j in range(i + 1, len(articles)):
            if similarity[i][j] >= threshold:
                group.append(j)
                used.add(j)

        # pick best article in the group (highest score)
        best = max((articles[k] for k in group), key=lambda x: x["score"])
        kept.append(best)

    return kept


def get_syria_news(limit=5):
    articles = []

    for url, source_weight in SOURCES.items():
        feed = feedparser.parse(url)
        for e in feed.entries:
            text = normalize(e.title + " " + e.get("summary", ""))
            rel_score = relevance_score(text)

            if rel_score == 0:
                continue

            score = source_weight + rel_score + freshness_score(e)

            articles.append(
                {"title": e.title, "link": e.link, "score": score, "source": url}
            )

    articles.sort(key=lambda x: x["score"], reverse=True)
    articles = deduplicate_articles(articles)
    return articles[:limit]
