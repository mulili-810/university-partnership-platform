# 商学院合作单位交流与合作管理平台

**University partnership management**

［vue3］ ［fastapi］ ［mysql］ ［sqlalchemy］

合作单位可以提交申请、发布资源和登记成果，管理员可在后台审核申请。

A Vue 3 client and a FastAPI service manage partner organizations, applications, shared resources and outcomes. The screenshot shows the local login page.

![平台登录页 · Local login screen](docs/login.png)

## 本地运行 · Quick start

在空白 MySQL 环境依次执行 database 下的 SQL 脚本。将 server/.env.example 复制为 server/.env，填入数据库配置和至少 32 字符的随机 JWT_SECRET。首次初始化时通过环境变量设置 INITIAL_ADMIN_PASSWORD，创建管理员后清除该变量。

Initialize MySQL with the numbered SQL scripts. Configure the local environment as described above and run the API and client in separate terminals.

~~~sh
cd server
python -m pip install -r requirements.txt
python -m tools.init_admin
python run.py
~~~

~~~sh
cd web
npm ci
npm run dev
~~~

## 使用说明 · Notes

访问 http://localhost:5173 。前端开发服务器将 /api 请求代理至 127.0.0.1:8000。

The Vite build and login page were checked locally. Database-backed workflows still require a configured server. Keep credentials out of version control.
