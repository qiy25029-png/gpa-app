# 部署到 Render（免费）· 手把手步骤

> 全程只用到浏览器 + 你电脑终端里两条命令。不需要装 git。

## 0. 准备：把代码弄到电脑上

1. 手机上下载 `gpa-app.zip`（就是我给你那个压缩包）。
2. 用微信文件传输助手 / QQ / 邮件，把 zip 传到电脑。
3. 电脑上解压，得到 `gpa-app/` 文件夹（里面应该有 `core/`、`web/`、`requirements.txt` ……）。

先在电脑上自己跑一次，确认没问题：

```bash
cd gpa-app
pip install -r requirements.txt
python web/app.py
```

浏览器打开 <http://127.0.0.1:8000>，能看到页面、能填分 → 说明没问题，Ctrl+C 停掉。

## 1. 注册 GitHub，把代码传上去

1. 打开 <https://github.com> → 注册（邮箱验证一下）。
2. 右上角 ＋ → **New repository**
   - Repository name：`gpa-app`
   - 选 **Public**（公开仓库；只是代码，不含你的分数）
   - 不要勾任何 Add a README / .gitignore
   - 点 **Create repository**
3. 页面中间有一排小字，找 **uploading an existing file**（上传已有文件）。
4. 把电脑上解压出来的 `gpa-app` 文件夹**整个拖进去**（要包含子文件夹），
   等进度条走完 → 下面直接点 **Commit changes**。
   - ⚠️ 一定要能看出仓库根目录里直接有 `core/` `web/` `requirements.txt`，
     不要出现 `gpa-app/gpa-app/` 这种套了一层的目录（拖错了重来一次即可）。

## 2. 在 Render 上建服务

1. 打开 <https://render.com> → **Sign up** → 选 **Continue with GitHub**（直接授权登录，省事）。
2. 仪表盘右上 **＋ New** → **Web Service**。
3. **Connect to a repository** → 找到 `gpa-app` → Connect。
4. 填这几项：
   - **Name**：随便，如 `my-gpa`
   - **Region**：Singapore（离国内最近）
   - **Build Command**：`pip install -r requirements.txt`
   - **Start Command**：`gunicorn "web.app:app" --bind 0.0.0.0:$PORT`
   - **Instance Type**：**Free**
5. 往下找 **Environment Variables** → **Add Environment Variable**
   - Key：`APP_PASSWORD`
   - Value：你自己定一个口令（别太简单，比如 `gpa-2026-xyz`）
   - 再加一个 Key：`SECRET_KEY`，Value 随便一串随机字符
6. 点 **Deploy Web Service**，等 2–5 分钟。日志最后出现 `Listening at` / `Server started` 就成了。

## 3. 用起来

- 页面上方会给你一个链接：`https://my-gpa-xxxx.onrender.com`
- 手机浏览器打开 → 输入刚才的口令 → 进入。
- 手机浏览器菜单里选 **「添加到主屏幕」**，桌面就有图标，打开是全屏，像 App 一样。
- 之后每次算绩点直接点这个图标，电脑不用开。
- 电脑浏览器也能开同一个链接，数据是同一份。

## 4. 必须知道的三件事

1. **免费实例会休眠**：15 分钟没人访问就睡着，下次打开要等 30–60 秒才出来，别以为挂了。
2. **免费磁盘是临时的**：重新部署 / 平台维护会清空 `data.json`。
   → 所以每次算完新的，到页面最下面点 **「导出 JSON」** 存一份到手机。
   → 换机器或数据没了，点 **「导入 JSON」** 选那个文件就回来了。
3. **一定要设 APP_PASSWORD**：链接在公网上，不设口令谁拿到地址都能看你的分数。

## 5. 如果 onrender.com 在国内打不开 / 太慢

换 **PythonAnywhere**（免费、能上传文件、不用 GitHub）：

1. 注册 <https://www.pythonanywhere.com>（免费账号）。
2. **Files** → 上传 `gpa-app.zip` → 在 **Consoles → Bash** 里 `unzip gpa-app.zip`。
3. **Web** → **Add a new web app** → **Flask** → Python 3.10 → 选 **Manual configuration**。
4. 编辑 WSGI 配置文件，把里面内容换成：

```python
import sys
sys.path.insert(0, "/home/你的用户名/gpa-app")
from web.app import app as application
```

5. 到该页的 **Environment variables** 里加 `APP_PASSWORD=你的口令`，点 **Reload**。
6. 你的链接就是 `https://你的用户名.pythonanywhere.com`。

> 也可以买一台国内学生机（腾讯云/阿里云轻量，学生价十几块一月），
> 上面 `git clone` + `python web/app.py` 或 gunicorn + nginx 都行，最稳，但要花钱。
