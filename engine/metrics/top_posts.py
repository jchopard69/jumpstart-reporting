import pandas as pd

from .formatting import fmt_int


def _find_col(df: pd.DataFrame, *names: str):
    cols = {c.lower(): c for c in df.columns}
    for n in names:
        if n.lower() in cols:
            return cols[n.lower()]
    return None


def compute_top_posts(posts_df: pd.DataFrame) -> dict:
    df = posts_df.copy()

    network_col = _find_col(df, "network", "platform", "channel")
    if not network_col:
        return {}

    impressions_col = _find_col(df, "impressions", "impression")
    interactions_col = _find_col(df, "engagement", "interactions")
    comments_col = _find_col(df, "comments")
    clicks_col = _find_col(df, "clicks", "link clicks", "link_clicks")
    reactions_col = _find_col(df, "reactions", "likes")
    reach_col = _find_col(df, "reach")
    url_col = _find_col(df, "url", "link", "permalink", "post url", "post_url")
    title_col = _find_col(df, "title", "post", "post name", "message", "caption", "text")

    def pick(network_key: str, score_col: str | None):
        net_series = df[network_col].astype(str).str.lower()
        if network_key == "twitter":
            mask = net_series.str.contains("twitter", na=False) | net_series.eq("x")
        else:
            mask = net_series.str.contains(network_key, na=False)
        sub = df[mask]
        if sub.empty:
            return None
        if score_col and score_col in sub.columns:
            sub["_score"] = pd.to_numeric(sub[score_col], errors="coerce").fillna(0)
        else:
            sub["_score"] = 0
        return sub.sort_values("_score", ascending=False).head(1)

    def val(row, col):
        if row is None or row.empty or col is None or col not in row.columns:
            return "—"
        v = pd.to_numeric(row.iloc[0][col], errors="coerce")
        if pd.isna(v):
            return "—"
        return fmt_int(v)

    def link_val(row, col):
        if row is None or row.empty or col is None or col not in row.columns:
            return "—"
        v = str(row.iloc[0][col]).strip()
        return v if v and v != "nan" else "—"

    def title_val(row, col):
        if row is None or row.empty or col is None or col not in row.columns:
            return "—"
        v = str(row.iloc[0][col]).strip()
        return v if v and v != "nan" else "—"

    def summary_val(row, col):
        value = title_val(row, col)
        if value == "—":
            return value
        if len(value) > 90:
            return value[:87].strip() + "..."
        return value

    out = {}

    ig = pick("insta", impressions_col or reach_col)
    if ig is not None:
        out.update(
            {
                "top_instagram.impressions": val(ig, impressions_col),
                "top_instagram.interactions": val(ig, interactions_col),
                "top_instagram.comments": val(ig, comments_col),
                "top_instagram.reach": val(ig, reach_col),
                "top_instagram.url": link_val(ig, url_col),
                "top_instagram.name": title_val(ig, title_col),
                "top_instagram.summary": summary_val(ig, title_col),
            }
        )

    li = pick("linkedin", impressions_col)
    if li is not None:
        out.update(
            {
                "top_linkedin.impressions": val(li, impressions_col),
                "top_linkedin.interactions": val(li, interactions_col),
                "top_linkedin.reactions": val(li, reactions_col),
                "top_linkedin.clicks": val(li, clicks_col),
                "top_linkedin.comments": val(li, comments_col),
                "top_linkedin.reach": val(li, reach_col),
                "top_linkedin.url": link_val(li, url_col),
                "top_linkedin.name": title_val(li, title_col),
                "top_linkedin.summary": summary_val(li, title_col),
            }
        )

    fb = pick("facebook", impressions_col or reach_col)
    if fb is not None:
        out.update(
            {
                "top_facebook.impressions": val(fb, impressions_col),
                "top_facebook.interactions": val(fb, interactions_col),
                "top_facebook.comments": val(fb, comments_col),
                "top_facebook.reach": val(fb, reach_col),
                "top_facebook.url": link_val(fb, url_col),
                "top_facebook.name": title_val(fb, title_col),
                "top_facebook.summary": summary_val(fb, title_col),
            }
        )

    tt = pick("tiktok", impressions_col or reach_col)
    if tt is not None:
        out.update(
            {
                "top_tiktok.impressions": val(tt, impressions_col),
                "top_tiktok.interactions": val(tt, interactions_col),
                "top_tiktok.comments": val(tt, comments_col),
                "top_tiktok.reach": val(tt, reach_col),
                "top_tiktok.url": link_val(tt, url_col),
                "top_tiktok.name": title_val(tt, title_col),
                "top_tiktok.summary": summary_val(tt, title_col),
            }
        )

    tw = pick("twitter", impressions_col or reach_col)
    if tw is not None:
        out.update(
            {
                "top_twitter.impressions": val(tw, impressions_col),
                "top_twitter.interactions": val(tw, interactions_col),
                "top_twitter.comments": val(tw, comments_col),
                "top_twitter.reach": val(tw, reach_col),
                "top_twitter.url": link_val(tw, url_col),
                "top_twitter.name": title_val(tw, title_col),
                "top_twitter.summary": summary_val(tw, title_col),
            }
        )

    yt = pick("youtube", impressions_col or reach_col)
    if yt is not None:
        out.update(
            {
                "top_youtube.impressions": val(yt, impressions_col),
                "top_youtube.interactions": val(yt, interactions_col),
                "top_youtube.comments": val(yt, comments_col),
                "top_youtube.reach": val(yt, reach_col),
                "top_youtube.url": link_val(yt, url_col),
                "top_youtube.name": title_val(yt, title_col),
                "top_youtube.summary": summary_val(yt, title_col),
            }
        )

    return out
