from datetime import date
import calendar
from flask import (
    Flask, render_template,
    request, redirect, url_for,
    session, flash
)
import sqlite3
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)
from database import get_connection
app = Flask(__name__)

# Secret key used to protect login sessions
app.secret_key = "replace-this-with-a-random-secret-key"
def add_one_month(start_date):
    month = start_date.month
    year = start_date.year

    if month == 12:
        month = 1
        year += 1
    else:
        month += 1

    last_day = calendar.monthrange(year, month)[1]
    day = min(start_date.day, last_day)

    return date(year, month, day)

# HOMEPAGE
@app.route("/")
def home():
    return render_template("index.html")


# MEMBER REGISTRATION
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":

        first_name = request.form["first_name"].strip()
        last_name = request.form["last_name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        plan_type = request.form.get("plan_type")

        # Validate registration information
        if not first_name or not last_name or not email:
            flash("Please complete all fields.")
            return redirect(url_for("register"))

        if len(password) < 8:
            flash("Password must be at least 8 characters.")
            return redirect(url_for("register"))

        if plan_type != "Standard":
            flash("Invalid membership plan.")
            return redirect(url_for("register"))

        # Prepare account and membership information
        password_hash = generate_password_hash(password)
        start_date = date.today()
        end_date = add_one_month(start_date)

        connection = get_connection()
        cursor = connection.cursor()

        try:
            # Create the member account
            cursor.execute("""
                INSERT INTO Members
                (first_name, last_name, email, password_hash)
                VALUES (?, ?, ?, ?)
            """, (first_name, last_name, email, password_hash))

            # Retrieve the newly created member ID
            member_id = cursor.lastrowid

            # Create the membership
            cursor.execute("""
                INSERT INTO Memberships
                (member_id, plan_type, start_date, end_date, status)
                VALUES (?, ?, ?, ?, ?)
            """, (
                member_id,
                plan_type,
                start_date.isoformat(),
                end_date.isoformat(),
                "Active"
            ))

            # Save both records to the database
            connection.commit()

            flash("Account and membership created successfully!")
            return redirect(url_for("login"))

        except sqlite3.IntegrityError as error:
            connection.rollback()
            print("Database error:", error)
            flash("Unable to create account or membership.")
            return redirect(url_for("register"))

        finally:
            connection.close()

    return render_template("register.html")



# MEMBER LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"].strip().lower()
        password = request.form["password"]

        connection = get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT member_id, first_name, password_hash
            FROM Members
            WHERE email = ?
        """, (email,))

        member = cursor.fetchone()
        connection.close()

        # Check email and password
        if member and check_password_hash(member[2], password):

            session.clear()
            session["member_id"] = member[0]
            session["member_name"] = member[1]

            return redirect(url_for("member_dashboard"))

        flash("Invalid email or password.")
        return redirect(url_for("login"))

    return render_template("login.html")


# MEMBER DASHBOARD
@app.route("/member/dashboard")
def member_dashboard():

    # Check whether member is logged in
    if "member_id" not in session:
        return redirect(url_for("login"))

    connection = get_connection()
    cursor = connection.cursor()

    # Retrieve member's latest membership
    cursor.execute("""
        SELECT membership_id, plan_type,
               start_date, end_date, status
        FROM Memberships
        WHERE member_id = ?
        ORDER BY membership_id DESC
        LIMIT 1
    """, (session["member_id"],))

    membership = cursor.fetchone()

    # Check membership expiration
    if membership:

        if membership[4] == "Active" and membership[3] < date.today().isoformat():

            cursor.execute("""
                UPDATE Memberships
                SET status = 'Expired'
                WHERE membership_id = ?
            """, (membership[0],))

            connection.commit()

            # Update displayed membership status
            membership = (
                membership[0],
                membership[1],
                membership[2],
                membership[3],
                "Expired"
            )

    connection.close()

    return render_template(
        "member_dashboard.html",
        member_name=session["member_name"],
        membership=membership
    )

# MEMBER LOGOUT
@app.route("/logout")
def logout():

    session.clear()

    flash("You have been logged out.")

    return redirect(url_for("login"))


if __name__ == "__main__":
    app.run(debug=True)