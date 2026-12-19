# 商学院合作单位交流与合作管理平台

Vue 3、FastAPI 与 MySQL 实现的合作管理系统。在空白 MySQL 环境依次执行 database 中的脚本。在 server 目录复制 .env.example 为 .env，填写数据库配置并生成独立随机 JWT_SECRET。安装依赖后运行 python run.py。在 web 目录执行 npm ci 和 npm run dev。未附演示数据。

首次启动时设置 INITIAL_ADMIN_PASSWORD，在 server 中执行 python -m tools.init_admin 创建管理员，然后清除该环境变量。

