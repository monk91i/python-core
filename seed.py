from app import app
from board import db
from board.models import Category

with app.app_context():
    for name in ["Электроника", "Одежда", "Для дома", "Другое"]:
        if Category.query.filter_by(name=name).first() is None:
            db.session.add(Category(name=name))
    db.session.commit()
    print("Категории добавлены.")
