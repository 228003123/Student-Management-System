from flask import Flask, render_template, request, redirect, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "student_management_secret"
@app.before_request
def require_login():
    if request.endpoint not in ('login', 'register', 'static'):
        if 'username' not in session:
            return redirect('/login')
# Create database
def create_table():
    con = sqlite3.connect("students.db")
    con.execute("""
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            regno TEXT,
            department TEXT
        )
    """)
    con.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
)
""")
    con.commit()
    con.close()

# Display students
@app.route('/')
@app.route('/')
def index():
    search = request.args.get('search', '')
    department = request.args.get('department', '')
    

    con = sqlite3.connect("students.db")

    students = con.execute(
        """SELECT * FROM students
           WHERE (name LIKE ? OR regno LIKE ?)
           AND department LIKE ?""",
        ('%' + search + '%', '%' + search + '%', '%' + department + '%')
    ).fetchall()

    total_students = con.execute(
        "SELECT COUNT(*) FROM students"
    ).fetchone()[0]

    total_departments = con.execute(
        "SELECT COUNT(DISTINCT department) FROM students"
    ).fetchone()[0]

    con.close()

    return render_template(
        'index.html',
        students=students,
        total_students=total_students,
        total_departments=total_departments
    )
# Add student
@app.route('/add', methods=['POST'])
def add():
    name = request.form['name']
    regno = request.form['regno']
    department = request.form['department']

    con = sqlite3.connect("students.db")
    con.execute(
        "INSERT INTO students (name, regno, department) VALUES (?, ?, ?)",
        (name, regno, department)
    )
    con.commit()
    con.close()

    return redirect('/')

# Delete student
@app.route('/delete/<int:id>')
def delete(id):
    con = sqlite3.connect("students.db")
    con.execute("DELETE FROM students WHERE id=?", (id,))
    con.commit()
    con.close()
    return redirect('/')
# Edit student
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):

    con = sqlite3.connect("students.db")

    if request.method == 'POST':

        name = request.form['name']
        regno = request.form['regno']
        department = request.form['department']

        con.execute(
            "UPDATE students SET name=?, regno=?, department=? WHERE id=?",
            (name, regno, department, id)
        )

        con.commit()
        con.close()

        return redirect('/')

    student = con.execute(
        "SELECT * FROM students WHERE id=?", (id,)
    ).fetchone()

    con.close()

    return render_template('edit.html', student=student)

@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        password = generate_password_hash(request.form['password'])

        con = sqlite3.connect("students.db")

        try:
            con.execute(
                "INSERT INTO users (username, password) VALUES (?, ?)",
                (username, password)
            )
            con.commit()
        except sqlite3.IntegrityError:
            con.close()
            return "Username already exists"

        con.close()
        return redirect('/login')

    return render_template('register.html')
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        con = sqlite3.connect("students.db")

        user = con.execute(
            "SELECT * FROM users WHERE username=?",
            (username,)
        ).fetchone()

        con.close()

        if user and check_password_hash(user[2], password):
            session['username'] = username
            return redirect('/')

        return "Invalid username or password"

    return render_template('login.html')

    
@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect('/login')
if __name__ == '__main__':
    # Logout

    create_table()
    app.run(debug=True)
