from flask import Flask, render_template, request, redirect, url_for, session, flash
from datetime import datetime

app = Flask(__name__)
app.secret_key = "test_secret"  # Needed for session management

# Dummy users for testing
test_users = {
    "chethana": "password",
    "admin": "admin123"
}

@app.route('/')
def home():
    return render_template("index.html", user=session.get("user"), app_stats={
        "users_total": 150,
        "saved_total": 200000,
        "achieved_goals": 75
    })

@app.route('/login', methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username in test_users and test_users[username] == password:
            session["user"] = {
                "username": username,
                "fname": "Chethana" if username == "chethana" else "Admin",
                "lname": "S",
                "currency": "₹",
                "total_currently_saved": 5000,
                "goals_achieved": [("New Phone", 30000, "2025-05-10")],
                "deposits_number": 1,
            }
            flash("Login successful!", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid username or password", "danger")
            return redirect(url_for("login"))

    return render_template("login.html")

@app.route('/signup')
def signup():
    return render_template("signup.html")

@app.route('/dashboard')
def dashboard():
    user = session.get("user")
    if not user:
        flash("Please log in first.", "warning")
        return redirect(url_for("login"))

    # Convert goal dates to datetime
    goals = []
    for goal in user.get("goals_achieved", []):
        name, amount, date_str = goal
        try:
            date_obj = datetime.strptime(date_str, "%Y-%m-%d")
        except:
            date_obj = datetime.today()
        goals.append((name, amount, date_obj))
    user["goals_achieved"] = goals

    return render_template("dashboard.html", user=user, add_goal=None)
@app.route('/addgoal', methods=['GET', 'POST'])
def add_goal():
    user = session.get("user")
    if not user:
        flash("Please log in to add goals.", "warning")
        return redirect(url_for("login"))

    if request.method == "POST":
        goal_name = request.form.get("goal_name")
        goal_amount = float(request.form.get("goal_amount"))
        goal_date = request.form.get("goal_date")

        if "goals_achieved" not in user:
            user["goals_achieved"] = []

        user["goals_achieved"].append((goal_name, goal_amount, goal_date))
        session["user"] = user
        flash("New goal added successfully!", "success")
        return redirect(url_for("dashboard"))

    return render_template("add_goal.html")


@app.route('/profile')
def profile():
    user = session.get("user")
    if not user:
        flash("Please log in first.", "warning")
        return redirect(url_for("login"))

    return render_template("profile.html", user=user)

@app.route('/savingshistory')
def savingshistory():
    user = session.get("user")
    if not user:
        flash("Please log in first.", "warning")
        return redirect(url_for("login"))

    # Dummy savings history
    goal = {
        "goal_name": "New Phone",
        "savings_history": [
            (datetime(2025, 4, 10), 15000),
            (datetime(2025, 5, 5), 15000)
        ]
    }

    user_savings_history = [
        (datetime(2025, 4, 10), 15000, "New Phone"),
        (datetime(2025, 5, 5), -1000, "Shopping")
    ]

    return render_template("savingshistory.html", user=user, goal=goal, goals=[goal], user_savings_history=user_savings_history, historytype="goal")

@app.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully.", "info")
    return redirect(url_for("login"))

@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404

if __name__ == '__main__':
    app.run(debug=True)
