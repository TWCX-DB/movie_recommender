import csv
import math
from operator import itemgetter

import os
import django
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "movie.settings")
django.setup()

from myapp.models import Rec


class UserBasedCF():
    def __init__(self):
        self.n_sim_user = 3
        self.n_rec_movie = 5
        self.dataSet = {}
        self.user_sim_matrix = {}
        self.movie_count = 0
        print('Similar user number = %d ' % self.n_sim_user)
        print('Recommend movie number = %d' % self.n_rec_movie)

    def get_dataset(self, filename, pivot=0.75):
        dataSet_len = 0
        for line in self.load_file(filename):
            parts = line.split(',')
            if len(parts) < 3:
                continue
            user, movie, rating = parts[0], parts[1], parts[2]
            try:
                user = int(user)
                movie = int(movie)
                rating = float(rating)
            except ValueError:
                continue
            self.dataSet.setdefault(user, {})
            self.dataSet[user][movie] = rating
            dataSet_len += 1
        print('Split trainingSet and testSet success!')
        print('dataSet = %s' % dataSet_len)

    def load_file(self, filename):
        with open(filename, 'r', encoding='utf-8') as f:
            for i, line in enumerate(f):
                if i == 0:
                    continue
                yield line.strip('\r\n')
        print('load %s success!' % filename)

    def calc_user_sim(self):
        print('Building movie-user table')
        movie_user = {}
        for user, movies in self.dataSet.items():
            for movie in movies:
                if movie not in movie_user:
                    movie_user[movie] = set()
                movie_user[movie].add(user)
        print('Building movie-user table success!')

        self.movie_count = len(movie_user)
        print('Total movie number = %d' % self.movie_count)

        print('Build user co-rated movies matrix')
        for movie, users in movie_user.items():
            for u in users:
                for v in users:
                    if u == v:
                        continue
                    self.user_sim_matrix.setdefault(u, {})
                    self.user_sim_matrix[u].setdefault(v, 0)
                    self.user_sim_matrix[u][v] += 1
        print('Build user co-rated movies matrix success!')

        print('Calculating user similarity matrix...')
        for u, related_users in self.user_sim_matrix.items():
            for v, count in related_users.items():
                self.user_sim_matrix[u][v] = count / math.sqrt(len(self.dataSet[v]))
        print('Calculating user similarity matrix success!')

    def recommend(self, user):
        K = self.n_sim_user
        N = self.n_rec_movie
        rank = {}
        watched_movies = self.dataSet[user]
        for v, wuv in sorted(self.user_sim_matrix[user].items(), key=itemgetter(1), reverse=True)[0:K]:
            for movie in self.dataSet[v]:
                if movie in watched_movies:
                    continue
                rank.setdefault(movie, 0)
                rank[movie] += wuv
        return sorted(rank.items(), key=itemgetter(1), reverse=True)[0:N]

    def evaluate(self):
        print("Evaluation start...")
        Rec.objects.all().delete()
        print("已清空推荐表")

        for user in self.dataSet:
            rec_movies = self.recommend(user)
            print(user, rec_movies)
            for movie_id, rating in rec_movies:
                Rec.objects.create(
                    user_id=int(user),
                    movie_id=int(movie_id),
                    rating=float(rating)
                )
        print("推荐数据写入完成")


if __name__ == "__main__":
    import pymysql

    db = pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "django_movie"),
        charset="utf8"
    )
    cursor = db.cursor()
    cursor.execute("SELECT user_id, movie_id, comment_score FROM myapp_comment")
    data = cursor.fetchall()
    cursor.close()
    db.close()

    with open('rating.csv', 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['userId', 'movieId', 'rating'])
        for item in data:
            writer.writerow([item[0], item[1], item[2]])

    rating_file = 'rating.csv'
    userCF = UserBasedCF()
    userCF.get_dataset(rating_file)
    userCF.calc_user_sim()
    userCF.evaluate()
