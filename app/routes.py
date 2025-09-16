from flask import Blueprint, render_template, request, redirect, url_for, current_app, flash
from datetime import datetime
from . import mongo
import json
from bson.objectid import ObjectId
from bson.errors import InvalidId

main_bp = Blueprint("main", __name__)

@main_bp.route("/", methods=["GET"])
def index():
    # fetch all books sorted by created_at desc
    cursor = mongo.db.books.find().sort("created_at", -1)
    books = []
    genre_counts={}
    for b in cursor:
        # convert ObjectId to string and format date for template
        b['_id'] = str(b.get('_id'))
        created = b.get('created_at')
        if isinstance(created, datetime):
            b['created_at_str'] = created.strftime('%Y-%m-%d')
        else:
            b['created_at_str'] = ''
        books.append(b)

        # count genres
        genre = b.get('genre', 'Unknown')
        genre_counts[genre] = genre_counts.get(genre, 0) + 1

    labels = list(genre_counts.keys())
    data= list(genre_counts.values())
    return render_template("index.html", books=books, labels=json.dumps(labels), data=json.dumps(data))


@main_bp.route("/add", methods=["POST"])
def add_book():
    title = request.form.get("title" or "").strip()
    author = request.form.get("author" or "").strip()
    genre = request.form.get("genre" or "").strip()
    if title and author and genre:
        doc={
            "title": title,
            "author": author,
            "genre": genre,
            "created_at": datetime.utcnow()
        }
        mongo.db.books.insert_one(doc)
    return redirect(url_for("main.index"))

# delete a single book by id
@main_bp.route("/delete/<book_id>", methods=["POST"])
def delete_book(book_id):
    try:
        obj_id = ObjectId(book_id)
    except (InvalidId, TypeError):
        # invalid id — ignore and redirect
        return redirect(url_for("main.index"))

    result = mongo.db.books.delete_one({"_id": obj_id})
    # you could flash a message if you want:
    if result.deleted_count:
        flash("Book deleted.", "success")
    return redirect(url_for("main.index"))

@main_bp.route("/_clear", methods=["POST"])
def _clear():
    mongo.db.books.delete_many({})
    return redirect(url_for("main.index"))

