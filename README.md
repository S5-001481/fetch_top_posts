## Reddit API Requirement

`main_code_fetch.py` requires a Reddit API key to fetch posts through the Reddit API.

### Option 1: Use Reddit API (Recommended)

Configure your Reddit API credentials before running `main_code_fetch.py`.

Benefits:

* Access to complete post content
* More reliable and flexible data retrieval
* No strict limitation on the number of fetched posts

### Option 2: Use RSS Feed (No API Key Required)

If you do not have a Reddit API key, you can use `fetch_reddit_rss.py` instead.

Limitations of the RSS approach:

* Only the latest **25 posts** can be retrieved
* Only post **titles** and a **short preview/beginning of the content** are available
* Full post content and additional metadata are not accessible through RSS feeds

Use the RSS method only when Reddit API access is unavailable.
