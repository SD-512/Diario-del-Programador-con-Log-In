from flask import Flask, render_template, request, redirect, session
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.secret_key = 'my_top_secret_123'

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///diary.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ----------------- CARD -----------------
class Card(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    subtitle = db.Column(db.String(300), nullable=False)
    text = db.Column(db.Text, nullable=False)
    user_email = db.Column(db.String(100), nullable=False)


# ----------------- USER -----------------
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    email = db.Column(db.String(100), nullable=False)
    password = db.Column(db.String(100), nullable=False)


# ----------------- LOGIN -----------------
@app.route('/', methods=['GET', 'POST'])
def login():
    error = ''

    if request.method == 'POST':
        form_login = request.form['email']
        form_password = request.form['password']

        users_db = User.query.all()

        for user in users_db:
            if form_login == user.email and form_password == user.password:
                session['user_email'] = user.email
                return redirect('/index')

        error = 'Usuario o contraseña incorrectos'
        return render_template('login.html', error=error)

    return render_template('login.html')


# ----------------- REGISTER -----------------
@app.route('/reg', methods=['GET', 'POST'])
def reg():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = User(email=email, password=password)
        db.session.add(user)
        db.session.commit()

        return redirect('/')

    return render_template('registration.html')


# ----------------- INDEX -----------------
@app.route('/index')
def index():
    email = session.get('user_email')
    cards = Card.query.filter_by(user_email=email).all()
    return render_template('index.html', cards=cards)


# ----------------- CARD -----------------
@app.route('/card/<int:id>')
def card(id):
    card = Card.query.get(id)
    return render_template('card.html', card=card)


# ----------------- CREATE -----------------
@app.route('/create')
def create():
    return render_template('create_card.html')


@app.route('/form_create', methods=['POST'])
def form_create():
    title = request.form['title']
    subtitle = request.form['subtitle']
    text = request.form['text']

    email = session.get('user_email')

    card = Card(title=title, subtitle=subtitle, text=text, user_email=email)

    db.session.add(card)
    db.session.commit()

    return redirect('/index')


if __name__ == "__main__":
    app.run(debug=True)