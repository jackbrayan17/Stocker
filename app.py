import os
import sqlite3
from datetime import datetime, timedelta
from collections import defaultdict

from flask import (
    Flask,
    abort,
    flash,
    g,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

DATABASE = os.path.join(os.path.dirname(__file__), "stocker.db")


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "super-secret-key")

    @app.before_request
    def before_request():
        g.db = get_db()

    @app.teardown_request
    def teardown_request(exception):
        db = getattr(g, "db", None)
        if db is not None:
            db.close()

    register_routes(app)
    with app.app_context():
        init_db()
    return app


def get_db():
    db = getattr(g, "_database", None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db


def init_db():
    db = get_db()
    cursor = db.cursor()
    cursor.executescript(
        """
        CREATE TABLE IF NOT EXISTS restaurants (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            manager_name TEXT,
            institution_name TEXT,
            institution_phone TEXT,
            manager_phone TEXT,
            email TEXT,
            website TEXT,
            address TEXT
        );

        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL,
            restaurant_id INTEGER,
            FOREIGN KEY (restaurant_id) REFERENCES restaurants(id)
        );

        CREATE TABLE IF NOT EXISTS product_templates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            restaurant_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            category TEXT NOT NULL,
            unit TEXT,
            threshold REAL DEFAULT 0,
            UNIQUE(name, restaurant_id, category),
            FOREIGN KEY (restaurant_id) REFERENCES restaurants(id)
        );

        CREATE TABLE IF NOT EXISTS inventory_movements (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            restaurant_id INTEGER NOT NULL,
            product_id INTEGER,
            product_name TEXT NOT NULL,
            movement_type TEXT NOT NULL,
            quantity REAL NOT NULL,
            unit TEXT,
            unit_price REAL,
            total_price REAL,
            customer_name TEXT,
            customer_phone TEXT,
            notes TEXT,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (restaurant_id) REFERENCES restaurants(id),
            FOREIGN KEY (product_id) REFERENCES product_templates(id)
        );
        """
    )

    cursor.execute("SELECT id FROM users WHERE username = ?", ("superadmin",))
    if cursor.fetchone() is None:
        cursor.execute(
            """
            INSERT INTO restaurants (
                name, manager_name, institution_name, institution_phone,
                manager_phone, email, website, address
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                "Pizzeria Bella",
                "Luca Rossi",
                "Pizzeria Bella",
                "+237650123456",
                "+237690123456",
                "contact@pizzeriabella.example",
                "https://pizzeriabella.example",
                "Quartier Bastos, Yaoundé",
            ),
        )
        restaurant_id = cursor.lastrowid

        cursor.execute(
            "INSERT INTO users (username, password_hash, role, restaurant_id) VALUES (?, ?, ?, ?)",
            ("superadmin", generate_password_hash("admin0000"), "admin", None),
        )

        cursor.execute(
            "INSERT INTO users (username, password_hash, role, restaurant_id) VALUES (?, ?, ?, ?)",
            ("pizzeriabella", generate_password_hash("pizzalove"), "restaurant", restaurant_id),
        )

        sample_products = [
            (restaurant_id, "Farine de blé", "incoming", "sacs", 5),
            (restaurant_id, "Mozzarella", "incoming", "kg", 3),
            (restaurant_id, "Sauce tomate", "incoming", "litres", 5),
            (restaurant_id, "Pizza Margherita", "outgoing", "pièce", 0),
            (restaurant_id, "Pizza Pepperoni", "outgoing", "pièce", 0),
        ]
        cursor.executemany(
            "INSERT INTO product_templates (restaurant_id, name, category, unit, threshold) VALUES (?, ?, ?, ?, ?)",
            sample_products,
        )

        now = datetime.utcnow()
        sample_movements = [
            (
                restaurant_id,
                None,
                "Farine de blé",
                "incoming",
                20,
                "sacs",
                18.0,
                360.0,
                None,
                None,
                "Commande hebdomadaire",
                (now - timedelta(days=7)).isoformat(),
            ),
            (
                restaurant_id,
                None,
                "Mozzarella",
                "incoming",
                12,
                "kg",
                9.0,
                108.0,
                None,
                None,
                "Fromagerie locale",
                (now - timedelta(days=6)).isoformat(),
            ),
            (
                restaurant_id,
                None,
                "Pizza Margherita",
                "outgoing",
                45,
                "pièce",
                5.0,
                225.0,
                "Client régulier",
                None,
                "Livraison soir",
                (now - timedelta(days=5)).isoformat(),
            ),
            (
                restaurant_id,
                None,
                "Pizza Pepperoni",
                "outgoing",
                38,
                "pièce",
                6.5,
                247.0,
                "Entreprise Alpha",
                None,
                "Commande événement",
                (now - timedelta(days=2)).isoformat(),
            ),
        ]

        cursor.executemany(
            """
            INSERT INTO inventory_movements (
                restaurant_id, product_id, product_name, movement_type, quantity,
                unit, unit_price, total_price, customer_name, customer_phone,
                notes, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            sample_movements,
        )

        db.commit()


def register_routes(app: Flask):
    def current_user():
        user_id = session.get("user_id")
        if not user_id:
            return None
        cursor = get_db().execute(
            "SELECT u.*, r.name AS restaurant_name FROM users u "
            "LEFT JOIN restaurants r ON u.restaurant_id = r.id WHERE u.id = ?",
            (user_id,),
        )
        return cursor.fetchone()

    @app.context_processor
    def inject_globals():
        return {"current_user": current_user()}

    def require_login(role=None):
        user = current_user()
        if user is None:
            return None
        if role and user["role"] != role:
            abort(403)
        return user

    @app.route("/")
    def index():
        if session.get("user_id"):
            return redirect(url_for("dashboard"))
        return redirect(url_for("login"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            cursor = get_db().execute("SELECT * FROM users WHERE username = ?", (username,))
            user = cursor.fetchone()
            if user and check_password_hash(user["password_hash"], password):
                session["user_id"] = user["id"]
                flash("Bienvenue !", "success")
                return redirect(url_for("dashboard"))
            flash("Identifiants invalides", "error")
        return render_template("login.html")

    @app.route("/logout")
    def logout():
        session.clear()
        flash("Déconnecté", "info")
        return redirect(url_for("login"))

    @app.route("/dashboard")
    def dashboard():
        user = require_login()
        if user is None:
            return redirect(url_for("login"))
        restaurant_id = user["restaurant_id"] if user["role"] == "restaurant" else request.args.get("restaurant_id")
        db = get_db()

        if user["role"] == "admin":
            restaurants = db.execute("SELECT id, name FROM restaurants ORDER BY name").fetchall()
            if not restaurant_id and restaurants:
                restaurant_id = restaurants[0]["id"]
        else:
            restaurants = []

        if not restaurant_id:
            flash("Veuillez sélectionner un restaurant", "warning")
            return render_template("dashboard.html", user=user, restaurants=restaurants, stats={})

        filters = get_period_filters()
        movements = db.execute(
            """
            SELECT * FROM inventory_movements
            WHERE restaurant_id = ? AND created_at BETWEEN ? AND ?
            ORDER BY created_at DESC
            """,
            (restaurant_id, filters["start"], filters["end"]),
        ).fetchall()

        totals = defaultdict(float)
        spent = 0.0
        revenue = 0.0
        for m in movements:
            totals[(m["movement_type"], m["product_name"])] += m["quantity"]
            if m["movement_type"] == "incoming":
                spent += m["total_price"] or 0
            else:
                revenue += m["total_price"] or 0

        top_sellers = [
            {
                "product": product,
                "quantity": qty,
            }
            for (movement_type, product), qty in totals.items()
            if movement_type == "outgoing"
        ]
        top_sellers.sort(key=lambda x: x["quantity"], reverse=True)

        stock_levels = compute_stock_levels(db, restaurant_id)
        threshold_alerts = [item for item in stock_levels if item["threshold"] and item["balance"] <= item["threshold"]]

        stats = {
            "spent": spent,
            "revenue": revenue,
            "profit": revenue - spent,
            "top_sellers": top_sellers[:5],
            "movement_count": len(movements),
            "stock_levels": stock_levels,
            "alerts": threshold_alerts,
            "period_label": filters["label"],
        }

        return render_template(
            "dashboard.html",
            user=user,
            restaurants=restaurants,
            restaurant_id=int(restaurant_id),
            stats=stats,
        )

    def get_period_filters():
        period = request.args.get("period", "daily")
        now = datetime.utcnow()
        if period == "monthly":
            start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
            label = "Ce mois"
        elif period == "yearly":
            start = now.replace(month=1, day=1, hour=0, minute=0, second=0, microsecond=0)
            label = "Cette année"
        else:
            start = now.replace(hour=0, minute=0, second=0, microsecond=0)
            label = "Aujourd'hui"
        end = now
        return {"start": start.isoformat(), "end": end.isoformat(), "label": label, "period": period}

    @app.route("/inventory/<movement_type>")
    def inventory_list(movement_type):
        user = require_login()
        if user is None:
            return redirect(url_for("login"))
        if movement_type not in {"incoming", "outgoing"}:
            abort(404)
        restaurant_id = user["restaurant_id"] if user["role"] == "restaurant" else request.args.get("restaurant_id")
        if user["role"] == "admin" and not restaurant_id:
            flash("Choisissez un restaurant", "warning")
            return redirect(url_for("dashboard"))
        db = get_db()
        cursor = db.execute(
            """
            SELECT m.*, pt.unit AS default_unit FROM inventory_movements m
            LEFT JOIN product_templates pt ON pt.id = m.product_id
            WHERE m.restaurant_id = ? AND m.movement_type = ?
            ORDER BY m.created_at DESC
            """,
            (restaurant_id, movement_type),
        )
        movements = cursor.fetchall()
        templates = db.execute(
            "SELECT * FROM product_templates WHERE restaurant_id = ? AND category = ? ORDER BY name",
            (restaurant_id, movement_type),
        ).fetchall()
        return render_template(
            "inventory_list.html",
            movement_type=movement_type,
            movements=movements,
            templates=templates,
            user=user,
            restaurant_id=int(restaurant_id),
        )

    @app.route("/inventory/<movement_type>/add", methods=["POST"])
    def add_inventory(movement_type):
        user = require_login()
        if user is None:
            return redirect(url_for("login"))
        if movement_type not in {"incoming", "outgoing"}:
            abort(404)
        restaurant_id = (
            user["restaurant_id"]
            if user["role"] == "restaurant"
            else int(request.form.get("restaurant_id"))
        )

        product_id = request.form.get("product_id") or None
        product_name = request.form.get("product_name", "").strip()
        if not product_name and product_id:
            product = get_db().execute(
                "SELECT name FROM product_templates WHERE id = ?", (product_id,)
            ).fetchone()
            product_name = product["name"] if product else ""
        quantity = float(request.form.get("quantity") or 0)
        unit = request.form.get("unit", "")
        unit_price = request.form.get("unit_price")
        total_price = request.form.get("total_price")
        customer_name = request.form.get("customer_name")
        customer_phone = request.form.get("customer_phone")
        notes = request.form.get("notes")
        created_at = request.form.get("created_at") or datetime.utcnow().isoformat()

        if not product_name or quantity <= 0:
            flash("Veuillez fournir un nom de produit et une quantité", "error")
            return redirect(url_for("inventory_list", movement_type=movement_type))

        db = get_db()
        db.execute(
            """
            INSERT INTO inventory_movements (
                restaurant_id, product_id, product_name, movement_type,
                quantity, unit, unit_price, total_price, customer_name,
                customer_phone, notes, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                restaurant_id,
                product_id,
                product_name,
                movement_type,
                quantity,
                unit,
                float(unit_price) if unit_price else None,
                float(total_price) if total_price else None,
                customer_name,
                customer_phone,
                notes,
                created_at,
            ),
        )
        get_db().commit()
        flash("Mouvement enregistré", "success")
        return redirect(url_for("inventory_list", movement_type=movement_type))

    @app.route("/admin/restaurants", methods=["GET", "POST"])
    def manage_restaurants():
        user = require_login(role="admin")
        if user is None:
            return redirect(url_for("login"))
        db = get_db()
        if request.method == "POST":
            data = {
                "name": request.form.get("name"),
                "manager_name": request.form.get("manager_name"),
                "institution_name": request.form.get("institution_name"),
                "institution_phone": request.form.get("institution_phone"),
                "manager_phone": request.form.get("manager_phone"),
                "email": request.form.get("email"),
                "website": request.form.get("website"),
                "address": request.form.get("address"),
            }
            cursor = db.execute(
                """
                INSERT INTO restaurants (
                    name, manager_name, institution_name, institution_phone,
                    manager_phone, email, website, address
                ) VALUES (:name, :manager_name, :institution_name, :institution_phone,
                         :manager_phone, :email, :website, :address)
                """,
                data,
            )
            restaurant_id = cursor.lastrowid
            username = request.form.get("username")
            password = generate_password_hash(request.form.get("password"))
            db.execute(
                "INSERT INTO users (username, password_hash, role, restaurant_id) VALUES (?, ?, ?, ?)",
                (username, password, "restaurant", restaurant_id),
            )
            db.commit()
            flash("Restaurant créé", "success")
        restaurants = db.execute("SELECT * FROM restaurants ORDER BY name").fetchall()
        return render_template("manage_restaurants.html", user=user, restaurants=restaurants)

    @app.route("/admin/products", methods=["GET", "POST"])
    def manage_products():
        user = require_login(role="admin")
        if user is None:
            return redirect(url_for("login"))
        db = get_db()
        restaurants = db.execute("SELECT id, name FROM restaurants ORDER BY name").fetchall()
        selected_id = request.values.get("restaurant_id") or (restaurants[0]["id"] if restaurants else None)
        if request.method == "POST" and selected_id:
            db.execute(
                """
                INSERT INTO product_templates (restaurant_id, name, category, unit, threshold)
                VALUES (?, ?, ?, ?, ?)
                ON CONFLICT(name, restaurant_id, category) DO UPDATE SET unit = excluded.unit, threshold = excluded.threshold
                """,
                (
                    selected_id,
                    request.form.get("name"),
                    request.form.get("category"),
                    request.form.get("unit"),
                    float(request.form.get("threshold") or 0),
                ),
            )
            db.commit()
            flash("Produit enregistré", "success")
        products = (
            db.execute(
                "SELECT * FROM product_templates WHERE restaurant_id = ? ORDER BY category, name",
                (selected_id,),
            ).fetchall()
            if selected_id
            else []
        )
        return render_template(
            "manage_products.html",
            user=user,
            restaurants=restaurants,
            selected_id=int(selected_id) if selected_id else None,
            products=products,
        )

    @app.route("/api/stock-levels")
    def api_stock_levels():
        user = require_login()
        if user is None:
            abort(401)
        restaurant_id = request.args.get("restaurant_id")
        if user["role"] == "restaurant":
            restaurant_id = user["restaurant_id"]
        elif not restaurant_id:
            abort(400)
        db = get_db()
        stock_levels = compute_stock_levels(db, restaurant_id)
        return jsonify(stock_levels)


    def compute_stock_levels(db, restaurant_id):
        movements = db.execute(
            """
            SELECT product_name, movement_type, SUM(quantity) AS total_qty
            FROM inventory_movements
            WHERE restaurant_id = ?
            GROUP BY product_name, movement_type
            """,
            (restaurant_id,),
        ).fetchall()
        totals = defaultdict(lambda: {"incoming": 0.0, "outgoing": 0.0})
        for m in movements:
            totals[m["product_name"]][m["movement_type"]] = m["total_qty"] or 0
        templates = db.execute(
            "SELECT * FROM product_templates WHERE restaurant_id = ? AND category = 'incoming'",
            (restaurant_id,),
        ).fetchall()
        stock_levels = []
        for template in templates:
            balance = totals[template["name"]]["incoming"] - totals[template["name"]]["outgoing"]
            stock_levels.append(
                {
                    "product": template["name"],
                    "unit": template["unit"],
                    "threshold": template["threshold"],
                    "balance": balance,
                }
            )
        return stock_levels


app = create_app()


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
