from django.contrib import admin
from .models import Movie, UserInfo, Comment, Collect, Rec

@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):    # 系统架构图 (Mermaid)
    # graph TD
    #     A[前端展示层<br/>Templates + Static] -->|HTTP请求| B[URL路由层<br/>movie/urls.py → myapp/urls.py]
    #     B -->|分发| C[视图层<br/>myapp/views.py]
    #     C -->|数据操作| D[模型层<br/>myapp/models.py]
    #     C -->|协同过滤推荐| E[推荐算法模块<br/>userrec.py]
    #     D -->|ORM| F[(MySQL数据库<br/>movie_db)]
    #     G[爬虫模块<br/>Scrapy/maoyan.com] -->|数据采集| F
    #     H[Django Admin<br/>myapp/admin.py] -->|后台管理| F
    #     C -->|渲染模板| A
    #     E -->|生成推荐| D
    #     subgraph 数据模型
    #         D1[Movie 电影]
    #         D2[UserInfo 用户]
    #         D3[Comment 评论]
    #         D4[Collect 收藏]
    #         D5[Rec 推荐]
    #     end
    #     D --- D1
    #     D --- D2
    #     D --- D3
    #     D --- D4
    #     D --- D5
    #     D2 -->|1:N| D3
    #     D1 -->|1:N| D3
    #     D2 -->|1:N| D4
    #     D1 -->|1:N| D4
    #     D2 -->|1:N| D5
    #     D1 -->|1:N| D5
    list_display = ('id', 'name', 'director', 'type', 'region', 'movie_score', 'duration')
    list_filter = ('type', 'region', 'language')
    search_fields = ('name', 'director', 'actors')
    ordering = ('-movie_score',)

@admin.register(UserInfo)
class UserInfoAdmin(admin.ModelAdmin):
    list_display = ('id', 'username', 'nickname', 'email', 'registration', 'is_active', 'is_staff')
    list_filter = ('is_active', 'is_staff', 'sex')
    search_fields = ('username', 'email', 'nickname')
    ordering = ('-registration',)

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'movie', 'comment_score', 'comment_time')
    list_filter = ('comment_score',)
    search_fields = ('user__username', 'movie__name', 'discussion')
    ordering = ('-comment_time',)

@admin.register(Collect)
class CollectAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'movie', 'collected_at')
    search_fields = ('user__username', 'movie__name')
    ordering = ('-collected_at',)

@admin.register(Rec)
class RecAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'movie', 'rating', 'created_at')
    search_fields = ('user__username', 'movie__name')
    ordering = ('-rating',)