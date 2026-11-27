
from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, send_from_directory
)
from database.db import create_tables, get_connection
import qrcode
import os

app = Flask(__name__)
app.secret_key = "qr_lab_tracking_secret_key"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
QR_FOLDER = os.path.join(BASE_DIR, "qrcodes")

os.makedirs(QR_FOLDER, exist_ok=True)

# Create database tables
create_tables()



@app.route("/")
def dashboard():
    search = request.args.get("search", "").strip()
    category = request.args.get("category", "").strip()
    status = request.args.get("status", "").strip()

    conn = get_connection()

    query = "SELECT * FROM equipment WHERE 1=1"
    params = []

    if search:
        query += """
            AND (
                name LIKE ?
                OR equipment_code LIKE ?
                OR location LIKE ?
            )
        """
        term = f"%{search}%"
        params.extend([term, term, term])

    if category:
        query += " AND category = ?"
        params.append(category)

    if status:
        query += " AND status = ?"
        params.append(status)

    query += " ORDER BY id DESC"

    equipment = conn.execute(query, params).fetchall()

    total = conn.execute(
        "SELECT COUNT(*) FROM equipment"
    ).fetchone()[0]

    available = conn.execute(
        "SELECT COUNT(*) FROM equipment WHERE status = 'Available'"
    ).fetchone()[0]

    in_use = conn.execute(
        "SELECT COUNT(*) FROM equipment WHERE status = 'In Use'"
    ).fetchone()[0]

    maintenance_count = conn.execute(
        "SELECT COUNT(*) FROM equipment WHERE status = 'Under Maintenance'"
    ).fetchone()[0]

    categories = conn.execute(
        "SELECT DISTINCT category FROM equipment ORDER BY category"
    ).fetchall()

    conn.close()

    return render_template(
        "index.html",
        total=total,
        available=available,
        in_use=in_use,
        maintenance_count=maintenance_count,
        equipment=equipment,
        categories=categories,
        search=search,
        selected_category=category,
        selected_status=status
    )


@app.route("/add-equipment", methods=["GET", "POST"])
def add_equipment():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        code = request.form.get("equipment_code", "").strip()
        category = request.form.get("category", "").strip()
        location = request.form.get("location", "").strip()
        description = request.form.get("description", "").strip()
        purchase_date = request.form.get("purchase_date", "")

        if not all([name, code, category, location]):
            flash("Please fill in all required fields.", "error")
            return redirect(url_for("add_equipment"))

        conn = get_connection()

        try:
            cursor = conn.execute("""
                INSERT INTO equipment
                (equipment_code, name, category, location,
                 description, purchase_date)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                code, name, category, location,
                description, purchase_date
            ))

            equipment_id = cursor.lastrowid
            conn.commit()

            # Generate a QR code containing the equipment URL
            equipment_url = url_for(
                "equipment_details",
                equipment_id=equipment_id,
                _external=True
            )

            qr = qrcode.make(equipment_url)
            qr.save(
                os.path.join(
                    QR_FOLDER,
                    f"equipment_{equipment_id}.png"
                )
            )

            flash("Equipment registered and QR code generated!", "success")
            return redirect(
                url_for(
                    "equipment_details",
                    equipment_id=equipment_id
                )
            )

        except Exception:
            conn.rollback()
            flash(
                "Equipment code already exists or registration failed.",
                "error"
            )

        finally:
            conn.close()

    return render_template("add_equipment.html")


@app.route("/equipment/<int:equipment_id>")
def equipment_details(equipment_id):
    conn = get_connection()

    equipment = conn.execute(
        "SELECT * FROM equipment WHERE id = ?",
        (equipment_id,)
    ).fetchone()

    if equipment is None:
        conn.close()
        flash("Equipment not found.", "error")
        return redirect(url_for("dashboard"))

    usage = conn.execute("""
        SELECT * FROM usage_history
        WHERE equipment_id = ?
        ORDER BY id DESC
    """, (equipment_id,)).fetchall()

    maintenance = conn.execute("""
        SELECT * FROM maintenance
        WHERE equipment_id = ?
        ORDER BY id DESC
    """, (equipment_id,)).fetchall()

    conn.close()

    return render_template(
        "equipment_details.html",
        equipment=equipment,
        usage=usage,
        maintenance=maintenance
    )


@app.route("/scan")
def scan_qr():
    return render_template("scan_qr.html")

@app.route("/qrcodes/<filename>")
def qr_file(filename):
    return send_from_directory(QR_FOLDER, filename)


@app.route("/update-status/<int:equipment_id>", methods=["POST"])
def update_status(equipment_id):
    status = request.form.get("status")

    allowed_statuses = [
        "Available",
        "In Use",
        "Under Maintenance"
    ]

    if status not in allowed_statuses:
        flash("Invalid equipment status.", "error")
        return redirect(
            url_for("equipment_details", equipment_id=equipment_id)
        )

    conn = get_connection()

    conn.execute(
        "UPDATE equipment SET status = ? WHERE id = ?",
        (status, equipment_id)
    )

    conn.commit()
    conn.close()

    flash("Equipment status updated successfully!", "success")
    return redirect(
        url_for("equipment_details", equipment_id=equipment_id)
    )


@app.route("/add-usage/<int:equipment_id>", methods=["POST"])
def add_usage(equipment_id):
    used_by = request.form.get("used_by", "").strip()
    purpose = request.form.get("purpose", "").strip()

    if not used_by:
        flash("Please enter the user's name.", "error")
        return redirect(
            url_for("equipment_details", equipment_id=equipment_id)
        )

    conn = get_connection()

    equipment = conn.execute(
        "SELECT status FROM equipment WHERE id = ?",
        (equipment_id,)
    ).fetchone()

    if equipment is None:
        conn.close()
        flash("Equipment not found.", "error")
        return redirect(url_for("dashboard"))

    if equipment["status"] != "Available":
        conn.close()
        flash("Only available equipment can be recorded for use.", "error")
        return redirect(
            url_for("equipment_details", equipment_id=equipment_id)
        )

    conn.execute("""
        INSERT INTO usage_history
        (equipment_id, used_by, purpose)
        VALUES (?, ?, ?)
    """, (equipment_id, used_by, purpose))

    conn.execute(
        "UPDATE equipment SET status = 'In Use' WHERE id = ?",
        (equipment_id,)
    )

    conn.commit()
    conn.close()

    flash("Equipment usage recorded!", "success")
    return redirect(
        url_for("equipment_details", equipment_id=equipment_id)
    )


@app.route("/add-maintenance/<int:equipment_id>", methods=["POST"])
def add_maintenance(equipment_id):
    maintenance_type = request.form.get("maintenance_type", "").strip()
    description = request.form.get("description", "").strip()
    maintenance_date = request.form.get("maintenance_date", "")
    cost_value = request.form.get("cost", "0")

    if not maintenance_type or not maintenance_date:
        flash("Please enter the maintenance type and date.", "error")
        return redirect(
            url_for("equipment_details", equipment_id=equipment_id)
        )

    try:
        cost = float(cost_value)
        if cost < 0:
            raise ValueError
    except ValueError:
        flash("Please enter a valid non-negative cost.", "error")
        return redirect(
            url_for("equipment_details", equipment_id=equipment_id)
        )

    conn = get_connection()

    equipment = conn.execute(
        "SELECT id FROM equipment WHERE id = ?",
        (equipment_id,)
    ).fetchone()

    if equipment is None:
        conn.close()
        flash("Equipment not found.", "error")
        return redirect(url_for("dashboard"))

    conn.execute("""
        INSERT INTO maintenance
        (equipment_id, maintenance_type, description,
         maintenance_date, cost)
        VALUES (?, ?, ?, ?, ?)
    """, (
        equipment_id, maintenance_type,
        description, maintenance_date, cost
    ))

    conn.execute(
        "UPDATE equipment SET status = 'Under Maintenance' WHERE id = ?",
        (equipment_id,)
    )

    conn.commit()
    conn.close()

    flash("Maintenance record added!", "success")
    return redirect(
        url_for("equipment_details", equipment_id=equipment_id)
    )


if __name__ == "__main__":
    app.run(debug=True)
