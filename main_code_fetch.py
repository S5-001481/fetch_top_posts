from fetch_reddit_api import *
def main():
    df = fetch_posts()
    save_to_csv(df, "reddit_posts.csv")
    
    df.to_json(
    "reddit_data.json",
    orient="records",
    force_ascii=False,
    indent=2
)
    
if __name__ == "__main__":
    main()