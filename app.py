
import streamlit as st
import pickle
import pandas as pd
import requests
import os

API_KEY = os.environ.get("32194e43a29f362bcda124053d625f21")



import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Create a session with automatic retries
session = requests.Session()

retry_strategy = Retry(
    total=3,
    connect=3,
    read=2,
    backoff_factor=1,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"]
)

adapter = HTTPAdapter(max_retries=retry_strategy)

session.mount("https://", adapter)


def fetch_poster(movie_id):

    url = f"https://api.themoviedb.org/3/movie/{movie_id}"

    try:
        response = session.get(
            url,
            params={
                "api_key": API_KEY,
                "language": "en-US"
            },
            timeout=20
        )

        response.raise_for_status()

        data = response.json()

        poster_path = data.get('poster_path')

        if poster_path:
            return "https://image.tmdb.org/t/p/w500/" + poster_path

        return None

    except requests.exceptions.RequestException as e:

        print(f"Poster fetching failed for {movie_id}: {e}")

        return None


    except requests.exceptions.RequestException as e:
        st.warning(f"Poster fetching failed: {e}")
        return None


def recommend(movie):

    movie_index = movies[movies['title'] == movie].index[0]

    distances = similarity[movie_index]

    movies_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )

    recommended_movies = []
    recommended_movies_posters = []

    for i in movies_list[1:6]:

        movie_id = movies.iloc[i[0]].movie_id

        recommended_movies.append(
            movies.iloc[i[0]].title
        )

        recommended_movies_posters.append(
            fetch_poster(movie_id)
        )

    return recommended_movies, recommended_movies_posters


# Loading data
movies_dict = pickle.load(open('movies_dict.pkl', 'rb'))

movies = pd.DataFrame(movies_dict)

similarity = pickle.load(open('similarity.pkl', 'rb'))


# Streamlit application
st.title('Movie Recommender System')

selected_movie_name = st.selectbox(
    "Select a movie",
    movies['title'].values
)


if st.button('Recommend'):

    names, posters = recommend(selected_movie_name)

    cols = st.columns(5)

    for i in range(5):

        with cols[i]:

            st.text(names[i])

            if posters[i] is not None:
                st.image(posters[i])
            else:
                st.write("Poster unavailable")
