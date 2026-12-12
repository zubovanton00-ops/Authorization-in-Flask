from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
import hashlib
import uuid
from datetime import datetime, timedelta

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///blog.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Users(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(255), nullable=False, unique=True)
    email = db.Column(db.String(255), nullable=False)
    password = db.Column(db.String(255), nullable=False)  
    token = db.Column(db.String(255), nullable=True)             
    token_expires = db.Column(db.DateTime, nullable=True)       

    def __repr__(self):
        return f'<User {self.username}>'


with app.app_context():
    db.create_all()


@app.route('/')
@app.route('/home')
def home():
    return render_template('home.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()

        if username and email and password:
            exists = Users.query.filter_by(username=username).first()
            if not exists:
                pwd_hash = hashlib.sha256(password.encode()).hexdigest()
                user = Users(username=username, email=email, password=pwd_hash)
                user.token = uuid.uuid4().hex                       
                user.token_expires = datetime.now() + timedelta(hours=1)  

                db.session.add(user)
                db.session.commit()
                return redirect(url_for('home'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()

        user = Users.query.filter_by(username=username).first()
        if user and hashlib.sha256(password.encode()).hexdigest() == user.password:
            user.token = uuid.uuid4().hex
            user.token_expires = datetime.now() + timedelta(hours=1)
            db.session.commit()
            return redirect(url_for('home'))

    return render_template('login.html')


if __name__ == '__main__':
    app.run(debug=True)