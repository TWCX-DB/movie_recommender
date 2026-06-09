import os
import django
import re
from datetime import datetime, date
from django.db.models import Count

# 配置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'movie.settings')
django.setup()

from myapp.models import Movie


def clean_movie_data():
    """统一电影数据格式并去重"""
    # ========== 第一步：去重（按 movie_id 唯一字段） ==========
    print("开始检查重复数据...")
    # 找出所有重复的 movie_id
    duplicates = (
        Movie.objects.values('movie_id')
        .annotate(count=Count('id'))
        .filter(count__gt=1)
    )
    duplicate_ids = [item['movie_id'] for item in duplicates]

    removed_count = 0
    for movie_id in duplicate_ids:
        records = Movie.objects.filter(movie_id=movie_id).order_by('id')
        keep = records.first()
        to_delete = records.exclude(id=keep.id)
        deleted_num = to_delete.count()
        if deleted_num > 0:
            to_delete.delete()
            removed_count += deleted_num
            print(f"movie_id={movie_id} 存在 {deleted_num+1} 条重复，保留 ID={keep.id}，删除 {deleted_num} 条。")

    if removed_count > 0:
        print(f"去重完成，共删除 {removed_count} 条重复记录。")
    else:
        print("没有发现重复记录。")

    # ========== 第二步：清洗数据 ==========
    all_movies = Movie.objects.all()
    updated_count = 0

    for movie in all_movies:
        need_update = False

        # 1. 清洗 actors 字段
        if movie.actors:
            clean_actors = re.sub(r"[\[\]'\" ]", "", str(movie.actors))
            clean_actors = clean_actors.replace(',', '，')
            if movie.actors != clean_actors:
                movie.actors = clean_actors
                need_update = True

        # 2. 清洗 type 字段
        if movie.type:
            clean_type = re.sub(r"[\[\]'\" ]", "", str(movie.type))
            clean_type = clean_type.replace(',', '，')
            if movie.type != clean_type:
                movie.type = clean_type
                need_update = True

        # 3. 清洗 region 字段
        if movie.region:
            clean_region = re.sub(r"[\[\]'\" ]", "", str(movie.region))
            clean_region = clean_region.replace(',', '，')
            if movie.region != clean_region:
                movie.region = clean_region
                need_update = True

        # 4. 统一 language 字段
        if not movie.language or movie.language.strip() == "":
            movie.language = "未知语言"
            need_update = True

        # 5. 清洗 movie_time 字段（支持 DateField 或字符串）
        if movie.movie_time:
            # 如果已经是 datetime.date 对象，转为字符串处理
            if hasattr(movie.movie_time, 'strftime'):
                time_str = movie.movie_time.strftime('%Y-%m-%d')
            else:
                time_str = str(movie.movie_time).strip()

            # 尝试提取年份
            year_match = re.search(r'(\d{4})', time_str)
            if year_match:
                year = year_match.group(1)
                # 如果原本只有年份，补全为 YYYY-01-01
                if re.match(r'^\d{4}$', time_str):
                    clean_time = f"{year}-01-01"
                elif re.match(r'^\d{4}-\d{2}-\d{2}$', time_str):
                    clean_time = time_str
                else:
                    # 其他情况，尝试提取年月日，否则只取年份
                    date_match = re.search(r'(\d{4})-(\d{1,2})-(\d{1,2})', time_str)
                    if date_match:
                        y, m, d = date_match.groups()
                        clean_time = f"{y}-{int(m):02d}-{int(d):02d}"
                    else:
                        clean_time = f"{year}-01-01"
            else:
                clean_time = None

            # 比较并更新（注意类型可能不同）
            current_time = movie.movie_time
            if isinstance(current_time, date):
                # 将 clean_time 字符串转为 date 对象比较
                try:
                    new_date = datetime.strptime(clean_time, '%Y-%m-%d').date() if clean_time else None
                    if new_date != current_time:
                        movie.movie_time = new_date
                        need_update = True
                except:
                    pass
            else:
                # 如果原字段是字符串，直接比较字符串
                if clean_time != current_time:
                    movie.movie_time = clean_time
                    need_update = True

        if need_update:
            movie.save()
            updated_count += 1
            print(f"已清洗：{movie.name}（ID：{movie.movie_id}）")

    print(f"\n数据清洗完成！共处理 {updated_count} 条电影数据")


if __name__ == "__main__":
    clean_movie_data()