import os
import pandas as pd
import streamlit as st

from engine.clients import list_clients, load_client
from engine.parsers.vista_social import read_vista_files
from engine.parsers.posts import read_posts_csv
from engine.metrics.kpis import compute_profile_month, compute_deltas, fmt_metric
from engine.metrics.formatting import fmt_int
from engine.metrics.top_posts import compute_top_posts
from engine.render.pptx import generate_pptx
from engine.render.charts import render_timeline_cards

NETWORK_LABELS = {
    "instagram": "Instagram",
    "linkedin": "LinkedIn",
    "facebook": "Facebook",
    "tiktok": "TikTok",
    "twitter": "X / Twitter",
    "youtube": "YouTube",
}

OPTIONAL_METRICS = set()


def _month_label_full(month: pd.Period) -> str:
    names = [
        "Janvier",
        "Fevrier",
        "Mars",
        "Avril",
        "Mai",
        "Juin",
        "Juillet",
        "Aout",
        "Septembre",
        "Octobre",
        "Novembre",
        "Decembre",
    ]
    return f"{names[month.month - 1]} {month.year}"


def _month_labels_short(months: list[pd.Period]) -> list[str]:
    names = ["Jan", "Fev", "Mar", "Avr", "Mai", "Jun", "Jul", "Aou", "Sep", "Oct", "Nov", "Dec"]
    return [names[m.month - 1] for m in months]


def _monthly_periods(df: pd.DataFrame, current_month: pd.Period | None, limit: int = 12) -> list[pd.Period]:
    if df is None or df.empty or "date" not in df.columns:
        return []
    data = df.dropna(subset=["date"]).copy()
    if data.empty:
        return []
    months = sorted(set(data["date"].dt.to_period("M")))
    if current_month:
        months = [m for m in months if m <= current_month]
    return months[-limit:]


def _series_values(df: pd.DataFrame, metric: str, agg: str, months: list[pd.Period]) -> list[float]:
    if not months:
        return []
    if df is None or df.empty or metric not in df.columns or "date" not in df.columns:
        return [0.0] * len(months)
    data = df.dropna(subset=["date"]).copy()
    if data.empty:
        return [0.0] * len(months)
    data["month"] = data["date"].dt.to_period("M")
    if agg == "last":
        grouped = data.sort_values("date").groupby("month")[metric].last()
    else:
        grouped = data.groupby("month")[metric].sum()
    return [float(grouped.get(m, 0.0)) for m in months]


def _pad_left(values: list[str], total: int, pad: str = "") -> list[str]:
    if len(values) >= total:
        return values[-total:]
    return [pad] * (total - len(values)) + values


def _badge(delta: str) -> str:
    if not delta or delta == "—":
        return "—"
    s = str(delta).strip()
    if s.startswith("+"):
        return f"▲ {s}"
    if s.startswith("-"):
        return f"▼ {s}"
    if s == "0" or s == "0%":
        return "→ 0"
    return f"▲ {s}"


def _progress_pct(cur: float | None, target: float) -> str:
    if cur is None or target <= 0:
        return "—"
    return f"{round((cur / target) * 100):.0f}%"


def _sum_until(df: pd.DataFrame, metric: str, current_month: pd.Period | None) -> float | None:
    if df is None or df.empty or metric not in df.columns:
        return None
    if "date" not in df.columns or df["date"].notna().sum() == 0:
        return float(pd.to_numeric(df[metric], errors="coerce").fillna(0).sum())
    data = df.dropna(subset=["date"]).copy()
    if data.empty:
        return None
    if current_month is not None:
        data = data[data["date"].dt.to_period("M") <= current_month]
    if data.empty:
        return None
    return float(pd.to_numeric(data[metric], errors="coerce").fillna(0).sum())


def _last_until(df: pd.DataFrame, metric: str, current_month: pd.Period | None) -> float | None:
    if df is None or df.empty or metric not in df.columns:
        return None
    if "date" not in df.columns or df["date"].notna().sum() == 0:
        series = pd.to_numeric(df[metric], errors="coerce")
        if series.notna().sum() == 0:
            return None
        series = series.fillna(0)
        last_val = float(series.iloc[-1])
        if metric == "followers" and last_val == 0 and (series > 0).any():
            return float(series[series > 0].iloc[-1])
        return last_val
    data = df.dropna(subset=["date"]).copy()
    if data.empty:
        return None
    if current_month is not None:
        data = data[data["date"].dt.to_period("M") <= current_month]
    if data.empty:
        return None
    series = pd.to_numeric(data[metric], errors="coerce").fillna(0)
    last_val = float(series.iloc[-1])
    if metric == "followers" and last_val == 0 and (series > 0).any():
        return float(series[series > 0].iloc[-1])
    return last_val


def _format_month_series(
    df: pd.DataFrame,
    metric: str,
    agg: str,
    current_month: pd.Period | None,
    limit: int = 12,
) -> str:
    if df is None or df.empty or "date" not in df.columns or metric not in df.columns:
        return "—"
    data = df.dropna(subset=["date"]).copy()
    if data.empty:
        return "—"
    data["month"] = data["date"].dt.to_period("M")
    if agg == "last":
        grouped = data.sort_values("date").groupby("month")[metric].last()
    else:
        grouped = data.groupby("month")[metric].sum()
    months = sorted(grouped.index.tolist())
    if current_month and current_month in months:
        months = [m for m in months if m <= current_month]
    months = months[-limit:]
    lines = []
    for m in months:
        val = grouped.get(m)
        label = _month_label_full(m)
        lines.append(f"{label}: {fmt_int(val) if val is not None else '—'}")
    return "\n".join(lines) if lines else "—"


# -----------------------------
# AUTH (simple)
# -----------------------------

def check_password():
    pw = os.getenv("TEAM_PASSWORD")
    if not pw:
        st.warning("TEAM_PASSWORD non defini: acces ouvert pour cette session.")
        return True

    if "auth_ok" not in st.session_state:
        st.session_state["auth_ok"] = False

    if st.session_state["auth_ok"]:
        return True

    st.title("JumpStart Reporting")
    st.subheader("Acces equipe")
    entered = st.text_input("Mot de passe", type="password")

    if st.button("Se connecter"):
        if entered == pw:
            st.session_state["auth_ok"] = True
            st.rerun()
        else:
            st.error("Mot de passe incorrect.")
    st.stop()


check_password()

# -----------------------------
# UI
# -----------------------------

st.markdown(
    "<style>"
    ".main { padding-top: 1rem; }"
    "h1 { letter-spacing: -0.5px; }"
    "div[data-testid='stButton'] > button { width: 100%; }"
    "</style>",
    unsafe_allow_html=True,
)

st.title("JumpStart Reporting")
st.caption("Rapports mensuels multi-clients - JumpStart Studio.")
st.markdown(
    "**Mode d'emploi (2-3 minutes)**\n"
    "1. Choisir le client et le mois du reporting.\n"
    "2. Charger les CSV Vista Social multi-mois (un par reseau).\n"
    "3. Completer les champs manuels (resume, contenus, Ads, top posts).\n"
    "4. Generer et telecharger le PPTX."
)
st.info("Astuce: charge des CSV multi-mois propres, puis selectionne le mois a rapporter.")

clients = list_clients()
if not clients:
    st.error("Aucun client detecte dans engine/clients.")
    st.stop()

client_by_label = {c.label: c.slug for c in clients}
selected_label = st.selectbox("Client", list(client_by_label.keys()))
client = load_client(client_by_label[selected_label])

if not os.path.exists(client.template):
    st.error(f"Template PPTX manquant : {client.template}")
    st.stop()

period_label = st.text_input(
    "Periode (ex: Juin 2025 / 1er au 30 juin 2025)", ""
)
report_title = st.text_input(
    "Titre rapport (si tag {{report_title}})",
    f"{client.label} - Social Media Reporting",
)

st.subheader("Resume general")
summary_text = st.text_area("Texte du resume", height=160)
# Content stats (only for some clients)
content_videos = 0
content_pending = "—"
content_days_used_pct = "—"
if client.needs_content_stats:
    st.subheader("Stats contenus")
    c1, c2, c3 = st.columns(3)
    with c1:
        content_videos = st.number_input("Videos publiees", min_value=0, value=0, step=1)
    with c2:
        content_pending = st.text_input("Tournages en attente", "—")
    with c3:
        content_days_used_pct = st.text_input("Jours consommes", "—")

manual_values = {}
if client.manual_fields:
    st.subheader("Champs manuels")
    for field in client.manual_fields:
        key = field.get("key")
        label = field.get("label", key)
        ftype = field.get("type", "text")
        if ftype == "textarea":
            manual_values[key] = st.text_area(label, height=120)
        else:
            manual_values[key] = st.text_input(label)

st.divider()

st.subheader("CSV Vista Social - multi-mois (obligatoire)")
st.caption("Charge un CSV par reseau avec plusieurs mois (minimum 2 mois pour les deltas).")
uploads_hist = {}
cols3 = st.columns(2)
for i, net in enumerate(client.networks):
    with cols3[i % 2]:
        uploads_hist[net] = st.file_uploader(
            f"{NETWORK_LABELS.get(net, net)} - CSV multi-mois",
            type=["csv"],
            accept_multiple_files=True,
            key=f"hist_{net}",
        )

available_months = []
month_label_map = {}
for net, files in uploads_hist.items():
    if not files:
        continue
    df_preview, _ = read_vista_files(files, [])
    if "date" in df_preview.columns and df_preview["date"].notna().any():
        periods = df_preview["date"].dt.to_period("M").unique().tolist()
        available_months.extend(periods)

if available_months:
    month_periods = sorted(set(available_months))
    month_labels = [_month_label_full(p) for p in month_periods]
    month_label_map = {label: period for label, period in zip(month_labels, month_periods)}
    selected_month_label = st.selectbox(
        "Mois du reporting",
        month_labels,
        index=len(month_labels) - 1,
    )
else:
    selected_month_label = st.selectbox("Mois du reporting", ["—"], index=0)

st.subheader("CSV Posts (client) - mois en cours")
posts_csv = None
if client.needs_posts_csv:
    st.caption("Utilise le CSV Top Posts du client (inclure un champ reseau si possible).")
    posts_csv = st.file_uploader("CSV Posts (client, mois en cours)", type=["csv"])

st.subheader("Images Top Posts (optionnel, recommande pour test)")
st.caption("Ajoute les visuels top posts si tu veux les afficher dans le PPTX.")
images = {}
if "instagram" in client.top_posts:
    images["TOP_POST_INSTAGRAM_1"] = st.file_uploader(
        "Image Top Post Instagram", type=["png", "jpg", "jpeg"]
    )
if "linkedin" in client.top_posts:
    images["TOP_POST_LINKEDIN_1"] = st.file_uploader(
        "Image Top Post LinkedIn", type=["png", "jpg", "jpeg"]
    )
if "facebook" in client.top_posts:
    images["TOP_POST_FACEBOOK_1"] = st.file_uploader(
        "Image Top Post Facebook", type=["png", "jpg", "jpeg"]
    )
if "tiktok" in client.top_posts:
    images["TOP_POST_TIKTOK_1"] = st.file_uploader(
        "Image Top Post TikTok", type=["png", "jpg", "jpeg"]
    )
if "twitter" in client.top_posts:
    images["TOP_POST_TWITTER_1"] = st.file_uploader(
        "Image Top Post Twitter", type=["png", "jpg", "jpeg"]
    )
if "youtube" in client.top_posts:
    images["TOP_POST_YOUTUBE_1"] = st.file_uploader(
        "Image Top Post YouTube", type=["png", "jpg", "jpeg"]
    )

st.divider()

st.subheader("Prochaines etapes")
ns = []
cols_ns = st.columns(client.next_steps_count)
for idx in range(client.next_steps_count):
    with cols_ns[idx]:
        title = st.text_input(f"Etape {idx + 1} - Titre", key=f"ns{idx + 1}_t")
        text = st.text_area(
            f"Etape {idx + 1} - Texte", height=100, key=f"ns{idx + 1}_x"
        )
        ns.append((title, text))

st.divider()

if st.button("Generer le PPTX"):
    missing = [net for net in client.networks if not uploads_hist.get(net)]
    if missing:
        st.error("CSV multi-mois manquants : " + ", ".join(missing))
        st.stop()

    issues = []
    summaries = []
    cur_kpis = {}
    prev_kpis = {}
    cur_dfs = {}
    prev_dfs = {}
    hist_dfs = {}

    current_month = None
    if selected_month_label != "—" and selected_month_label in month_label_map:
        current_month = month_label_map[selected_month_label]

    month_for_net = {}
    for net in client.networks:
        required = [
            m
            for m in sorted(set(client.network_metrics.get(net, [])) - OPTIONAL_METRICS)
            if not m.startswith("evolution_")
            and not m.startswith("evo_")
            and not m.endswith("_badge")
            and m != "reach"
        ]
        df_hist, per_issues = read_vista_files(uploads_hist[net], required)
        if per_issues:
            issues.extend(
                [f"{NETWORK_LABELS.get(net, net)} (multi-mois): {msg}" for msg in per_issues]
            )
        hist_dfs[net] = df_hist
        df_cur = None
        if "date" in df_hist.columns and df_hist["date"].notna().any():
            months = df_hist["date"].dt.to_period("M")
            desired_month = current_month if current_month in months.values else None
            if desired_month is None:
                desired_month = months.max()
            month_for_net[net] = desired_month
            df_cur = df_hist[months == desired_month].copy()
            prev_months = sorted(set(months.unique()) - {desired_month})
            if prev_months:
                df_prev_auto = df_hist[months == prev_months[-1]].copy()
                prev_dfs[net] = df_prev_auto
                prev_kpis[net] = compute_profile_month(df_prev_auto)
        if df_cur is None:
            df_cur = df_hist.copy()
        cur_kpis[net] = compute_profile_month(df_cur)
        cur_dfs[net] = df_cur

        if "date" in df_hist.columns and df_hist["date"].notna().any():
            date_min = df_hist["date"].min().strftime("%Y-%m-%d")
            date_max = df_hist["date"].max().strftime("%Y-%m-%d")
        else:
            date_min = date_max = "—"
        summaries.append(
            {
                "reseau": NETWORK_LABELS.get(net, net),
                "lignes": len(df_hist),
                "date_min": date_min,
                "date_max": date_max,
            }
        )

    if issues:
        st.error("Des erreurs ont ete detectees dans les CSV :")
        for msg in issues:
            st.write(f"- {msg}")
        st.stop()

    st.subheader("Resume des donnees detectees")
    st.dataframe(summaries, use_container_width=True)

    mapping = {tag: "—" for tag in client.expected_tags}
    period_label_value = period_label or (
        selected_month_label if selected_month_label != "—" else "—"
    )
    mapping.update(
        {
            "period_label": period_label_value,
            "summary_text": summary_text or "—",
            "report_title": report_title or "—",
            "content.videos": fmt_int(content_videos),
            "content.pending_shoots": content_pending or "—",
            "content.days_used": content_days_used_pct or "—",
        }
    )
    for key, value in manual_values.items():
        mapping[key] = value or "—"

    for i, (t, x) in enumerate(ns, start=1):
        mapping[f"next_step_{i}.title"] = t or "—"
        mapping[f"next_step_{i}.text"] = x or "—"

    def set_if(tag: str, value: str):
        if tag in mapping:
            mapping[tag] = value

    def sum_metric(metric: str, data: dict, nets: list[str] | None = None):
        values = [v.get(metric) for k, v in data.items() if nets is None or k in nets]
        if any(v is None for v in values):
            return None
        return sum(values)

    global_cur = {m: sum_metric(m, cur_kpis) for m in client.global_metrics}
    global_prev = None
    if all(prev_kpis.get(n) for n in client.networks):
        global_prev = {m: sum_metric(m, prev_kpis, client.networks) for m in client.global_metrics}
        global_cur_for_delta = {m: sum_metric(m, cur_kpis, client.networks) for m in client.global_metrics}
    else:
        global_cur_for_delta = global_cur

    for metric, value in global_cur.items():
        set_if(f"global.{metric}", fmt_metric(value))
    gd = compute_deltas(global_cur_for_delta, global_prev)
    set_if("global.followers_delta", gd["followers_delta"])
    set_if("global.followers_delta_badge", _badge(gd["followers_delta"]))
    set_if("global.impressions_delta_pct", gd["impressions_delta_pct"])
    set_if("global.impressions_delta_badge", _badge(gd["impressions_delta_pct"]))
    set_if("global.interactions_delta_pct", gd["interactions_delta_pct"])
    set_if("global.interactions_delta_badge", _badge(gd["interactions_delta_pct"]))
    set_if("global.reach_delta_pct", gd["reach_delta_pct"])

    for net, k in cur_kpis.items():
        d = compute_deltas(k, prev_kpis.get(net))
        for metric in ["posts", "followers", "impressions", "interactions", "reach"]:
            set_if(f"{net}.{metric}", fmt_metric(k.get(metric)))
        set_if(f"{net}.followers_delta", d["followers_delta"])
        set_if(f"{net}.followers_delta_badge", _badge(d["followers_delta"]))
        set_if(f"{net}.impressions_delta_pct", d["impressions_delta_pct"])
        set_if(f"{net}.impressions_delta_badge", _badge(d["impressions_delta_pct"]))
        set_if(f"{net}.interactions_delta_pct", d["interactions_delta_pct"])
        set_if(f"{net}.interactions_delta_badge", _badge(d["interactions_delta_pct"]))
        set_if(f"{net}.reach_delta_pct", d["reach_delta_pct"])
        set_if(f"{net}.reach_delta_badge", _badge(d["reach_delta_pct"]))
        history_df = hist_dfs.get(net)
        effective_month = month_for_net.get(net)
        set_if(
            f"{net}.evolution_followers",
            _format_month_series(history_df, "followers", "last", effective_month),
        )
        set_if(
            f"{net}.evolution_impressions",
            _format_month_series(history_df, "impressions", "sum", effective_month),
        )
        set_if(
            f"{net}.evolution_interactions",
            _format_month_series(history_df, "interactions", "sum", effective_month),
        )
        # Timeline cards data (12 months)
        if history_df is not None:
            periods = _monthly_periods(history_df, effective_month, limit=12)
            labels = _month_labels_short(periods)
            labels = _pad_left(labels, 12, "")
            for idx, label in enumerate(labels, start=1):
                mapping[f"{net}.evo_month_{idx:02d}"] = label
            for metric, agg in [("followers", "last"), ("impressions", "sum"), ("interactions", "sum")]:
                values = _series_values(history_df, metric, agg, periods)
                values = [fmt_int(v) if v is not None else "—" for v in values]
                values = _pad_left(values, 12, "—")
                for idx, value in enumerate(values, start=1):
                    mapping[f"{net}.evo_{metric}_{idx:02d}"] = value

    if client.slug == "ligue-nationale-de-handball":
        targets = {
            "global": {"impressions": 175_000_000, "followers": 775_000},
            "tiktok": {"followers": 330_000, "interactions": 2_400_000, "impressions": 32_000_000},
            "instagram": {"followers": 180_000, "interactions": 5_000_000, "impressions": 95_000_000},
            "facebook": {"followers": 145_000, "interactions": 550_000, "impressions": 40_000_000},
            "twitter": {"interactions": 75_000, "impressions": 5_000_000},
            "youtube": {"followers": 57_000, "interactions": 200_000, "impressions": 4_000_000},
        }
        season_month = month_for_net.get("instagram")
        global_impressions = sum(
            v for v in (
                _sum_until(hist_dfs.get(net), "impressions", season_month)
                for net in client.networks
            )
            if v is not None
        ) if client.networks else None
        global_followers = sum(
            v for v in (
                _last_until(hist_dfs.get(net), "followers", season_month)
                for net in client.networks
            )
            if v is not None
        ) if client.networks else None
        mapping["lnh.global.impressions.cur"] = fmt_int(global_impressions) if global_impressions is not None else "—"
        mapping["lnh.global.impressions.target"] = fmt_int(targets["global"]["impressions"])
        mapping["lnh.global.impressions.pct"] = _progress_pct(global_impressions, targets["global"]["impressions"])
        mapping["lnh.global.followers.cur"] = fmt_int(global_followers) if global_followers is not None else "—"
        mapping["lnh.global.followers.target"] = fmt_int(targets["global"]["followers"])
        mapping["lnh.global.followers.pct"] = _progress_pct(global_followers, targets["global"]["followers"])

        mapping["lnh.global.impressions.bar"] = mapping["lnh.global.impressions.pct"]
        mapping["lnh.global.followers.bar"] = mapping["lnh.global.followers.pct"]

        for net in ["tiktok", "instagram", "facebook", "twitter", "youtube"]:
            df = hist_dfs.get(net)
            net_targets = targets.get(net, {})
            for metric in ["followers", "interactions", "impressions"]:
                cur = (
                    _last_until(df, metric, season_month)
                    if metric == "followers"
                    else _sum_until(df, metric, season_month)
                )
                target = net_targets.get(metric)
                mapping[f"lnh.{net}.{metric}.cur"] = fmt_int(cur) if cur is not None else "—"
                if target:
                    mapping[f"lnh.{net}.{metric}.target"] = fmt_int(target)
                    mapping[f"lnh.{net}.{metric}.pct"] = _progress_pct(cur, target)
                    mapping[f"lnh.{net}.{metric}.bar"] = mapping[f"lnh.{net}.{metric}.pct"]
                else:
                    mapping[f"lnh.{net}.{metric}.target"] = "—"
                    mapping[f"lnh.{net}.{metric}.pct"] = "—"
                    mapping[f"lnh.{net}.{metric}.bar"] = "—"

    if client.needs_posts_csv:
        if posts_csv is None:
            st.warning(
                "CSV Posts non fourni : les tags top posts resteront vides si presents dans le template."
            )
        else:
            posts_df = read_posts_csv(posts_csv)
            mapping.update(compute_top_posts(posts_df))
            if "network" not in posts_df.columns and "platform" not in posts_df.columns:
                for net in client.top_posts:
                    tmp = posts_df.copy()
                    tmp["network"] = net
                    mapping.update(compute_top_posts(tmp))
        for net in client.top_posts:
            imp = mapping.get(f"top_{net}.impressions", "—")
            inter = mapping.get(f"top_{net}.interactions", "—")
            reach = mapping.get(f"top_{net}.reach", "—")
            if imp == "—" and inter == "—" and reach == "—":
                mapping[f"top_{net}.line"] = "Donnees non disponibles"
            else:
                if reach != "—":
                    mapping[f"top_{net}.line"] = f"{imp} impressions | {inter} interactions | {reach} portee"
                else:
                    mapping[f"top_{net}.line"] = f"{imp} impressions | {inter} interactions"

    image_bytes = {}
    for shape_name, up in images.items():
        if up is not None:
            image_bytes[shape_name] = up.getvalue()

    # Evolution visuelle (timeline cards).
    for net in client.networks:
        hist_df = hist_dfs.get(net)
        if hist_df is None or hist_df.empty:
            continue
        current_for_net = month_for_net.get(net)
        months = _monthly_periods(hist_df, current_for_net, limit=12)
        if not months:
            continue
        labels = _month_labels_short(months)
        highlight_idx = len(months) - 1

        def build_values(metric: str, agg: str) -> list[str]:
            vals = _series_values(hist_df, metric, agg, months)
            return [fmt_int(v) if v is not None else "—" for v in vals]

        if client.slug == "ligue-nationale-de-handball":
            impressions = build_values("impressions", "sum")
            interactions = build_values("interactions", "sum")
            image_bytes[f"CHART_{net.upper()}_IMPRESSIONS"] = render_timeline_cards(
                labels, impressions, client.primary_color, highlight_index=highlight_idx
            )
            image_bytes[f"CHART_{net.upper()}_INTERACTIONS"] = render_timeline_cards(
                labels, interactions, client.primary_color, highlight_index=highlight_idx
            )
        else:
            followers = build_values("followers", "last")
            impressions = build_values("impressions", "sum")
            interactions = build_values("interactions", "sum")
            image_bytes[f"CHART_{net.upper()}_FOLLOWERS"] = render_timeline_cards(
                labels, followers, client.primary_color, highlight_index=highlight_idx
            )
            image_bytes[f"CHART_{net.upper()}_IMPRESSIONS"] = render_timeline_cards(
                labels, impressions, client.primary_color, highlight_index=highlight_idx
            )
            image_bytes[f"CHART_{net.upper()}_INTERACTIONS"] = render_timeline_cards(
                labels, interactions, client.primary_color, highlight_index=highlight_idx
            )

    filename_base = (
        f"{client.label} - Rapport stats - {period_label_value or 'periode'}"
    ).replace("/", "-")
    mapping["footer_text"] = filename_base
    out_pptx = generate_pptx(client.template, mapping, image_bytes)

    st.success("PPTX genere avec succes!")
    st.download_button(
        "Telecharger le PPTX",
        data=out_pptx,
        file_name=filename_base + ".pptx",
        mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
    )
