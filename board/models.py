import math

from sqlalchemy.orm import validates

from board import db


class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    ads = db.relationship("Ad", back_populates="category")


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    ads = db.relationship("Ad", back_populates="author")


class Ad(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Float, nullable=False)
    photo = db.Column(db.String(255), nullable=True)
    category_id = db.Column(db.Integer, db.ForeignKey("category.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    category = db.relationship("Category", back_populates="ads")
    author = db.relationship("User", back_populates="ads")

    @validates("title")
    def validate_title(self, key, value):
        value = value.strip()
        if len(value) < 3 or len(value) > 120:
            raise ValueError("Заголовок должен содержать от 3 до 120 символов.")
        return value

    @validates("price")
    def validate_price(self, key, value):
        if not math.isfinite(value) or value < 0:
            raise ValueError("Цена должна быть числом не меньше нуля.")
        return value
