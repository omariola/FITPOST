from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime

db = SQLAlchemy()


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    senha_hash = db.Column(db.String(255), nullable=False)
    nome_academia = db.Column(db.String(150))
    criado_em = db.Column(db.DateTime, default=datetime.utcnow)

    posts = db.relationship("Post", backref="autor", lazy=True)


class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    imagem_path = db.Column(db.String(255), nullable=False)
    atividade_detectada = db.Column(db.String(150))
    legenda = db.Column(db.Text)
    hashtags = db.Column(db.Text)
    criado_em = db.Column(db.DateTime, default=datetime.utcnow)
