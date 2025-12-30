from flask import Flask, render_template, request, flash, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from data_models import db, Author, Book
import os

app = Flask(__name__)
app.secret_key = "secret_key"

basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI']= f"sqlite:///{os.path.join(basedir, 'data/library.sqlite')}"

db.init_app(app)


@app.route('/')
def home():
    sort_by = request.args.get('sort_by', 'title_asc')
    search_query = request.args.get('search', '')

    books_query = Book.query.join(Author)

    if search_query:
        books_query = books_query.filter(Book.title.ilike(f"%{search_query}%"))


    books = books_query.order_by(
        Book.title.asc() if sort_by == 'title_asc' else
        Book.title.desc() if sort_by == 'title_desc' else
        Author.name.asc() if sort_by == 'author_asc' else
        Author.name.desc() if sort_by == 'author_desc' else
        Book.title.asc()
    ).all()

    message = ""
    if search_query and not books:
        message = f"No books found matching '{search_query}'."

    return render_template('home.html', books=books, message=message)


@app.route('/add_author', methods=['GET', 'POST'])
def add_author():
    if request.method == 'POST':
        name = request.form['name']
        birth_date = request.form['birth_date']
        date_of_death = request.form['date_of_death']

        new_author = Author(name=name, birth_date=birth_date, date_of_death=date_of_death)
        db.session.add(new_author)
        db.session.commit()
        flash(f"Author {name} added successfully.")

        return redirect(url_for('add_author'))

    return render_template('add_author.html')

@app.route('/add_book', methods=['GET', 'POST'])
def add_book():
    authors = Author.query.all()
    if request.method == 'POST':
        title = request.form['title']
        isbn = request.form['isbn']
        publication_year = request.form['publication_year']
        author_id = int(request.form['author_id'])

        new_book = Book(title=title, isbn=isbn, publication_year=publication_year, author_id=author_id)
        db.session.add(new_book)
        db.session.commit()
        flash(f"Book {title} added successfully.")

        return redirect(url_for('add_book'))

    return render_template('add_book.html', authors=authors)

@app.route('/book/<int:book_id>/delete', methods=['POST'])
def delete_book(book_id):
    book = Book.query.get_or_404(book_id)


    db.session.delete(book)
    db.session.commit()
    flash(f"Book '{book.title}' was deleted.")
    return redirect(url_for('home'))

with app.app_context():
    db.create_all()

    if not Author.query.first():
        authors= [Author(name="J.K. Rowling", birth_date="1965-07-31", date_of_death=None),
            Author(name="George Orwell", birth_date="1903-06-25", date_of_death="1950-01-21"),
            Author(name="Jane Austen", birth_date="1775-12-16", date_of_death="1817-07-18"),
            Author(name="Mark Twain", birth_date="1835-11-30", date_of_death="1910-04-21"),
            Author(name="Agatha Christie", birth_date="1890-09-15", date_of_death="1976-01-12")
        ]
        db.session.add_all(authors)
        db.session.commit()
        print("Authors added!")

        if not Book.query.first():  # proverava da li već postoje knjige
            books = [
                Book(title="Harry Potter and the Philosopher's Stone", isbn="9780747532699", publication_year=1997,
                     author_id=1),
                Book(title="1984", isbn="9780451524935", publication_year=1949, author_id=2),
                Book(title="Pride and Prejudice", isbn="9780141439518", publication_year=1813, author_id=3),
                Book(title="Adventures of Huckleberry Finn", isbn="9780486280615", publication_year=1884, author_id=4),
                Book(title="Murder on the Orient Express", isbn="9780062693662", publication_year=1934, author_id=5)
            ]
            db.session.add_all(books)
            db.session.commit()
            print("Books added!")



