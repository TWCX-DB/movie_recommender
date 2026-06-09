from django.urls import path,re_path
# 替换原有 from . import views → 改为绝对导入
import myapp.views as views

urlpatterns = [
    path('', views.index, name='index'),
    path('front_index/', views.front_index, name='front_index'),
    path('login/', views.login_user, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.logout_user, name='logout'),

    path('proxy-image/', views.proxy_image, name='proxy_image'),
    path('rank/', views.rank, name='rank'),
    path('depot/',views.depot, name='depot'),
    re_path(r'^depot-(?P<depot_type_id>\d+)-(?P<depot_region_id>\d+)-(?P<depot_time_id>\d+)/$', views.depot,
            name='depot'),

    path('movie/<int:uid>/details', views.details, name='movie_detail'),
    path('collect/',views.collect),
    path('comment/add/',views.comment_add),

    path('recommend/',views.recommend),

    path('center/',views.center),
path('search/', views.search, name='search'),
]
