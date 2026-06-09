from django.contrib.auth.base_user import BaseUserManager
from django.db import models
from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin


class Movie(models.Model):
    movie_id = models.CharField(max_length=32, unique=True, verbose_name="原始影片ID")
    name = models.CharField(max_length=128, verbose_name="影片名称")
    director = models.CharField(max_length=64, verbose_name="导演")
    scriptwriter = models.CharField(max_length=64, verbose_name="编剧")
    actors = models.TextField(verbose_name="主演")
    type = models.CharField(max_length=64, verbose_name="类型")
    region = models.CharField(max_length=64, verbose_name="地区")
    language = models.CharField(max_length=32, verbose_name="语言")
    movie_time = models.DateField(null=True, blank=True, verbose_name="上映时间")
    duration = models.IntegerField(verbose_name="片长(分钟)")          # 原 min 字段
    introduction = models.TextField(verbose_name="简介")
    poster = models.URLField(max_length=500, verbose_name="海报链接")
    movie_score = models.DecimalField(max_digits=3, decimal_places=1, default=0.00, verbose_name="评分")
    number = models.IntegerField(default=0, verbose_name="评分人数")

    class Meta:
        verbose_name = "电影"
        verbose_name_plural = "电影集"

    def __str__(self):
        return self.name


class UserManager(BaseUserManager):
    def _create_user(self, username, password, email, **kwargs):
        if not username:
            raise ValueError('请输入用户名')
        if not password:
            raise ValueError('请输入密码')
        if not email:
            raise ValueError('请输入邮箱地址')
        user = self.model(username=username, email=email, **kwargs)
        user.set_password(password)
        user.save()
        return user

    def create_user(self, username, password, email, **kwargs):
        kwargs['is_superuser'] = False
        return self._create_user(username, password, email, **kwargs)

    def create_superuser(self, username, password, email, **kwargs):
        kwargs['is_superuser'] = True
        return self._create_user(username, password, email, **kwargs)


class UserInfo(AbstractBaseUser, PermissionsMixin):
    username = models.CharField(max_length=150, unique=True, verbose_name="用户名")
    nickname = models.CharField(max_length=150, verbose_name="用户昵称")
    sex = models.IntegerField(choices=[(1, "男"), (2, "女")], default=1, verbose_name="性别")
    age = models.IntegerField(null=True, blank=True, verbose_name="年龄")
    email = models.EmailField(unique=True, verbose_name="邮箱")
    registration = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['email']

    objects = UserManager()

    def __str__(self):
        return self.username


class Comment(models.Model):
    comment_time = models.DateTimeField(auto_now_add=True, verbose_name="发布时间")
    user = models.ForeignKey(UserInfo, on_delete=models.CASCADE, verbose_name="评论用户")
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, verbose_name="电影")
    discussion = models.TextField(verbose_name="评论内容")
    comment_score = models.DecimalField(max_digits=3, decimal_places=1, verbose_name="评分")

    class Meta:
        ordering = ['-comment_time']


class Collect(models.Model):
    user = models.ForeignKey(UserInfo, on_delete=models.CASCADE, verbose_name="收藏用户")
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, verbose_name="收藏电影")
    collected_at = models.DateTimeField(auto_now_add=True, verbose_name="收藏时间")

    class Meta:
        unique_together = ('user', 'movie')


class Rec(models.Model):
    user = models.ForeignKey(UserInfo, on_delete=models.CASCADE, verbose_name="用户")
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, verbose_name="电影")
    rating = models.FloatField(verbose_name="推荐度")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="推荐时间")

    class Meta:
        unique_together = ('user', 'movie')