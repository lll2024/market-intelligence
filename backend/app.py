from flask import Flask, jsonify, request
import psycopg2
import psycopg2.extras

app = Flask(__name__)

DB_CONFIG = {
    "host": "postgres",
    "port": 5432,
    "user": "pet_scraper",
    "password": "pet_scraper_pass",
    "dbname": "amazon_pet",
}


def get_db():
    return psycopg2.connect(**DB_CONFIG)


def add_cors(resp):
    resp.headers["Access-Control-Allow-Origin"] = "*"
    resp.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return resp


app.after_request(add_cors)


def _short_name(title, max_len=40):
    """Truncate title for display."""
    if not title:
        return ""
    if len(title) <= max_len:
        return title
    return title[:max_len].rsplit(" ", 1)[0] + "..."


@app.route("/api/stats")
def stats():
    db = get_db()
    cur = db.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    cur.execute("""
        SELECT
            COUNT(*) AS product_count,
            SUM(review_count) AS total_reviews,
            ROUND(AVG(rating)::numeric, 1) AS avg_rating,
            ROUND(AVG(bad_rate)::numeric, 0) AS avg_bad_rate,
            MIN(price) AS min_price,
            MAX(price) AS max_price,
            COUNT(*) FILTER (WHERE bad_rate >= 15) AS high_risk_count
        FROM product_snapshots
    """)
    overview = dict(cur.fetchone())

    cur.execute("""
        SELECT category, COUNT(*) AS cnt,
               ROUND(AVG(rating)::numeric, 1) AS avg_rating,
               ROUND(AVG(bad_rate)::numeric, 0) AS avg_bad_rate,
               SUM(review_count) AS total_reviews
        FROM product_snapshots
        GROUP BY category
        ORDER BY cnt DESC
    """)
    categories = cur.fetchall()

    cur.execute("""
        SELECT p.asin, LEFT(p.title, 40) AS short_name, p.category, p.bad_rate,
               COALESCE(n.neg_count, 0) AS neg_review_count
        FROM product_snapshots p
        LEFT JOIN (
            SELECT asin, COUNT(*) AS neg_count
            FROM negative_reviews
            WHERE rating <= 2
            GROUP BY asin
        ) n ON p.asin = n.asin
        ORDER BY p.bad_rate DESC
        LIMIT 10
    """)
    worst_products = cur.fetchall()

    # Latest snapshot date
    cur.execute("SELECT MAX(snapshot_date) AS latest_date FROM product_snapshots")
    latest = cur.fetchone()

    db.close()
    return jsonify({
        "overview": overview,
        "categories": categories,
        "worst_products": worst_products,
        "latest_date": latest["latest_date"].isoformat() if latest and latest["latest_date"] else None,
    })


@app.route("/api/products")
def products():
    db = get_db()
    cur = db.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    cur.execute("""
        SELECT p.asin, p.title, p.category, p.price, p.rating, p.review_count,
               p.listing_rank, p.product_url,
               p.star_5, p.star_4, p.star_3, p.star_2, p.star_1, p.bad_rate,
               COALESCE(n.neg_count, 0) AS neg_review_count
        FROM product_snapshots p
        LEFT JOIN (
            SELECT asin, COUNT(*) AS neg_count
            FROM negative_reviews
            WHERE rating <= 2
            GROUP BY asin
        ) n ON p.asin = n.asin
        ORDER BY p.review_count DESC
    """)
    rows = cur.fetchall()
    db.close()

    # Add computed short_name on the fly
    for r in rows:
        r["short_name"] = _short_name(r["title"])
    return jsonify(rows)


@app.route("/api/products/<asin>")
def product_detail(asin):
    db = get_db()
    cur = db.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    cur.execute("""
        SELECT asin, title, category, price, rating, review_count,
               listing_rank, product_url, product_intro,
               star_5, star_4, star_3, star_2, star_1, bad_rate,
               bsr, first_review_date
        FROM product_snapshots
        WHERE asin = %s
    """, (asin,))
    product = cur.fetchone()

    if not product:
        db.close()
        return jsonify({"error": "not found"}), 404

    product["short_name"] = _short_name(product["title"])

    # Get negative review stats
    cur.execute("""
        SELECT
            COUNT(*) AS total,
            COUNT(*) FILTER (WHERE rating = 1) AS star_1_cnt,
            COUNT(*) FILTER (WHERE rating = 2) AS star_2_cnt,
            COUNT(*) FILTER (WHERE rating = 3) AS star_3_cnt,
            COUNT(*) FILTER (WHERE rating = 4) AS star_4_cnt,
            COUNT(*) FILTER (WHERE rating = 5) AS star_5_cnt,
            MIN(review_date) AS earliest_review,
            MAX(review_date) AS latest_review
        FROM negative_reviews
        WHERE asin = %s
    """, (asin,))
    neg_stats = dict(cur.fetchone() or {})

    # Get latest reviews (all ratings, most recent first, limit 200)
    cur.execute("""
        SELECT id, asin, rating, title, content, review_date, language, country
        FROM negative_reviews
        WHERE asin = %s
        ORDER BY review_date DESC
        LIMIT 200
    """, (asin,))
    product["reviews"] = cur.fetchall()
    product["neg_stats"] = neg_stats

    db.close()
    return jsonify(product)


@app.route("/api/reviews")
def reviews():
    page = request.args.get("page", 1, type=int)
    asin = request.args.get("asin", "")
    rating = request.args.get("rating", type=int)
    rating_max = request.args.get("rating_max", type=int)
    per_page = 20
    offset = (page - 1) * per_page

    db = get_db()
    cur = db.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

    where = []
    params = []
    if asin:
        where.append("asin = %s")
        params.append(asin)
    if rating:
        where.append("rating = %s")
        params.append(rating)
    if rating_max:
        where.append("rating <= %s")
        params.append(rating_max)

    where_clause = "WHERE " + " AND ".join(where) if where else ""

    cur.execute(f"""
        SELECT COUNT(*) AS total FROM negative_reviews {where_clause}
    """, params)
    total = cur.fetchone()["total"]

    cur.execute(f"""
        SELECT asin, rating, title, content, review_date, language, country
        FROM negative_reviews
        {where_clause}
        ORDER BY review_date DESC
        LIMIT {per_page} OFFSET {offset}
    """, params)
    rows = cur.fetchall()

    db.close()
    return jsonify({
        "reviews": rows,
        "total": total,
        "page": page,
        "per_page": per_page,
        "total_pages": max(1, (total + per_page - 1) // per_page),
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

