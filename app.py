from flask import request, redirect, url_for
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
from flask import Flask, render_template, g

app = Flask(__name__)

# Секретний ключ використовується для підписування сесій Flask.

app.secret_key = 'super-secret-key-for-pet-project'
app.config['DATABASE'] = 'app.db'

# Підключення до SQLite для поточного контексту застосунку.

def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(app.config['DATABASE'])
        g.db.row_factory = sqlite3.Row
    return g.db

# Закриття підключення після завершення контексту застосунку.

@app.teardown_appcontext
def close_db(error):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db():
    with app.app_context():
        db = get_db()
        with open('schema.sql', mode='r', encoding='utf-8') as f:
            db.cursor().executescript(f.read())
        db.commit()


init_db()


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/register', methods=('GET', 'POST'))
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if not username or not password:
            return "Помилка: Необхідно ввести логін та пароль."
        db = get_db()
        try:
            db.execute(
                "INSERT INTO user (username, password_hash) VALUES (?, ?)",
                (username, generate_password_hash(password)),
            )
            db.commit()
        except db.IntegrityError:
            return f"Ім'я користувача {username} вже зайняте."
        return redirect(url_for('login'))
    return render_template('register.html')


@app.route('/login')
def login():
    return render_template('login.html')


if __name__ == '__main__':
    app.run(debug=True)
