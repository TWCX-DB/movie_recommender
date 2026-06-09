from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django import forms
from django.contrib.auth import authenticate
from django.forms import fields
from django.contrib.auth import login, logout
from django.shortcuts import redirect
from django.http import JsonResponse, HttpResponseRedirect, HttpResponse
from django.contrib import messages
from .models import *
from datetime import datetime
from django.core.exceptions import ValidationError
import random
from django.conf import settings
import os
import requests
from django.db.models import Q

# Create your views here.

class LoginForm(forms.Form):
    username = fields.CharField(
        required=True,
        min_length=3,
        max_length=18,
        error_messages={
            "required": "用户名不可为空",
            "min_length": "用户名不得少于3位",
            "max_length": "用户名不得多于18位"
        }
    )

    password = fields.CharField(
        required=True,
        error_messages={
            "required": "密码不可为空",
        }
    )


def login_user(request):
    if request.method == "GET":
        return render(request, 'login.html')

    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(username=username, password=password)
            if user:
                login(request, user)
                request.session.set_expiry(None)
                return redirect('/front_index')
            else:
                messages.error(request, "用户不存在或密码错误")
                return HttpResponseRedirect('/login/')


class RegisterForm(forms.Form):
    username = fields.CharField(
        required=True,
        min_length=3,
        max_length=18,
        error_messages={
            "required": "用户名不可为空",
            "min_length": "用户名不得少于3位",
            "max_length": "用户名不得多于18位"
        }
    )
    password1 = fields.CharField(
        required=True,
        min_length=3,
        max_length=18,
        error_messages={
            "required": "密码不可为空",
            "min_length": "密码不得少于3位",
            "max_length": "密码不得多于18位"
        }
    )
    password2 = fields.CharField(required=False)
    email = fields.EmailField(
        required=True,
        error_messages={
            "required": "邮箱不可为空"
        },
    )

    def clean_password2(self):
        if not self.errors.get('password1'):
            if self.cleaned_data['password2'] != self.cleaned_data['password1']:
                raise ValidationError("输入的密码不一致，请重新输入")
            return self.cleaned_data


def register(request):
    if request.method == "GET":
        return render(request, "register.html")
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password1']
            email = form.cleaned_data['email']
            username_exists = UserInfo.objects.filter(username=username).exists()
            if username_exists:
                messages.error(request, '该用户名已存在')
                return HttpResponseRedirect('/register/')
            email_exists = UserInfo.objects.filter(email=email).exists()
            if email_exists:
                messages.error(request, "该邮箱已被使用")
                return HttpResponseRedirect('/register/')
            # 不再需要手动生成 user_ID，使用默认自增主键
            UserInfo.objects.create_user(username=username, password=password, email=email)
            messages.success(request, '注册成功')
            return HttpResponseRedirect('/login/')
        else:
            return HttpResponseRedirect('/register/')


def logout_user(request):
    logout(request)
    return redirect('/front_index/')


def index(request):
    queryset_hot = Movie.objects.order_by('-movie_time')[:8]
    queryset_high = Movie.objects.order_by('-movie_score')[:8]
    return render(request, 'front_index.html', {'queryset_hot': queryset_hot, 'queryset_high': queryset_high})


def front_index(request):
    queryset_hot = Movie.objects.order_by('-movie_time')[:8]
    queryset_high = Movie.objects.order_by('-movie_score')[:8]
    return render(request, 'front_index.html', {'queryset_hot': queryset_hot, 'queryset_high': queryset_high})


def proxy_image(request):
    img_url = request.GET.get('url')
    if not img_url:
        default_img_path = os.path.join(settings.STATIC_ROOT or settings.STATICFILES_DIRS[0],
                                        'assets/images/default_poster.jpg')
        try:
            default_img = open(default_img_path, 'rb').read()
            return HttpResponse(default_img, content_type='image/jpeg')
        except Exception as e:
            print(f"默认图片读取失败：{e}")
            return HttpResponse(b'', content_type='image/jpeg')

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Referer': 'https://movie.douban.com/',
        'Accept': 'image/webp,image/png,image/jpeg,*/*;q=0.8'
    }

    try:
        response = requests.get(
            img_url,
            headers=headers,
            timeout=15,
            allow_redirects=True,
            verify=False
        )
        return HttpResponse(
            response.content,
            content_type=response.headers.get('Content-Type', 'image/jpeg')
        )
    except Exception as e:
        print(f"代理图片失败：{e}，URL：{img_url}")
        default_img_path = os.path.join(settings.STATIC_ROOT or settings.STATICFILES_DIRS[0],
                                        'assets/images/default_poster.jpg')
        try:
            default_img = open(default_img_path, 'rb').read()
            return HttpResponse(default_img, content_type='image/jpeg')
        except Exception as e2:
            print(f"默认图片读取失败：{e2}")
            return HttpResponse(b'', content_type='image/jpeg')


def rank(request):
    queryset_high = Movie.objects.order_by('-movie_score')[:10]
    queryset_action = Movie.objects.filter(type__contains="动作")[:10]
    queryset_comedy = Movie.objects.filter(type__contains="喜剧")[:10]
    queryset_love = Movie.objects.filter(type__contains="爱情")[:10]
    queryset_scienceFiction = Movie.objects.filter(type__contains="科幻")[:10]
    queryset_terror = Movie.objects.filter(type__contains="恐怖")[:10]
    queryset_plot = Movie.objects.filter(type__contains="剧情")[:10]
    queryset_war = Movie.objects.filter(type__contains="战争")[:10]
    queryset_crime = Movie.objects.filter(type__contains="犯罪")[:10]
    queryset_thriller = Movie.objects.filter(type__contains="惊悚")[:10]
    queryset_cartoon = Movie.objects.filter(type__contains="动画")[:10]
    queryset_history = Movie.objects.filter(type__contains="历史")[:10]
    context = {
        'queryset_high': queryset_high,
        'queryset_action': queryset_action,
        'queryset_comedy': queryset_comedy,
        'queryset_love': queryset_love,
        'queryset_scienceFiction': queryset_scienceFiction,
        'queryset_terror': queryset_terror,
        'queryset_plot': queryset_plot,
        'queryset_war': queryset_war,
        'queryset_crime': queryset_crime,
        'queryset_thriller': queryset_thriller,
        'queryset_cartoon': queryset_cartoon,
        'queryset_history': queryset_history
    }
    return render(request, 'front_rank.html', context)




# from myapp.pagination import Pagination

def depot(request, *args, **kwargs):
    if not kwargs:
        kwargs = {
            'depot_type_id': '0',
            'depot_region_id': '0',
            'depot_time_id': '0',
        }

    type_id = kwargs.get('depot_type_id')
    region_id = kwargs.get('depot_region_id')
    time_id = kwargs.get('depot_time_id')

    type_list = [{"ID": 1, "type": "动作"}, {"ID": 2, "type": "喜剧"}, {"ID": 3, "type": "爱情"},
                 {"ID": 4, "type": "科幻"}, {"ID": 5, "type": "恐怖"}, {"ID": 6, "type": "剧情"},
                 {"ID": 7, "type": "战争"}, {"ID": 8, "type": "犯罪"}, {"ID": 9, "type": "惊悚"},
                 {"ID": 10, "type": "冒险"}, {"ID": 11, "type": "悬疑"}, {"ID": 12, "type": "武侠"}]
    region_list = [{"ID": 1, "type": "大陆"}, {"ID": 2, "type": "香港"}, {"ID": 3, "type": "台湾"},
                   {"ID": 4, "type": "美国"}, {"ID": 5, "type": "法国"}, {"ID": 6, "type": "英国"},
                   {"ID": 7, "type": "日本"}, {"ID": 8, "type": "韩国"}, {"ID": 9, "type": "德国"},
                   {"ID": 10, "type": "泰国"}, {"ID": 11, "type": "印度"}, {"ID": 12, "type": "意大利"},
                   {"ID": 13, "type": "西班牙"}, {"ID": 14, "type": "加拿大"}]
    time_list = [{"ID": 1, "time": '2024'}, {"ID": 2, "time": '2023'}, {"ID": 3, "time": '2022'},
                 {"ID": 4, "time": '2021'}, {"ID": 5, "time": '2020'}, {"ID": 6, "time": '2019'},
                 {"ID": 7, "time": '2018'}, {"ID": 8, "time": '2017'}, {"ID": 9, "time": '2016'},
                 {"ID": 10, "time": '2015'}, {"ID": 11, "time": '2014'}, {"ID": 12, "time": '其他'}]

    # 构建筛选条件字典
    filter_dict = {}
    type_name = '全部'
    region_name = '全部'
    time_name = '全部'

    if type_id != '0':
        idx = int(type_id) - 1
        type_name = type_list[idx]['type']
        filter_dict['type__contains'] = type_name
    if region_id != '0':
        idx = int(region_id) - 1
        region_name = region_list[idx]['type']
        filter_dict['region__contains'] = region_name
    if time_id != '0':
        idx = int(time_id) - 1
        time_val = time_list[idx]['time']
        time_name = time_val
        if time_val != '其他':
            filter_dict['movie_time__year'] = int(time_val)
        # 如果为“其他”，则可以筛选年份小于2014或为空，这里简单忽略（不添加年份条件）

    # 执行筛选
    queryset = Movie.objects.filter(**filter_dict)

    # 分页（每页20条，即每行5个 * 4行）
    page_object = Pagination(request, queryset, page_size=20, page_param="page", plus=5)

    context = {
        'type_list': type_list,
        'region_list': region_list,
        'time_list': time_list,
        'queryset': page_object.page_queryset,
        'page_string': page_object.html(),
        'kwargs': kwargs,
        'type_name': type_name,
        'region_name': region_name,
        'time_name': time_name,
    }
    return render(request, 'front_depot.html', context)

from myapp.pagination import Pagination


def details(request, uid):
    # uid 是自增主键 id（整数）
    movie_information = Movie.objects.filter(id=uid)
    if not movie_information.exists():
        return render(request, '404.html', status=404)

    movie = movie_information.first()
    movie_name = movie.name
    movie_id = movie.id

    # 查询评论，使用外键关联
    queryset = Comment.objects.filter(movie=movie).order_by('-comment_time')

    # 为评论附加用户名（直接从关联的 user 对象获取）
    for comment in queryset:
        comment.username = comment.user.username if comment.user else '未知用户'

    # 存储到 session（可选）
    request.session['info'] = {'movie_ID': movie_id, 'ID': uid}

    # 处理收藏状态
    if request.user.is_authenticated:
        collect = Collect.objects.filter(user=request.user, movie=movie).exists()
    else:
        collect = False

    page_object = Pagination(request, queryset)

    context = {
        "movie_name": movie_name,
        "collect": collect,
        "movie_information": movie_information,
        "queryset": page_object.page_queryset,
        "page_string": page_object.html(),
    }
    return render(request, 'front_details.html', context)


def collect(request):
    if not request.user.is_authenticated:
        return HttpResponse("请先登录", status=401)

    movie_id = request.GET.get('movie_id')
    if not movie_id:
        return HttpResponse("参数错误", status=400)

    try:
        movie = Movie.objects.get(id=movie_id)
    except Movie.DoesNotExist:
        return HttpResponse("电影不存在", status=404)

    collect_record = Collect.objects.filter(user=request.user, movie=movie).first()

    if collect_record:
        collect_record.delete()
        return HttpResponse("收藏")
    else:
        Collect.objects.create(user=request.user, movie=movie)
        return HttpResponse("取消收藏")


import logging
logger = logging.getLogger(__name__)


def comment_add(request):
    movie_id = request.POST.get('movie_id')
    score = request.POST.get('score')
    discuss = request.POST.get('discuss')
    logger.info(f"收到评论数据: movie_id={movie_id}, score={score}, discuss={discuss}")

    if not all([movie_id, score, discuss]):
        logger.warning("缺少必填字段")
        messages.error(request, "请填写完整信息")
        return redirect(request.META.get('HTTP_REFERER', '/front_index/'))

    if not request.user.is_authenticated:
        logger.warning("用户未登录")
        messages.error(request, "请先登录")
        return redirect('/login/')

    try:
        movie = Movie.objects.get(id=movie_id)
        logger.info(f"找到电影: {movie.name}")
    except Movie.DoesNotExist:
        logger.error(f"电影不存在, movie_id={movie_id}")
        messages.error(request, "电影不存在")
        return redirect('/front_index/')
    except Movie.MultipleObjectsReturned:
        logger.error(f"存在多个相同id的电影, movie_id={movie_id}")
        messages.error(request, "电影数据异常")
        return redirect('/front_index/')

    try:
        try:
            score_float = float(score)
        except ValueError:
            logger.error(f"评分格式错误: {score}")
            messages.error(request, "评分必须为数字")
            return redirect(request.META.get('HTTP_REFERER', '/front_index/'))

        comment = Comment.objects.create(
            user=request.user,
            movie=movie,
            comment_score=score_float,
            discussion=discuss,
        )
        logger.info(f"评论保存成功: {comment.id}")
        messages.success(request, "评论发表成功")
        return redirect('movie_detail', uid=movie.id)

    except Exception as e:
        logger.exception(f"保存评论时发生未知异常: {e}")
        messages.error(request, "发表失败，请稍后重试")
        return redirect(request.META.get('HTTP_REFERER', '/front_index/'))


@login_required
def recommend(request):
    user = request.user
    recs = Rec.objects.filter(user=user)

    movie_ids = list(recs.values_list('movie_id', flat=True))

    if movie_ids:
        movies = Movie.objects.filter(id__in=movie_ids)
        movie_dict = {m.id: m for m in movies}
        data_list = [movie_dict[mid] for mid in movie_ids if mid in movie_dict]
    else:
        total = Movie.objects.count()
        if total <= 5:
            data_list = list(Movie.objects.all())
        else:
            data_list = list(Movie.objects.order_by('?')[:5])

    return render(request, 'front_recommendation.html', {'data_list': data_list})


def center(request):
    if not request.user.is_authenticated:
        return redirect('/login/')

    queryset_user = UserInfo.objects.filter(username=request.user.username)

    queryset_comment = Comment.objects.filter(user=request.user).order_by('-comment_time')
    queryset_collect = Collect.objects.filter(user=request.user)

    page_object = Pagination(request, queryset_comment)
    context = {
        "queryset_user": queryset_user,
        "queryset_collect": queryset_collect,
        "queryset": page_object.page_queryset,
        "page_string": page_object.html(),
    }
    return render(request, 'front_center.html', context)

def search(request):

    keyword = request.GET.get('q', '').strip()
    if keyword:

        queryset = Movie.objects.filter(
            Q(name__icontains=keyword) |
            Q(director__icontains=keyword) |
            Q(actors__icontains=keyword)
        ).distinct()
    else:
        queryset = Movie.objects.none()

    context = {
        'keyword': keyword,
        'queryset': queryset,
        'count': queryset.count()
    }
    return render(request, 'front_search.html', context)

def custom_404_view(request, exception):
    return render(request, '404.html', status=404)