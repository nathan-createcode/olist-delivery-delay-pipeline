"""Generate README images (SVG) for the Olist data pipeline project.
All numbers below come from the project's own build output and docs."""
import os

OUT = os.path.join(os.path.dirname(__file__), "out")

# ---- design tokens -------------------------------------------------------
BG = "#0B1220"
CARD = "#111A2E"
CARD2 = "#0E1628"
LINE = "#22304D"
TEXT = "#E6EDF7"
MUTED = "#8B98AE"
DIM = "#5D6B84"
CYAN = "#38BDF8"
BRONZE = "#D58B4F"
SILVER = "#AEB9CA"
GOLD = "#E9B949"
GREEN = "#34D399"
RED = "#F87171"
VIOLET = "#A78BFA"
SANS = "Inter, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "'DejaVu Sans Mono', Consolas, Menlo, monospace"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def svg_open(w, h):
    return [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">',
        "<defs>",
        f'<pattern id="dots" width="22" height="22" patternUnits="userSpaceOnUse">'
        f'<circle cx="2" cy="2" r="1" fill="{LINE}"/></pattern>',
        f'<marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
        f'<path d="M0,0 L10,5 L0,10 z" fill="{CYAN}"/></marker>',
        f'<marker id="arrd" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">'
        f'<path d="M0,0 L10,5 L0,10 z" fill="{DIM}"/></marker>',
        "</defs>",
        f'<rect x="0" y="0" width="{w}" height="{h}" rx="20" fill="{BG}"/>',
        f'<rect x="0" y="0" width="{w}" height="{h}" rx="20" fill="url(#dots)" opacity="0.55"/>',
        f'<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="20" fill="none" stroke="{LINE}"/>',
    ]


def t(x, y, s, size=16, fill=TEXT, weight=400, font=SANS, anchor="start", extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" {extra}>{esc(s)}</text>')


def rect(x, y, w, h, fill=CARD, stroke=LINE, rx=12, sw=1, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>'


def title_block(parts, label, title, w):
    parts.append(t(40, 52, label, 13, CYAN, 600, MONO, extra='letter-spacing="2"'))
    parts.append(t(40, 86, title, 28, TEXT, 700))


def save(name, parts):
    parts.append("</svg>")
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write("\n".join(parts))


# ---- 1. hero -------------------------------------------------------------
def hero():
    W, H = 1200, 380
    p = svg_open(W, H)
    # soft glow
    p.insert(5, f'<radialGradient id="glow" cx="85%" cy="10%" r="60%"><stop offset="0" stop-color="{CYAN}" stop-opacity="0.18"/>'
                f'<stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>')
    p.append(f'<rect x="0" y="0" width="{W}" height="{H}" rx="20" fill="url(#glow)"/>')
    p.append(t(56, 70, "DATA ENGINEERING PORTFOLIO  ·  PROJECT 1", 14, CYAN, 600, MONO, extra='letter-spacing="2"'))
    p.append(t(56, 128, "Olist Data Pipeline", 52, TEXT, 800))
    p.append(t(56, 168, "An end-to-end medallion pipeline on PostgreSQL and dbt that answers one question:", 18, MUTED))
    p.append(t(56, 202, "Which orders, sellers, and regions are late most often?", 24, GOLD, 700))

    # pipeline chips
    chips = [
        ("SOURCE", "9 CSV files", "Kaggle · Olist", CYAN),
        ("BRONZE", "Raw tables", "Python · pandas", BRONZE),
        ("SILVER", "Clean models", "dbt", SILVER),
        ("GOLD", "Star schema", "dbt", GOLD),
        ("INSIGHT", "6.8% late", "by seller & region", GREEN),
    ]
    x, y, cw, ch, gap = 56, 252, 190, 82, 32
    for i, (lab, main, sub, col) in enumerate(chips):
        cx = x + i * (cw + gap)
        p.append(rect(cx, y, cw, ch, CARD, LINE, 14))
        p.append(f'<rect x="{cx}" y="{y}" width="5" height="{ch}" rx="2.5" fill="{col}"/>')
        p.append(t(cx + 20, y + 26, lab, 11, col, 700, MONO, extra='letter-spacing="1.5"'))
        p.append(t(cx + 20, y + 51, main, 19, TEXT, 700))
        p.append(t(cx + 20, y + 71, sub, 13, MUTED))
        if i < len(chips) - 1:
            ax = cx + cw + 4
            p.append(f'<line x1="{ax}" y1="{y+ch/2}" x2="{ax+gap-8}" y2="{y+ch/2}" stroke="{CYAN}" stroke-width="2" marker-end="url(#arr)"/>')

    # stat strip (top right)
    stats = [("99,441", "orders"), ("17", "dbt models"), ("88", "data tests"), ("105", "checks passed")]
    sx = 676
    for i, (n, l) in enumerate(stats):
        bx = sx + i * 130
        p.append(t(bx, 120, n, 26, TEXT, 800))
        p.append(t(bx, 142, l, 12, MUTED, 500))
    save("hero.svg", p)


# ---- 2. architecture -----------------------------------------------------
def architecture():
    W, H = 1200, 620
    p = svg_open(W, H)
    title_block(p, "ARCHITECTURE", "From raw CSV to business-ready tables", W)

    cols = [
        dict(key="SOURCE", col=CYAN, w=180, title="Olist dataset", tool="Kaggle · kagglehub",
             lines=["9 CSV files", "public dataset", "no API token", "saved to data/raw/"]),
        dict(key="BRONZE", col=BRONZE, w=215, title="Raw, as-is", tool="Python · pandas · SQLAlchemy",
             lines=["schema bronze", "9 tables, all text", "+ _source_file", "+ _ingested_at (UTC)",
                    "full refresh", "50,000-row chunks", "fail-fast on error"]),
        dict(key="SILVER", col=SILVER, w=215, title="Cleaned, typed", tool="dbt",
             lines=["schema silver", "9 staging models", "1:1 with Bronze", "trim · cast · dedupe",
                    "anomalies flagged", "no business logic", "55 data tests"]),
        dict(key="GOLD", col=GOLD, w=215, title="Business-ready", tool="dbt · dbt_utils",
             lines=["schema gold", "star schema", "4 dims · 2 facts", "2 delivery marts",
                    "1 seed (state → region)", "late = after estimate", "33 data tests"]),
        dict(key="CONSUME", col=GREEN, w=175, title="Analysis", tool="SQL",
             lines=["late rate by seller", "late rate by state", "late rate by region"]),
    ]
    gap = (W - 64 - sum(c["w"] for c in cols)) / (len(cols) - 1)
    x = 32.0
    top, hh, body_h = 128, 104, 300
    xs = []
    for i, c in enumerate(cols):
        w = c["w"]
        xs.append((x, w))
        # header
        p.append(rect(x, top, w, hh, CARD, LINE, 14))
        p.append(f'<rect x="{x}" y="{top}" width="{w}" height="6" rx="3" fill="{c["col"]}"/>')
        p.append(t(x + 18, top + 34, c["key"], 12, c["col"], 700, MONO, extra='letter-spacing="2"'))
        p.append(t(x + 18, top + 62, c["title"], 20, TEXT, 700))
        p.append(t(x + 18, top + 86, c["tool"], 13, MUTED))
        # body
        by = top + hh + 14
        p.append(rect(x, by, w, body_h, CARD2, LINE, 14))
        for j, ln in enumerate(c["lines"]):
            ly = by + 34 + j * 40
            p.append(f'<circle cx="{x+20}" cy="{ly-5}" r="3.5" fill="{c["col"]}"/>')
            p.append(t(x + 34, ly, ln, 14, TEXT, 500))
        if i < len(cols) - 1:
            ax1 = x + w + 6
            ax2 = x + w + gap - 6
            ay = top + hh / 2
            p.append(f'<line x1="{ax1}" y1="{ay}" x2="{ax2}" y2="{ay}" stroke="{CYAN}" stroke-width="2.5" marker-end="url(#arr)"/>')
        x += w + gap

    # PostgreSQL band under bronze..gold
    bx1 = xs[1][0]
    bx2 = xs[3][0] + xs[3][1]
    by = top + hh + 14 + body_h + 18
    p.append(rect(bx1, by, bx2 - bx1, 48, "#0F2233", "#1E4A66", 12))
    p.append(t((bx1 + bx2) / 2, by + 30, "PostgreSQL 18   ·   dev → dev_silver / dev_gold   ·   prod → silver / gold",
               13, "#9ED8F5", 600, MONO, "middle"))
    save("architecture.svg", p)


# ---- 3. data lineage -----------------------------------------------------
def lineage():
    W, H = 1400, 750
    p = svg_open(W, H)
    title_block(p, "DATA LINEAGE", "Every table, every dependency", W)

    bh, step = 40, 56
    y0 = 190
    colx = {"bronze": 40, "silver": 400, "gold1": 830, "gold2": 1130}
    colw = {"bronze": 300, "silver": 350, "gold1": 236, "gold2": 230}
    heads = [("bronze", "BRONZE · 9 tables", BRONZE, "loaded by Python, 1:1 with CSV"),
             ("silver", "SILVER · 9 models", SILVER, "dbt staging, 1:1 with Bronze"),
             ("gold1", "GOLD · dims & facts", GOLD, "dbt, + 1 seed"),
             ("gold2", "GOLD · marts", GOLD, "answer the question")]
    for k, label, col, sub in heads:
        p.append(t(colx[k], 130, label, 13, col, 700, MONO, extra='letter-spacing="1.5"'))
        p.append(t(colx[k], 150, sub, 12, MUTED))

    ents = ["customers", "sellers", "products", "product_category_translation", "orders",
            "order_items", "order_payments", "order_reviews", "geolocation"]
    bronze_names = {e: ("product_category_name_translation" if e == "product_category_translation" else f"olist_{e}_dataset") for e in ents}
    pos = {}

    def node(key, col, row_y, label, color, faded=False, sublabel=None):
        x, w = colx[col], colw[col]
        op = ' opacity="0.45"' if faded else ""
        p.append(f'<g{op}>')
        p.append(rect(x, row_y, w, bh, CARD, LINE, 9))
        p.append(f'<rect x="{x}" y="{row_y}" width="4" height="{bh}" rx="2" fill="{color}"/>')
        p.append(t(x + 14, row_y + 25, label, 13, TEXT, 500, MONO))
        if sublabel:
            p.append(t(x + w - 10, row_y + 25, sublabel, 11, MUTED, 500, SANS, "end"))
        p.append("</g>")
        pos[key] = (x, row_y + bh / 2, x + w)

    for i, e in enumerate(ents):
        y = y0 + i * step
        faded = e == "geolocation"
        node("b_" + e, "bronze", y, bronze_names[e], BRONZE, faded)
        node("s_" + e, "silver", y, f"stg_olist__{e}", SILVER, faded)

    g1 = [("seed_state_region", 0, "seed"), ("dim_customers", 1, None), ("dim_sellers", 2, None),
          ("dim_products", 3, None), ("dim_date", 4, "date spine"), ("fct_orders", 5.5, None),
          ("fct_order_items", 7, None)]
    for name, r, sub in g1:
        node(name, "gold1", y0 + r * step, name, GOLD, sublabel=sub)
    node("mart_delivery_by_region", "gold2", y0 + 2.75 * step, "mart_delivery_by_region", GREEN)
    node("mart_delivery_by_seller", "gold2", y0 + 6.25 * step, "mart_delivery_by_seller", GREEN)

    def edge(a, b, color=CYAN, op=0.75, faded=False):
        x1, y1 = pos[a][2], pos[a][1]
        x2, y2 = pos[b][0], pos[b][1]
        dx = (x2 - x1) * 0.5
        o = 0.25 if faded else op
        p.insert(len(p) - 0, "")  # keep order simple
        p.append(f'<path d="M{x1},{y1} C{x1+dx},{y1} {x2-dx},{y2} {x2-6},{y2}" fill="none" stroke="{color}" '
                 f'stroke-width="1.6" opacity="{o}" marker-end="url(#arr)"/>')

    for e in ents:
        edge("b_" + e, "s_" + e, faded=(e == "geolocation"))
    deps = [("s_customers", "dim_customers"), ("s_sellers", "dim_sellers"),
            ("s_products", "dim_products"), ("s_product_category_translation", "dim_products"),
            ("s_orders", "fct_orders"), ("s_order_items", "fct_orders"), ("s_order_payments", "fct_orders"),
            ("s_order_reviews", "fct_orders"), ("s_order_items", "fct_order_items"), ("s_orders", "fct_order_items"),
            ("dim_customers", "mart_delivery_by_region"), ("fct_orders", "mart_delivery_by_region"),
            ("dim_sellers", "mart_delivery_by_seller"), ("fct_order_items", "mart_delivery_by_seller")]
    for a, b in deps:
        edge(a, b)
    # seed -> dims (vertical, inside the same column: route on the left side)
    sx, sy, _ = pos["seed_state_region"]
    for target in ["dim_customers", "dim_sellers"]:
        tx, ty, _ = pos[target]
        p.append(f'<path d="M{sx},{sy} C{sx-34},{sy} {tx-34},{ty} {tx-6},{ty}" fill="none" stroke="{GOLD}" '
                 f'stroke-width="1.6" opacity="0.8" marker-end="url(#arr)"/>')
    # fct_orders -> fct_order_items (same column)
    fx, fy, fr = pos["fct_orders"]
    ix, iy, ir = pos["fct_order_items"]
    p.append(f'<path d="M{fr},{fy} C{fr+40},{fy} {ir+40},{iy} {ir+6},{iy}" fill="none" stroke="{GOLD}" '
             f'stroke-width="1.6" opacity="0.8" marker-end="url(#arr)"/>')

    # legend
    ly = H - 34
    p.append(f'<rect x="40" y="{ly-12}" width="14" height="14" rx="3" fill="{CARD}" stroke="{LINE}" opacity="0.45"/>')
    p.append(t(62, ly, "stg_olist__geolocation is cleaned in Silver but not used by Gold", 12, MUTED))
    p.append(t(W - 40, ly, "Generated from the ref() / source() calls in the dbt models", 12, DIM, 400, SANS, "end"))
    save("data-lineage.svg", p)


# ---- 4. star schema ------------------------------------------------------
def star_schema():
    W, H = 1280, 760
    p = svg_open(W, H)
    title_block(p, "GOLD DATA MODEL", "Star schema: two facts, four dimensions", W)

    rowh = 27
    boxes = {}

    def table(key, x, y, w, name, grain, rows, cols, color):
        h = 58 + rowh * len(cols) + 34
        p.append(rect(x, y, w, h, CARD, LINE, 12))
        p.append(f'<rect x="{x}" y="{y}" width="{w}" height="50" rx="12" fill="{CARD2}"/>')
        p.append(f'<rect x="{x}" y="{y+44}" width="{w}" height="6" fill="{CARD2}"/>')
        p.append(f'<rect x="{x}" y="{y}" width="{w}" height="5" rx="2.5" fill="{color}"/>')
        p.append(t(x + 16, y + 32, name, 15, TEXT, 700, MONO))
        p.append(f'<line x1="{x}" y1="{y+50}" x2="{x+w}" y2="{y+50}" stroke="{LINE}"/>')
        cy = {}
        for i, (cname, tag) in enumerate(cols):
            ry = y + 58 + i * rowh + 16
            if tag:
                tc = GOLD if tag.startswith("PK") else CYAN
                bw = 26 if len(tag) <= 2 else 50
                p.append(rect(x + 14, ry - 13, bw, 18, "none", tc, 4))
                p.append(t(x + 14 + bw / 2, ry, tag, 10, tc, 700, MONO, "middle"))
            p.append(t(x + 72, ry, cname, 13, TEXT if tag else MUTED, 500, MONO))
            cy[cname] = ry - 4
        p.append(f'<line x1="{x}" y1="{y+h-30}" x2="{x+w}" y2="{y+h-30}" stroke="{LINE}"/>')
        p.append(t(x + 16, y + h - 11, f"1 row per {grain}", 11, MUTED))
        p.append(t(x + w - 14, y + h - 11, rows, 11, MUTED, 600, MONO, "end"))
        boxes[key] = dict(x=x, y=y, w=w, h=h, cy=cy)

    A, B, C, D, w = 32, 352, 672, 992, 256
    table("seed", 512, 108, 256, "seed_state_region", "state", "27 rows",
          [("state_code", "PK"), ("region", "")], SILVER)
    table("cust", A, 290, w, "dim_customers", "customer", "99,441 rows",
          [("customer_id", "PK"), ("customer_unique_id", ""), ("customer_city", ""),
           ("customer_state", "FK"), ("customer_region", "")], GOLD)
    table("date", A, 550, w, "dim_date", "day", "1,096 rows",
          [("date_day", "PK"), ("tahun", ""), ("bulan", "")], GOLD)
    table("ord", B, 290, w, "fct_orders", "order", "99,441 rows",
          [("order_id", "PK"), ("customer_id", "FK"), ("purchase_date", "FK"), ("order_status", ""),
           ("delay_days", ""), ("is_late", ""), ("has_timestamp_anomaly", ""), ("total_payment", ""),
           ("review_score", "")], VIOLET)
    table("item", C, 290, w, "fct_order_items", "order item", "112,650 rows",
          [("order_id", "PK·FK"), ("order_item_id", "PK"), ("seller_id", "FK"), ("product_id", "FK"),
           ("price", ""), ("freight_value", ""), ("is_late", ""), ("is_late_handover", "")], VIOLET)
    table("sell", D, 290, w, "dim_sellers", "seller", "3,095 rows",
          [("seller_id", "PK"), ("seller_city", ""), ("seller_state", "FK"), ("seller_region", "")], GOLD)
    table("prod", D, 520, w, "dim_products", "product", "32,951 rows",
          [("product_id", "PK"), ("category", ""), ("product_weight_g", "")], GOLD)

    def link(a, acol, b, bcol, side_a="r", side_b="l", color=CYAN):
        A_, B_ = boxes[a], boxes[b]
        x1 = A_["x"] + (A_["w"] if side_a == "r" else 0)
        x2 = B_["x"] + (B_["w"] if side_b == "r" else 0)
        y1, y2 = A_["cy"][acol], B_["cy"][bcol]
        mx = (x1 + x2) / 2
        p.append(f'<path d="M{x1},{y1} C{mx},{y1} {mx},{y2} {x2},{y2}" fill="none" stroke="{color}" stroke-width="1.8" opacity="0.85"/>')
        # crow's foot marks: "1" at a, "many" at b
        da = 1 if side_a == "r" else -1
        p.append(f'<line x1="{x1+da*8}" y1="{y1-6}" x2="{x1+da*8}" y2="{y1+6}" stroke="{color}" stroke-width="1.8"/>')
        db = -1 if side_b == "l" else 1
        bx = x2 + db * 10
        p.append(f'<path d="M{bx},{y2} L{x2},{y2-7} M{bx},{y2} L{x2},{y2+7}" stroke="{color}" stroke-width="1.8" fill="none"/>')

    link("cust", "customer_id", "ord", "customer_id")
    link("ord", "order_id", "item", "order_id")
    link("sell", "seller_id", "item", "seller_id", "l", "r")
    link("prod", "product_id", "item", "product_id", "l", "r")
    # dim_date -> fct_orders.purchase_date
    link("date", "date_day", "ord", "purchase_date")
    # seed -> customers / sellers: orthogonal route above the facts, into the top of each dim
    s = boxes["seed"]
    sy = s["cy"]["state_code"]
    for tgt, side in [("cust", "l"), ("sell", "r")]:
        b = boxes[tgt]
        x1 = s["x"] if side == "l" else s["x"] + s["w"]
        cx = b["x"] + b["w"] / 2
        ty = b["y"] - 10
        d = -1 if side == "l" else 1
        p.append(f'<path d="M{x1},{sy} L{cx - d*14},{sy} Q{cx},{sy} {cx},{sy+14} L{cx},{ty}" fill="none" '
                 f'stroke="{SILVER}" stroke-width="1.6" stroke-dasharray="5 4" opacity="0.85"/>')
        p.append(f'<path d="M{cx-6},{ty-8} L{cx},{ty} L{cx+6},{ty-8}" fill="none" stroke="{SILVER}" stroke-width="1.6"/>')
    p.append(t(372, 236, "state_code → customer_state", 11, MUTED, 500, MONO, "middle"))
    p.append(t(908, 236, "state_code → seller_state", 11, MUTED, 500, MONO, "middle"))

    # marts band
    my = 680
    p.append(rect(352, my, 576, 56, "#14201A", "#1F5C45", 12))
    p.append(t(372, my + 24, "mart_delivery_by_region", 13, GREEN, 700, MONO))
    p.append(t(372, my + 44, "fct_orders + dim_customers  ·  27 rows", 12, MUTED))
    p.append(t(652, my + 24, "mart_delivery_by_seller", 13, GREEN, 700, MONO))
    p.append(t(652, my + 44, "fct_order_items + dim_sellers  ·  3,095 rows", 12, MUTED))

    # legend
    p.append(t(W - 32, 60, "PK primary key  ·  FK foreign key  ·  key columns only", 12, MUTED, 400, SANS, "end"))
    save("star-schema.svg", p)


# ---- 5. findings ---------------------------------------------------------
def findings():
    W, H = 1200, 560
    p = svg_open(W, H)
    title_block(p, "RESULTS", "Where deliveries arrive late", W)

    # KPI card
    x, y, w, h = 32, 120, 330, 400
    p.append(rect(x, y, w, h, CARD, LINE, 16))
    p.append(t(x + 28, y + 44, "OVERALL LATE RATE", 12, CYAN, 700, MONO, extra='letter-spacing="1.5"'))
    p.append(t(x + 28, y + 140, "6.8%", 84, TEXT, 800))
    p.append(t(x + 28, y + 178, "of evaluable orders arrived", 15, MUTED))
    p.append(t(x + 28, y + 198, "after the estimated date", 15, MUTED))
    # bar
    bw = w - 56
    p.append(rect(x + 28, y + 226, bw, 12, "#1A2640", "none", 6))
    p.append(rect(x + 28, y + 226, bw * 0.068, 12, RED, "none", 6))
    rows = [("6,535", "late orders"), ("96,476", "evaluable (has delivery date)"), ("99,441", "orders in total")]
    for i, (n, l) in enumerate(rows):
        ry = y + 284 + i * 34
        p.append(t(x + 28, ry, n, 17, TEXT, 700, MONO))
        p.append(t(x + 118, ry, l, 14, MUTED))

    def bars(x, y, w, h, head, sub, items, maxv=0.36):
        p.append(rect(x, y, w, h, CARD, LINE, 16))
        p.append(t(x + 28, y + 44, head, 12, CYAN, 700, MONO, extra='letter-spacing="1.5"'))
        p.append(t(x + 28, y + 66, sub, 13, MUTED))
        bx, bwid = x + 28, w - 56
        avg_x = bx + bwid * (0.068 / maxv)
        for i, (lab, meta, v, frac) in enumerate(items):
            ry = y + 112 + i * 92
            p.append(t(bx, ry, lab, 16, TEXT, 700, MONO))
            p.append(t(bx, ry + 20, meta, 12, MUTED))
            p.append(rect(bx, ry + 34, bwid, 14, "#1A2640", "none", 7))
            p.append(rect(bx, ry + 34, bwid * (v / maxv), 14, GOLD if i == 0 else "#C99A3A", "none", 7))
            p.append(t(bx + bwid, ry, f"{v*100:.1f}%", 17, TEXT, 800, SANS, "end"))
            p.append(f'<line x1="{avg_x}" y1="{ry+29}" x2="{avg_x}" y2="{ry+53}" stroke="{RED}" stroke-width="2.5" stroke-linecap="round"/>')
            p.append(t(bx + bwid, ry + 20, frac, 12, MUTED, 500, MONO, "end"))
        # average marker
        p.append(f'<line x1="{bx}" y1="{y+h-30}" x2="{bx}" y2="{y+h-16}" stroke="{RED}" stroke-width="2.5" stroke-linecap="round"/>')
        p.append(t(bx + 10, y + h - 18, "red mark = overall late rate (6.8%)", 12, MUTED))

    bars(382, 120, 392, 400, "TOP STATES", "by customer state · all three in Nordeste",
         [("AL · Alagoas", "Nordeste · 413 orders", 0.214, "85 / 397"),
          ("MA · Maranhão", "Nordeste · 747 orders", 0.174, "125 / 717"),
          ("SE · Sergipe", "Nordeste · 350 orders", 0.152, "51 / 335")])
    bars(794, 120, 374, 400, "TOP SELLERS", "min. 30 evaluable orders",
         [("ede0c036…", "Ribeirao Preto, SP · 46 orders", 0.326, "14 / 43"),
          ("ad781527…", "Sao Jose do Rio Preto, SP · 44 orders", 0.316, "12 / 38"),
          ("54965bbe…", "Foz do Iguacu, PR · 78 orders", 0.301, "22 / 73")])
    save("findings.svg", p)


# ---- 6. data quality -----------------------------------------------------
def quality():
    W, H = 1200, 430
    p = svg_open(W, H)
    title_block(p, "DATA QUALITY", "Tested at every layer", W)
    cols = [
        ("BRONZE", BRONZE, "row-count reconciliation", [
            ("9 / 9", "tables match their CSV row counts"),
            ("1:1", "re-run stays at 99,441 orders (idempotent)"),
            ("6", "pytest unit tests pass")]),
        ("SILVER", SILVER, "55 dbt tests · 54 pass · 1 warn", [
            ("261,831", "exact duplicates removed (geolocation)"),
            ("1,382", "orders flagged for odd timestamps"),
            ("13", "products without category translation (warn, accepted)")]),
        ("GOLD", GOLD, "33 dbt tests · all pass", [
            ("=", "row counts match Silver"),
            ("=", "money totals match Silver"),
            ("> 0", "late = delay_days > 0, tested")]),
    ]
    x, w, gap = 32, 364, 22
    for i, (k, col, sub, items) in enumerate(cols):
        cx = x + i * (w + gap)
        p.append(rect(cx, 118, w, 236, CARD, LINE, 16))
        p.append(f'<rect x="{cx}" y="118" width="{w}" height="5" rx="2.5" fill="{col}"/>')
        p.append(t(cx + 24, 154, k, 13, col, 700, MONO, extra='letter-spacing="2"'))
        p.append(t(cx + 24, 176, sub, 13, MUTED))
        for j, (n, l) in enumerate(items):
            ry = 222 + j * 46
            p.append(t(cx + 24, ry, n, 18, TEXT, 800, MONO))
            # wrap long labels
            words, line, lines = l.split(), "", []
            for wd in words:
                if len(line) + len(wd) + 1 > 30:
                    lines.append(line)
                    line = wd
                else:
                    line = (line + " " + wd).strip()
            lines.append(line)
            for k2, ln in enumerate(lines):
                p.append(t(cx + 118, ry - 2 + k2 * 17 - (8 if len(lines) > 1 else 0), ln, 13, MUTED))
    # build bar
    p.append(rect(32, 372, W - 64, 40, "#0F2233", "#1E4A66", 12))
    p.append(t(W / 2, 398, "dbt build (Silver + Gold, 106 nodes):  PASS 105  ·  WARN 1  ·  ERROR 0  ·  ~25 s",
               14, "#9ED8F5", 600, MONO, "middle"))
    save("data-quality.svg", p)


# ---- story images ---------------------------------------------------------
def stakes():
    W, H = 1200, 560
    p = svg_open(W, H)
    title_block(p, "WHY IT MATTERS", "Promised in 24 days, delivered in 12, yet late orders lose stars", W)
    # left: promise vs reality
    x, y, w, h = 32, 120, 360, 410
    p.append(rect(x, y, w, h, CARD, LINE, 16))
    p.append(t(x + 28, y + 44, "PROMISE VS REALITY", 12, CYAN, 700, MONO, extra='letter-spacing="1.5"'))
    rows = [("24.4", "days promised on average", SILVER, 24.4), ("12.5", "days it actually took", GREEN, 12.5)]
    for i, (n, l, col, v) in enumerate(rows):
        ry = y + 100 + i * 92
        p.append(t(x + 28, ry, n, 40, TEXT, 800))
        p.append(t(x + 130, ry - 6, l, 14, MUTED))
        p.append(rect(x + 28, ry + 16, w - 56, 10, "#1A2640", "none", 5))
        p.append(rect(x + 28, ry + 16, (w - 56) * v / 26, 10, col, "none", 5))
    p.append(f'<line x1="{x+28}" y1="{y+300}" x2="{x+w-28}" y2="{y+300}" stroke="{LINE}"/>')
    p.append(t(x + 28, y + 344, "91.9%", 30, TEXT, 800))
    p.append(t(x + 140, y + 338, "of orders arrive early", 14, MUTED))
    p.append(t(x + 28, y + 384, "Median delivery: 10 days · 96,476 orders", 13, DIM))

    # right: review by delay bucket
    x, y, w, h = 412, 120, 756, 410
    p.append(rect(x, y, w, h, CARD, LINE, 16))
    p.append(t(x + 28, y + 44, "AVERAGE REVIEW BY ARRIVAL", 12, CYAN, 700, MONO, extra='letter-spacing="1.5"'))
    p.append(t(x + 28, y + 66, "1–5 stars · share of 1–2 star reviews in brackets", 13, MUTED))
    data = [("8+ days early", 4.32, 9.0, 71308), ("1–7 days early", 4.20, 10.2, 17341),
            ("on the day", 4.03, 12.4, 1292), ("1–3 days late", 3.29, 32.1, 1870),
            ("4–7 days late", 2.10, 67.6, 1802), ("8+ days late", 1.70, 79.3, 2863)]
    base_y = y + h - 64
    top_y = y + 110
    n = len(data)
    slot = (w - 56) / n
    bw = 58
    for i, (lab, avg, low, cnt) in enumerate(data):
        cx = x + 28 + slot * i + slot / 2
        bh = (base_y - top_y) * avg / 5
        late = i >= 3
        col = RED if late else "#5B8DB8"
        p.append(f'<rect x="{cx-bw/2}" y="{base_y-bh}" width="{bw}" height="{bh}" rx="4" fill="{col}"/>')
        p.append(f'<rect x="{cx-bw/2}" y="{base_y-6}" width="{bw}" height="6" fill="{col}"/>')
        p.append(t(cx, base_y - bh - 30, f"{avg:.2f}", 18, TEXT, 800, SANS, "middle"))
        p.append(t(cx, base_y - bh - 12, f"({low:.0f}% low)", 11, MUTED, 500, SANS, "middle"))
        p.append(t(cx, base_y + 22, lab, 12, TEXT if late else MUTED, 600, SANS, "middle"))
        p.append(t(cx, base_y + 40, f"{cnt:,} orders", 11, DIM, 500, SANS, "middle"))
    p.append(f'<line x1="{x+28}" y1="{base_y}" x2="{x+w-28}" y2="{base_y}" stroke="{LINE}"/>')
    save("stakes.svg", p)


def where():  # replaces the old findings image
    W, H = 1200, 600
    p = svg_open(W, H)
    title_block(p, "WHERE", "The Nordeste is late twice as often as the Sul", W)
    # regions
    x, y, w, h = 32, 120, 560, 450
    p.append(rect(x, y, w, h, CARD, LINE, 16))
    p.append(t(x + 28, y + 44, "LATE RATE BY REGION", 12, CYAN, 700, MONO, extra='letter-spacing="1.5"'))
    p.append(t(x + 28, y + 66, "late / evaluable orders, by customer region", 13, MUTED))
    regs = [("Nordeste", 12.7, "1,150 / 9,044", 9), ("Norte", 8.6, "154 / 1,796", 7),
            ("Centro-Oeste", 6.5, "367 / 5,624", 4), ("Sudeste", 6.1, "4,049 / 66,198", 4),
            ("Sul", 5.9, "815 / 13,814", 3)]
    bx, bwid, maxv = x + 28, w - 56, 14.0
    for i, (r, v, frac, ns) in enumerate(regs):
        ry = y + 112 + i * 64
        p.append(t(bx, ry, r, 16, TEXT, 700))
        p.append(t(bx + 130, ry, f"{ns} states", 12, DIM))
        p.append(t(bx + bwid, ry, f"{v:.1f}%", 16, TEXT, 800, SANS, "end"))
        p.append(t(bx + bwid - 62, ry, frac, 12, MUTED, 500, MONO, "end"))
        p.append(rect(bx, ry + 12, bwid, 12, "#1A2640", "none", 6))
        p.append(rect(bx, ry + 12, bwid * v / maxv, 12, GOLD if i == 0 else "#8C7640", "none", 6))
        ax = bx + bwid * 6.8 / maxv
        p.append(f'<line x1="{ax}" y1="{ry+8}" x2="{ax}" y2="{ry+28}" stroke="{RED}" stroke-width="2.5" stroke-linecap="round"/>')
    p.append(f'<line x1="{bx}" y1="{y+h-30}" x2="{bx}" y2="{y+h-16}" stroke="{RED}" stroke-width="2.5" stroke-linecap="round"/>')
    p.append(t(bx + 10, y + h - 18, "red mark = national late rate (6.8%)", 12, MUTED))

    # rate vs volume
    x, y, w, h = 612, 120, 556, 450
    p.append(rect(x, y, w, h, CARD, LINE, 16))
    p.append(t(x + 28, y + 44, "HIGHEST RATE ≠ MOST LATE ORDERS", 12, CYAN, 700, MONO, extra='letter-spacing="1.5"'))
    p.append(t(x + 28, y + 66, "three states, three different stories", 13, MUTED))
    cards = [("AL", "Alagoas · Nordeste", "21.4%", "85 late of 397", "#1 by rate", "the highest rate, but small volume"),
             ("RJ", "Rio de Janeiro · Sudeste", "12.1%", "1,495 late of 12,353", "#8 by rate · #2 by count", "a high rate and a high volume at once"),
             ("SP", "São Paulo · Sudeste", "4.5%", "1,820 late of 40,495", "#22 by rate · #1 by count", "the most late orders, at a low rate")]
    for i, (code, name, pct, frac, rk, note) in enumerate(cards):
        cy = y + 96 + i * 112
        p.append(rect(x + 20, cy, w - 40, 96, CARD2, LINE, 12))
        p.append(t(x + 40, cy + 40, code, 28, GOLD, 800, MONO))
        p.append(t(x + 104, cy + 30, name, 14, TEXT, 700))
        p.append(t(x + 104, cy + 52, frac, 12, MUTED, 500, MONO))
        p.append(t(x + 104, cy + 76, note, 12, DIM))
        p.append(t(x + w - 40, cy + 40, pct, 26, TEXT, 800, SANS, "end"))
        p.append(t(x + w - 40, cy + 62, rk, 11, MUTED, 600, SANS, "end"))
    save("findings.svg", p)


def when():
    W, H = 1200, 470
    p = svg_open(W, H)
    title_block(p, "WHEN", "Late deliveries come in waves", W)
    months = ["2017-01","2017-02","2017-03","2017-04","2017-05","2017-06","2017-07","2017-08","2017-09","2017-10",
              "2017-11","2017-12","2018-01","2018-02","2018-03","2018-04","2018-05","2018-06","2018-07","2018-08"]
    vals = [2.9,3.0,4.6,6.6,3.0,3.0,2.8,2.9,4.4,4.2,12.4,7.5,5.7,14.1,19.0,4.5,6.6,1.2,3.4,6.2]
    x0, x1, y0, y1 = 96, 1150, 140, 380
    maxv = 20
    def X(i): return x0 + (x1 - x0) * i / (len(vals) - 1)
    def Y(v): return y1 - (y1 - y0) * v / maxv
    for g in [0, 5, 10, 15, 20]:
        p.append(f'<line x1="{x0}" y1="{Y(g)}" x2="{x1}" y2="{Y(g)}" stroke="{LINE}" stroke-width="1"/>')
        p.append(t(x0 - 12, Y(g) + 4, f"{g}%", 12, DIM, 500, SANS, "end"))
    p.append(f'<line x1="{x0}" y1="{Y(6.8)}" x2="{x1}" y2="{Y(6.8)}" stroke="{RED}" stroke-width="1.5" stroke-dasharray="5 5"/>')
    p.append(t(x1, Y(6.8) - 8, "overall 6.8%", 12, RED, 600, SANS, "end"))
    pts = " ".join(f"{X(i)},{Y(v)}" for i, v in enumerate(vals))
    area = f"{X(0)},{Y(0)} " + pts + f" {X(len(vals)-1)},{Y(0)}"
    p.append(f'<polygon points="{area}" fill="{GOLD}" opacity="0.10"/>')
    p.append(f'<polyline points="{pts}" fill="none" stroke="{GOLD}" stroke-width="2.5" stroke-linejoin="round"/>')
    for i, v in enumerate(vals):
        p.append(f'<circle cx="{X(i)}" cy="{Y(v)}" r="4.5" fill="{GOLD}" stroke="{BG}" stroke-width="2"/>')
    for i, lab, dx, anc in [(10, "Nov 2017 · 12.4%", 0, "middle"), (13, "Feb 2018 · 14.1%", -14, "end"), (14, "Mar 2018 · 19.0%", 0, "middle")]:
        p.append(t(X(i) + dx, Y(vals[i]) - 14, lab, 13, TEXT, 700, SANS, anc))
    for i, m in enumerate(months):
        if i % 2 == 0 or i == len(months) - 1:
            y_, mo = m.split("-")
            lab = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"][int(mo)-1] + " " + y_[2:]
            p.append(t(X(i), y1 + 24, lab, 12, MUTED, 500, SANS, "middle"))
    p.append(t(x0, H - 24, "Late rate by purchase month. Months with fewer than 100 evaluable orders (and Oct 2016, 0.7%) are left out.", 12, DIM))
    save("when.svg", p)


def who():
    W, H = 1200, 600
    p = svg_open(W, H)
    title_block(p, "WHO", "Seller or carrier? Most late orders left the seller on time", W)
    # left: handover split
    x, y, w, h = 32, 120, 520, 450
    p.append(rect(x, y, w, h, CARD, LINE, 16))
    p.append(t(x + 28, y + 44, "LATE RATE BY HANDOVER", 12, CYAN, 700, MONO, extra='letter-spacing="1.5"'))
    p.append(t(x + 28, y + 66, "did the seller hand the parcel to the carrier on time?", 13, MUTED))
    rows = [("Handed over late", 20.8, "1,814 late of 8,725", RED), ("Handed over on time", 5.4, "4,720 late of 87,750", "#5B8DB8")]
    for i, (lab, v, frac, col) in enumerate(rows):
        ry = y + 120 + i * 84
        p.append(t(x + 28, ry, lab, 16, TEXT, 700))
        p.append(t(x + w - 28, ry, f"{v:.1f}% late", 16, TEXT, 800, SANS, "end"))
        p.append(rect(x + 28, ry + 14, w - 56, 14, "#1A2640", "none", 7))
        p.append(rect(x + 28, ry + 14, (w - 56) * v / 24, 14, col, "none", 7))
        p.append(t(x + 28, ry + 50, frac, 12, MUTED, 500, MONO))
    # stacked share of all late orders
    sy = y + 330
    p.append(t(x + 28, sy - 14, "But of all 6,534 late orders:", 14, TEXT, 600))
    tw = w - 56
    p.append(rect(x + 28, sy, tw * 0.278 - 1, 26, RED, "none", 5))
    p.append(rect(x + 28 + tw * 0.278 + 1, sy, tw * 0.722 - 1, 26, "#5B8DB8", "none", 5))
    p.append(t(x + 28 + tw * 0.139, sy + 18, "27.8%", 13, BG, 800, SANS, "middle"))
    p.append(t(x + 28 + tw * 0.278 + tw * 0.361, sy + 18, "72.2% were handed over on time", 13, BG, 800, SANS, "middle"))
    p.append(t(x + 28, sy + 56, "A late handover makes a late delivery ~4x likelier,", 13, MUTED))
    p.append(t(x + 28, sy + 74, "yet most delays build up after the handover.", 13, MUTED))

    # right: top sellers
    x, y, w, h = 572, 120, 596, 450
    p.append(rect(x, y, w, h, CARD, LINE, 16))
    p.append(t(x + 28, y + 44, "TOP 10 SELLERS BY LATE RATE", 12, CYAN, 700, MONO, extra='letter-spacing="1.5"'))
    p.append(t(x + 28, y + 66, "min. 30 evaluable orders · late handover vs 9.0% for all sellers", 13, MUTED))
    sellers = [("ede0c036…", "Ribeirao Preto, SP", 32.6, 17.8), ("ad781527…", "Sao Jose do Rio Preto, SP", 31.6, 46.2),
               ("54965bbe…", "Foz do Iguacu, PR", 30.1, 53.9), ("2a1348e9…", "Belo Horizonte, MG", 27.1, 40.0),
               ("835f0f78…", "Sao Paulo, SP", 26.2, 73.8), ("beadbee3…", "Guarulhos, SP", 23.4, 28.1),
               ("a49928bc…", "Sao Paulo, SP", 21.9, 55.1), ("ef990a83…", "Joinville, SC", 20.9, 0.0),
               ("712e6ed8…", "Videira, SC", 20.8, 19.0), ("6ec1a01e…", "Santos, SP", 20.0, 3.2)]
    hy = y + 96
    p.append(t(x + 28, hy, "seller", 11, DIM, 600, MONO))
    p.append(t(x + 352, hy, "late", 11, DIM, 600, MONO, "end"))
    p.append(t(x + 380, hy, "late handover", 11, DIM, 600, MONO))
    for i, (sid, city, lr, hr) in enumerate(sellers):
        ry = hy + 30 + i * 31
        p.append(t(x + 28, ry, sid, 13, TEXT, 600, MONO))
        p.append(t(x + 132, ry, city, 12, MUTED))
        p.append(t(x + 352, ry, f"{lr:.1f}%", 13, TEXT, 700, SANS, "end"))
        bx, bwid = x + 380, 150
        p.append(rect(bx, ry - 10, bwid, 10, "#1A2640", "none", 5))
        col = RED if hr > 9.0 else "#5B8DB8"
        if hr > 0:
            p.append(rect(bx, ry - 10, bwid * hr / 80, 10, col, "none", 5))
        p.append(t(x + w - 24, ry, f"{hr:.1f}%", 12, TEXT, 600, SANS, "end"))
        ax = bx + bwid * 9.0 / 80
        p.append(f'<line x1="{ax}" y1="{ry-14}" x2="{ax}" y2="{ry+4}" stroke="{TEXT}" stroke-width="1.5" opacity="0.6"/>')
    p.append(t(x + 28, y + h - 10, "red = above the 9.0% all-seller rate · white tick = 9.0%", 12, MUTED))
    save("who.svg", p)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    hero(); architecture(); lineage(); star_schema(); quality(); stakes(); where(); when(); who()
    print("ok")
