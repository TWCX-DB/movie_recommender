import pymysql
import re

# ========== 1. 数据库连接配置 ==========
conn = pymysql.connect(
    host='localhost',
    user='root',
    passwd='123456',
    db='django_movie',
    charset='utf8mb4'
)
cur = conn.cursor()


# ========== 2. 读取并处理 ur.txt 数据 ==========
def parse_movie_data(file_path='ur.txt'):
    """解析 ur.txt，返回电影字典列表（仅用字符串处理，不依赖 ast）"""
    movie_list = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read().strip()
            # 修复文本末尾截断
            if not content.endswith('}'):
                last_brace_idx = content.rfind('{')
                if last_brace_idx > 0:
                    content = content[:content.rfind('}') + 1]

            # 按 "}, {" 分割成单个字典字符串
            dict_str_list = content.split('}, {')
            for i in range(len(dict_str_list)):
                s = dict_str_list[i]
                if s.startswith('{'):
                    s = s[1:]
                if s.endswith('}'):
                    s = s[:-1]
                dict_str_list[i] = s

            # 解析每个字典字符串
            for dict_str in dict_str_list:
                if not dict_str:
                    continue
                movie_dict = {}
                # 解析键值对
                key_value_pairs = []
                in_quote = False
                current_pair = ''
                for char in dict_str:
                    if char == "'" and not in_quote:
                        in_quote = True
                    elif char == "'" and in_quote:
                        in_quote = False
                    elif char == ',' and not in_quote:
                        key_value_pairs.append(current_pair.strip())
                        current_pair = ''
                        continue
                    current_pair += char
                if current_pair.strip():
                    key_value_pairs.append(current_pair.strip())

                for pair in key_value_pairs:
                    if ':' not in pair:
                        continue
                    key, value = pair.split(':', 1)
                    key = key.strip().strip("'")
                    value = value.strip()

                    if value.startswith("'") and value.endswith("'"):
                        movie_dict[key] = value.strip("'")
                    elif value == 'True' or value == 'False':
                        movie_dict[key] = True if value == 'True' else False
                    elif value.isdigit():
                        movie_dict[key] = int(value)
                    elif value.startswith('[') and value.endswith(']'):
                        list_val = value.strip('[]').replace("'", "").split(', ')
                        movie_dict[key] = [item for item in list_val if item]
                    else:
                        movie_dict[key] = value
                if movie_dict:
                    movie_list.append(movie_dict)
        print(f"成功解析 {len(movie_list)} 条电影数据")
    except Exception as e:
        print(f"解析数据失败：{e}")
    return movie_list


# ========== 3. 插入数据库（去重） ==========
def insert_to_db(movie_list):
    # 按 movie_id 去重（保留首次出现的记录）
    unique_movies = {}
    for movie in movie_list:
        mid = movie.get('id', '')
        if mid and mid not in unique_movies:
            unique_movies[mid] = movie
    deduped_list = list(unique_movies.values())
    print(f"原始数据量：{len(movie_list)}，去重后：{len(deduped_list)}")

    success_count = 0
    fail_count = 0
    fail_titles = []

    for movie in deduped_list:
        try:
            # 提取字段
            movie_id = str(movie.get('id', ''))
            name = movie.get('title', '')
            types = ' '.join(movie.get('types', []))
            region = ' '.join(movie.get('regions', []))
            # 处理上映时间
            release_date = movie.get('release_date', '')
            if release_date:
                match = re.search(r'(\d{4})', str(release_date))
                if match:
                    year = match.group(1)
                    movie_time = f"{year}-01-01"
                else:
                    movie_time = None
            else:
                movie_time = None
            poster = movie.get('cover_url', '')
            actors = ' '.join(movie.get('actors', []))
            movie_score = movie.get('score', 0.0)
            number = movie.get('vote_count', 0)

            # 默认值（API未提供的字段）
            director = "未知导演"
            scriptwriter = "未知编剧"
            language = "未知语言"
            duration = 0
            introduction = "暂无简介"

            if not movie_id:
                fail_count += 1
                fail_titles.append(name)
                print(f"跳过：无 ID 的电影 {name}")
                continue

            # 插入 SQL（字段顺序与表定义一致）
            sql = """
                INSERT INTO myapp_movie (movie_id, name, director, scriptwriter, actors,
                    type, region, language, movie_time, duration, introduction, poster,
                    movie_score, number)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """
            cur.execute(sql, (
                movie_id, name, director, scriptwriter, actors,
                types, region, language, movie_time, duration,
                introduction, poster, movie_score, number
            ))
            conn.commit()
            success_count += 1
            if success_count % 100 == 0:
                print(f"已插入 {success_count} 条...")
        except pymysql.err.IntegrityError as e:
            # 唯一键冲突（理论上已去重，但保留以防万一）
            conn.rollback()
            fail_count += 1
            title = movie.get('title', '未知电影')
            fail_titles.append(title)
            print(f"插入失败（唯一冲突）：{title}，错误：{e}")
        except Exception as e:
            conn.rollback()
            fail_count += 1
            title = movie.get('title', '未知电影')
            fail_titles.append(title)
            print(f"插入失败：{title}，错误：{str(e)[:100]}")

    print("\n===== 插入统计 =====")
    print(f"去重后待插入数据量：{len(deduped_list)}")
    print(f"成功插入：{success_count}")
    print(f"插入失败：{fail_count}")
    if fail_titles:
        print(f"失败电影（前10个）：{fail_titles[:10]}")


# ========== 4. 主执行流程 ==========
if __name__ == '__main__':
    movie_data = parse_movie_data()
    insert_to_db(movie_data)
    cur.close()
    conn.close()
    print("\n===== 操作完成 =====")