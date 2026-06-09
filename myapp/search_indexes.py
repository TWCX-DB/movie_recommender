# from haystack import indexes
from myapp.models import Movie

# class MovieIndex(indexes.SearchIndex, indexes.Indexable):
#     text = indexes.CharField(document=True, use_template=True)
#     name = indexes.CharField(model_attr='name', boost=1.5)
#     director = indexes.CharField(model_attr='director', boost=1.2)
#     actors = indexes.CharField(model_attr='actors', boost=1.3)
#     introduction = indexes.CharField(model_attr='introduction', boost=1.1)
#     type = indexes.CharField(model_attr='type')
#     region = indexes.CharField(model_attr='region')
#     movie_score = indexes.FloatField(model_attr='movie_score', boost=1.2)
    
#     class Meta:
#         model = Movie
#         fields = ['movie_id', 'name', 'director', 'actors', 'type', 'region', 'language', 'movie_time', 'introduction', 'poster', 'movie_score']

#     def get_model(self):
#         return Movie

#     def index_queryset(self, using=None):
#         return Movie.objects.all()