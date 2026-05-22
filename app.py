from flask import Flask, render_template, request
import pickle
import numpy as np
from rapidfuzz import process

# load data
popular_df = pickle.load(open('popular.pkl','rb'))
pt = pickle.load(open('pt.pkl','rb'))
books = pickle.load(open('books.pkl','rb'))
similarity_scores = pickle.load(open('similarity_scores.pkl','rb'))

app = Flask(__name__)

# Home page
@app.route('/')
def index():
    return render_template(
        'index.html',
        book_name=list(popular_df['Book-Title'].values),
        author=list(popular_df['Book-Author'].values),
        image=list(popular_df['Image-URL-M'].values),
        votes=list(popular_df['num_ratings'].values),
        rating=list(popular_df['avg_rating'].values)
    )

# Recommend page
@app.route('/recommend')
def recommend_ui():
    return render_template('recommend.html', data=[])

from rapidfuzz import process, fuzz

@app.route('/recommend_books', methods=['POST'])
def recommend():

    user_input = request.form.get('user_input')

    titles = pt.index.tolist()

    # fuzzy match with similarity score
    match = process.extractOne(user_input, titles, scorer=fuzz.WRatio)

    if match is None or match[1] < 75:   # 75+ = good similarity
        return render_template('recommend.html', data=[], error="Book not found")

    book = match[0]

    index = np.where(pt.index == book)[0][0]

    similar_items = sorted(
        list(enumerate(similarity_scores[index])),
        key=lambda x: x[1],
        reverse=True
    )[1:5]

    data = []

    for i in similar_items:

        temp_df = books[books['Book-Title'] == pt.index[i[0]]]

        item = [
            temp_df['Book-Title'].values[0],
            temp_df['Book-Author'].values[0],
            temp_df['Image-URL-M'].values[0]
        ]

        data.append(item)

    return render_template('recommend.html', data=data, searched_book=book)

if __name__ == '__main__':
    app.run(debug=True)