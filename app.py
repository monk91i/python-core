from functools import wraps

from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from board import db
from board.config import Config
from board.models import Ad, Category, User

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

with app.app_context():
    db.create_all()


def login_required(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        user_id = session.get("user_id")
        if user_id is None or db.session.get(User, user_id) is None:
            flash("Сначала войдите в аккаунт.")
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapper


@app.context_processor
def add_current_user():
    user_id = session.get("user_id")
    user = db.session.get(User, user_id) if user_id is not None else None
    return {"current_user": user}


@app.route("/")
def index():
    ads = Ad.query.order_by(Ad.id.desc()).all()
    return render_template("index.html", ads=ads)


@app.route("/ad/<int:ad_id>")
def ad_detail(ad_id):
    ad = db.get_or_404(Ad, ad_id)
    return render_template("ad.html", ad=ad)


def read_ad_form():
    title = request.form.get("title", "").strip()
    description = request.form.get("description", "").strip()
    if not description:
        raise ValueError("Введите описание.")
    try:
        price = float(request.form.get("price", ""))
    except ValueError:
        raise ValueError("Введите цену числом.")
    category_id = request.form.get("category_id", type=int)
    if category_id is None or db.session.get(Category, category_id) is None:
        raise ValueError("Выберите категорию из списка.")
    # При создании объекта проверяются заголовок и цена в модели.
    return Ad(title=title, description=description, price=price, category_id=category_id)


@app.route("/new", methods=["GET", "POST"])
@login_required
def new_ad():
    if request.method == "POST":
        try:
            ad = read_ad_form()
        except ValueError as error:
            flash(str(error))
        else:
            ad.user_id = session["user_id"]
            db.session.add(ad)
            db.session.commit()
            flash("Объявление опубликовано.")
            return redirect(url_for("ad_detail", ad_id=ad.id))
    categories = Category.query.order_by(Category.name).all()
    return render_template("ad_form.html", ad=None, categories=categories)


@app.route("/ad/<int:ad_id>/edit", methods=["GET", "POST"])
@login_required
def edit_ad(ad_id):
    ad = db.get_or_404(Ad, ad_id)
    if ad.user_id != session["user_id"]:
        flash("Можно изменять только свои объявления.")
        return redirect(url_for("ad_detail", ad_id=ad.id))
    if request.method == "POST":
        try:
            data = read_ad_form()
        except ValueError as error:
            flash(str(error))
        else:
            ad.title = data.title
            ad.description = data.description
            ad.price = data.price
            ad.category_id = data.category_id
            db.session.commit()
            flash("Объявление изменено.")
            return redirect(url_for("ad_detail", ad_id=ad.id))
    categories = Category.query.order_by(Category.name).all()
    return render_template("ad_form.html", ad=ad, categories=categories)


@app.route("/ad/<int:ad_id>/delete", methods=["POST"])
@login_required
def delete_ad(ad_id):
    ad = db.get_or_404(Ad, ad_id)
    if ad.user_id != session["user_id"]:
        flash("Можно удалять только свои объявления.")
        return redirect(url_for("ad_detail", ad_id=ad.id))
    db.session.delete(ad)
    db.session.commit()
    flash("Объявление удалено.")
    return redirect(url_for("index"))


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        repeat = request.form.get("password_repeat", "")
        if not username:
            flash("Введите логин.")
        elif len(username) > 80:
            flash("Логин должен быть не длиннее 80 символов.")
        elif password != repeat:
            flash("Пароли не совпадают.")
        elif len(password) < 6:
            flash("Пароль должен содержать не меньше 6 символов.")
        elif User.query.filter_by(username=username).first():
            flash("Этот логин уже занят.")
        else:
            user = User(username=username, password_hash=generate_password_hash(password))
            db.session.add(user)
            db.session.commit()
            flash("Регистрация завершена. Теперь войдите.")
            return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password_hash, password):
            session.clear()
            session["user_id"] = user.id
            flash("Вы вошли в аккаунт.")
            return redirect(url_for("index"))
        flash("Неверный логин или пароль.")
    return render_template("login.html")


@app.route("/logout", methods=["POST"])
@login_required
def logout():
    session.clear()
    flash("Вы вышли из аккаунта.")
    return redirect(url_for("index"))


@app.errorhandler(404)
def not_found(error):
    return render_template("404.html"), 404
