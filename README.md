# Movie 电影推荐系统

Movie 是一个基于 Django 的电影推荐 Web 项目，包含电影展示、用户注册登录、收藏评论、电影数据入库、以及基于用户协同过滤的推荐功能。

本项目已经完成基础安全改造：敏感配置统一通过 `.env` 环境变量读取，避免将 Django `SECRET_KEY`、数据库密码等信息硬编码到代码中。

## 1. 技术栈

### 后端

- Python 3.9.25
- Django 3.2.25
- Django REST framework 3.14.0
- MySQL
- mysqlclient 2.2.7
- PyMySQL 1.1.1

### 搜索相关依赖

项目依赖文件中包含搜索相关库：

- django-haystack 3.3.0
- elasticsearch 8.19.3
- elasticsearch-dsl 8.15.4
- elastic-transport 8.17.1

当前 `myapp/search_indexes.py` 中 Haystack 相关代码处于注释状态。如果后续启用全文搜索，需要进一步配置 `HAYSTACK_CONNECTIONS` 与 Elasticsearch 服务。

### 其他

- requests 2.32.5
- python-dotenv 1.0.1

## 2. 项目功能

- 用户注册、登录、退出
- 电影首页展示
- 电影分类筛选
- 电影详情页
- 用户评论
- 用户收藏
- 推荐电影展示
- 电影数据解析与写入数据库
- 基于用户协同过滤的推荐数据生成
- 图片代理加载
- 环境变量安全配置

## 3. 项目目录结构

```text
movie/
├── clean.py                  # 数据清理脚本
├── manage.py                 # Django 管理入口
├── requirements.txt          # Python 依赖文件
├── README.md                 # 项目说明文档
├── movie/                    # Django 项目配置目录
│   ├── settings.py           # 项目配置，读取 .env
│   ├── urls.py               # 主路由
│   ├── asgi.py
│   └── wsgi.py
├── myapp/                    # 核心业务应用
│   ├── models.py             # 数据模型
│   ├── views.py              # 视图逻辑
│   ├── urls.py               # 应用路由
│   ├── pagination.py         # 分页工具
│   └── search_indexes.py     # 搜索索引配置，当前主要为预留
├── spiders/                  # 数据采集与入库脚本
│   ├── get.py
│   ├── sql.py                # 解析 ur.txt 并写入数据库
│   └── ur.txt                # 原始电影数据
├── static/                   # 静态资源
├── templates/                # HTML 模板
└── userrec.py                # 基于用户协同过滤的推荐脚本
```

## 4. 环境要求

建议环境：

```text
Python 3.9.25
MySQL 8.x 或兼容版本
pip 26.0.1+
```


## 5. 安装依赖

```bash
pip install -r requirements.txt
```


## 6. 环境变量配置

项目根目录提供了 `.env.example`，请复制为 `.env`：

Windows CMD：

```cmd
copy .env.example .env
```

PowerShell：

```powershell
Copy-Item .env.example .env
```

macOS / Linux：

```bash
cp .env.example .env
```

然后编辑 `.env`：

```env
DJANGO_SECRET_KEY=change-me
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=127.0.0.1,localhost

DB_ENGINE=django.db.backends.mysql
DB_NAME=django_movie
DB_USER=root
DB_PASSWORD=change-me
DB_HOST=localhost
DB_PORT=3306
```

变量说明：

| 变量名 | 说明 | 示例 |
| --- | --- | --- |
| DJANGO_SECRET_KEY | Django 密钥 | change-me |
| DJANGO_DEBUG | 是否开启调试模式 | True |
| DJANGO_ALLOWED_HOSTS | 允许访问的主机名，英文逗号分隔 | 127.0.0.1,localhost |
| DB_ENGINE | Django 数据库后端 | django.db.backends.mysql |
| DB_NAME | 数据库名 | django_movie |
| DB_USER | 数据库用户名 | root |
| DB_PASSWORD | 数据库密码 | change-me |
| DB_HOST | 数据库主机 | localhost |
| DB_PORT | 数据库端口 | 3306 |

安全提醒：
- 生产环境请设置 `DJANGO_DEBUG=False`。
- 生产环境请使用强随机 `DJANGO_SECRET_KEY`。

## 7. 数据库初始化

### 7.1 创建数据库

进入 MySQL 后执行：

```sql
CREATE DATABASE django_movie CHARACTER SET utf8mb4 COLLATE utf8mb4_general_ci;
```

### 7.2 执行迁移

```bash
python manage.py migrate
```

### 7.3 创建管理员账号

```bash
python manage.py createsuperuser
```

## 8. 启动项目

```bash
python manage.py runserver
```

默认访问：

```text
http://127.0.0.1:8000/
```

Django Admin：

```text
http://127.0.0.1:8000/admin/
```

## 9. 数据导入脚本

数据入库脚本：

```bash
python spiders/sql.py
```

脚本逻辑：

1. 读取 `spiders/ur.txt` 或默认数据文件
2. 解析电影字段
3. 按电影 ID 去重
4. 写入 `myapp_movie` 表

注意：

- 数据库连接信息来自 `.env`。
- 执行前请确保数据库已创建并完成迁移。
- 如果数据格式变化，需要同步调整解析逻辑。

## 10. 推荐算法脚本

推荐脚本：

```bash
python userrec.py
```

脚本逻辑：

1. 从 `myapp_comment` 表读取用户评分数据
2. 生成本地 `rating.csv`
3. 基于用户协同过滤计算相似用户
4. 生成推荐电影列表
5. 写入 `Rec` 推荐表

说明：

- 推荐逻辑依赖已有用户评论评分数据。
- 如果评论数据为空，推荐结果也可能为空。


## 11. 常见问题

### 11.1 安装 mysqlclient 失败

Windows 下如果安装失败，可以先升级 pip：

```bash
python -m pip install --upgrade pip setuptools wheel
```

然后重新安装：

```bash
pip install mysqlclient==2.2.7
```

如果仍失败，建议使用 Conda 环境安装 MySQL 相关依赖，或检查本机是否具备 C++ 编译环境。

### 11.2 数据库连接失败

检查以下配置：

- MySQL 服务是否启动
- `.env` 中 `DB_HOST` 是否正确
- `.env` 中 `DB_PORT` 是否正确
- `.env` 中 `DB_USER` 和 `DB_PASSWORD` 是否正确
- 数据库 `django_movie` 是否存在

### 11.3 修改 `.env` 后不生效

请重启 Django 服务：

```bash
python manage.py runserver
```

`.env` 文件只在进程启动时加载，修改后需要重启。