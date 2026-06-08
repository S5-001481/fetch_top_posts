import praw
from config import *
import pandas as pd
import json

class ScraperError(Exception):
    """显示出了什麽错"""

def set_reddit() -> praw.Reddit:
    if not REDDIT_CLIENT_ID or not REDDIT_CLIENT_SECRET or not REDDIT_USER_AGENT:
        raise ScraperError("缺少 Reddit 凭据")
    try:
        reddit = praw.Reddit(
            client_id=REDDIT_CLIENT_ID.strip(),
            client_secret=REDDIT_CLIENT_SECRET.strip(),
            user_agent=REDDIT_USER_AGENT.strip(),
            check_for_async=False,
        )
        reddit.read_only = True
        # 测试连接
        reddit.subreddit("python").display_name

        return reddit
    except Exception as exc:
        raise ScraperError("Reddit API 验证失败") from exc

def get_subreddit(reddit) -> str:

    name = input("请输入 subreddit 名称：").strip()
    #兼容r/格式
    if name.startswith("r/"):
        name = name[2:]
    if not name:
        name = "wallstreetbets"
    try:
        subreddit = reddit.subreddit(name)
        # 触发一次请求验证是否存在
        _ = subreddit.display_name
        print(f"成功连接到 r/{name}")
        return name
    except Exception:
        print(f"找不到 r/{name}，请重新输入。")

def get_time_filter() -> str:
    # 选择 Reddit Top 帖子的时间范围
    mapping = {
        "d": "day",
        "w": "week",
        "m": "month",
        "y": "year",
        "a": "all"
    }
    choice = input(
        "选择时间范围 "
        "(d=day, w=week, m=month, y=year, a=all): "
    ).lower().strip()
    return mapping.get(choice, "week")

def get_limit(default: int = 50) -> int:
    """
    获取抓取帖子数量
    """

    while True:
        value = input(
            f"请输入抓取帖子数量 (默认 {default}): "
        ).strip()

        if value == "":
            return default

        try:
            limit = int(value)

            if limit <= 0:
                print("请输入大于 0 的数字")
                continue

            return limit

        except ValueError:
            print("请输入整数")

def fetch_posts() -> pd.DataFrame:
    reddit = set_reddit()
    subreddit_name = get_subreddit(reddit)
    time_filter = get_time_filter()
    limit = get_limit()
    subreddit = reddit.subreddit(subreddit_name)
    posts = []
    try:
        for post in subreddit.top(time_filter,limit):
            #排序
            post.comment_sort = "top"
            #加载评论
            post.comments.replace_more(limit=0)
            comments = []
            for comment in post.comments[:20]:
                comments.append({
                    "comment_id": comment.id,
                    "body": comment.body,
                    "score": comment.score
                })
            posts.append({
                # "id": post.id,
                "title": post.title,
                "content": post.selftext,
                # "author": str(post.author),
                "score": post.score,
                "created": post.created_utc,
                # "url": post.url,
                "num_comments": post.num_comments,
                "comments": comments
            })
            print(f"完成了第 {len(posts)} 条帖子")
        print(f"获取到 {len(posts)} 条帖子")
        return pd.DataFrame(posts)
    except ScraperError:
        raise
    except Exception as exc:
        raise ScraperError(f"抓取帖子失败：{exc}") from exc

def save_to_csv(df: pd.DataFrame, filename: str) -> None:
    df.to_csv(
        filename,
        index=False,
        encoding="utf-8-sig"
    )
    print(f"已保存到 {filename}")

# #获取每个帖子的评论
# for post in posts:

#     print("=" * 50)
#     print(post.title)

#     post.comments.replace_more(limit=0)
#     comments = post.comments.list()

#     for comment in comments[:20]:
#         print(comment.author)
#         print(comment.body)
#         print("-" * 30)


# #保存帖子
# all_data = []
# for post in today_posts:
#     post.comments.replace_more(limit=0)
#     comments = post.comments.list()

#     for comment in comments:
#         all_data.append({
#             "post_id": post.id,
#             "post_title": post.title,
#             "comment_id": comment.id,
#             "comment_author": str(comment.author),
#             "comment_score": comment.score,
#             "comment_body": comment.body
#         })



