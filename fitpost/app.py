import os
import uuid
from flask import Flask, render_template, redirect, url_for, request, flash, abort
from flask_login import (
    LoginManager,
    login_user,
    logout_user,
    login_required,
    current_user,
)
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

from models import db, User, Post
from ai_caption import gerar_post_a_partir_da_foto

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
EXTENSOES_PERMITIDAS = {"png", "jpg", "jpeg", "webp"}

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "troque-esta-chave-em-producao")
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(BASE_DIR, "fitpost.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 8 * 1024 * 1024  # 8 MB por foto

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"
login_manager.login_message = "Faça login para continuar."


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


def extensao_permitida(nome_arquivo):
    return "." in nome_arquivo and nome_arquivo.rsplit(".", 1)[1].lower() in EXTENSOES_PERMITIDAS


# ---------- Rotas de autenticação ----------

@app.route("/cadastro", methods=["GET", "POST"])
def cadastro():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        email = request.form.get("email", "").strip().lower()
        senha = request.form.get("senha", "")
        nome_academia = request.form.get("nome_academia", "").strip()

        if not nome or not email or not senha:
            flash("Preencha todos os campos obrigatórios.", "erro")
            return redirect(url_for("cadastro"))

        if User.query.filter_by(email=email).first():
            flash("Já existe uma conta com esse e-mail.", "erro")
            return redirect(url_for("cadastro"))

        novo_usuario = User(
            nome=nome,
            email=email,
            senha_hash=generate_password_hash(senha),
            nome_academia=nome_academia,
        )
        db.session.add(novo_usuario)
        db.session.commit()

        login_user(novo_usuario)
        flash("Conta criada com sucesso!", "sucesso")
        return redirect(url_for("dashboard"))

    return render_template("cadastro.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        senha = request.form.get("senha", "")

        usuario = User.query.filter_by(email=email).first()

        if usuario and check_password_hash(usuario.senha_hash, senha):
            login_user(usuario)
            return redirect(url_for("dashboard"))

        flash("E-mail ou senha inválidos.", "erro")
        return redirect(url_for("login"))

    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("login"))


# ---------- Rotas principais do app ----------

@app.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))


@app.route("/dashboard")
@login_required
def dashboard():
    posts = (
        Post.query.filter_by(user_id=current_user.id)
        .order_by(Post.criado_em.desc())
        .all()
    )
    return render_template("dashboard.html", posts=posts)


@app.route("/novo-post", methods=["GET", "POST"])
@login_required
def novo_post():
    if request.method == "POST":
        arquivo = request.files.get("foto")

        if not arquivo or arquivo.filename == "":
            flash("Selecione uma foto para continuar.", "erro")
            return redirect(url_for("novo_post"))

        if not extensao_permitida(arquivo.filename):
            flash("Formato de imagem não suportado. Use JPG, PNG ou WEBP.", "erro")
            return redirect(url_for("novo_post"))

        os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

        nome_seguro = secure_filename(arquivo.filename)
        nome_unico = f"{uuid.uuid4().hex}_{nome_seguro}"
        caminho_completo = os.path.join(app.config["UPLOAD_FOLDER"], nome_unico)
        arquivo.save(caminho_completo)

        try:
            resultado_ia = gerar_post_a_partir_da_foto(
                caminho_completo, nome_academia=current_user.nome_academia
            )
        except Exception as erro:
            flash(f"Não foi possível gerar a legenda automaticamente: {erro}", "erro")
            return redirect(url_for("novo_post"))

        novo_post = Post(
            user_id=current_user.id,
            imagem_path=f"uploads/{nome_unico}",
            atividade_detectada=resultado_ia.get("atividade_detectada"),
            legenda=resultado_ia.get("legenda"),
            hashtags=resultado_ia.get("hashtags"),
        )
        db.session.add(novo_post)
        db.session.commit()

        flash("Post gerado com sucesso!", "sucesso")
        return redirect(url_for("ver_post", post_id=novo_post.id))

    return render_template("novo_post.html")


@app.route("/post/<int:post_id>")
@login_required
def ver_post(post_id):
    post = Post.query.get_or_404(post_id)
    if post.user_id != current_user.id:
        abort(403)
    return render_template("post.html", post=post)


@app.route("/post/<int:post_id>/excluir", methods=["POST"])
@login_required
def excluir_post(post_id):
    post = Post.query.get_or_404(post_id)
    if post.user_id != current_user.id:
        abort(403)

    caminho_imagem = os.path.join(BASE_DIR, "static", post.imagem_path)
    if os.path.exists(caminho_imagem):
        os.remove(caminho_imagem)

    db.session.delete(post)
    db.session.commit()
    flash("Post removido.", "sucesso")
    return redirect(url_for("dashboard"))


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
