from flask import Flask, request, redirect, render_template_string
import sqlite3
import os

app = Flask(__name__)

# Initialize database (insecurely)
def init_db():
    conn = sqlite3.connect("users.db")
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT)")
    conn.commit()
    conn.close()

init_db()

# Vulnerable: SQL Injection
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = sqlite3.connect("users.db")
        cursor = conn.cursor()
        # SQL injection vulnerability
        query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
        cursor.execute(query)
        user = cursor.fetchone()
        conn.close()

        if user:
            return f"Welcome, {username}!"
        else:
            return "Invalid credentials"
    return '''
        <form method="post">
            Username: <input name="username"><br>
            Password: <input name="password"><br>
            <input type="submit" value="Login">
        </form>
    '''

# Vulnerable: Command Injection
@app.route("/lookup")
def lookup():
    domain = request.args.get("domain", "")
    # command injection vulnerability
    result = os.popen(f"nslookup {domain}").read()
    return f"<pre>{result}</pre>"

# Vulnerable: Reflected XSS
@app.route("/greet")
def greet():
    name = request.args.get("name", "guest")
    # Reflected XSS vulnerability
    return render_template_string(f"<h1>Hello, {name}!</h1>")

# Vulnerable: Open Redirect
@app.route("/redirect")
def unsafe_redirect():
    target = request.args.get("next", "/")
    return redirect(target)

if __name__ == "__main__":
    app.run(debug=True)
