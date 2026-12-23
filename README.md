# 绩点计算器（网页版）

手机浏览器打开就能用：填入每门课各分项的占比和预测分 → 自动算单科总评、单科绩点、学期 GPA、总 GPA。

## 一、规则（按你们学校）

- 单科绩点：`4 - 3 × (100 - x)² ÷ 1600`（60 ≤ x ≤ 100），x < 60 记 0；
  x=100→4.00，x=60→1.00；**单科绩点保留 2 位小数后再参与加权**
- GPA：`Σ(学分 × 单科绩点) ÷ Σ学分`
- 没填完的分项：只按**已填项归一化**估算，页面标「估算」

## 二、内置课程

| 类别 | 门数 | 学分 | 默认计入 GPA |
|---|---|---|---|
| 专项基础（英语 I 级 3 门 + 计算思维 + C语言 + 心理健康；读写/口语二选一待你勾） | 8 | 15 | ✅ |
| 学科基础（含概率论强化） | 11 | 44 | ✅ |
| 专业核心 | 8 | 27 | ✅ |
| 通识选修（一）～（四） | 4 | 8 | ✅ |
| 专业选修（基础模块 16 + 应用模块 18，含限选） | 34 | — | ❌ 默认不勾 |

不计入（未内置）：公共体育、健康标准测试、军事技能、国家安全教育、军事理论、
职业生涯规划指导、学术英语（进阶 II 级）一组、概率论（非强化）、思政教育课程。

## 三、算进 GPA 的条件

一门课被计入 GPA，要同时满足：

- 勾选了「计入」**并且**至少填了一个分项的分数，**或者**
- 这门课已经「锁定」

学分分母是**动态的**，只统计真正计入的那些课。

## 四、怎么跑起来

```bash
pip install -r requirements.txt
python web/app.py
```

- 电脑浏览器：<http://127.0.0.1:8000>
- 手机浏览器（同一个 WiFi）：`http://<电脑局域网IP>:8000`
  查 IP：Windows `ipconfig` / macOS `ifconfig | grep inet`
- 想保护数据：先 `export APP_PASSWORD=你的口令`（Windows：`set APP_PASSWORD=...`）再启动

## 五、手机上要「一个链接随时能打开」怎么办

网页版本身没问题，缺的只是「让这个服务一直在线」。两条路：

1. **部署到免费云**（推荐）→ 得到一个永久 https 链接，手机点开即用，电脑不用开
   - Render（免费 Web Service）：仓库推到 GitHub → New Web Service →
     Build `pip install -r requirements.txt`，Start `gunicorn "web.app:app" --bind 0.0.0.0:$PORT`
   - 记得设 `APP_PASSWORD`，不然链接被谁猜到都能看到你的分数
   - ⚠️ 免费实例 15 分钟没人用会休眠，第一次打开要等十几秒；磁盘是临时的，
     重新部署会丢数据 → 记得偶尔「导出 JSON」备份，要恢复就「导入 JSON」
2. **自己电脑 + 内网穿透**（cloudflared / ngrok）→ 不用注册云，但电脑得开着

## 六、目录

```
gpa-app/
├── core/          计算与存储（纯 Python，无依赖）
│   ├── scale.py     绩点公式
│   ├── calc.py      总评 / 绩点 / GPA
│   ├── seed.py      内置课程清单
│   ├── store.py     data/data.json + 自动备份
│   └── normalize.py 数据校验
├── web/
│   ├── app.py       Flask 接口
│   ├── templates/index.html
│   └── static/      app.js  style.css
├── tests/          单元测试
└── data/           data.json + backups/
```

## 七、测试

```bash
python -m unittest discover -s tests -v
```

## 八、注意

- 每次保存都会在 `data/backups/` 留一份带时间戳的备份（保留最近 40 份）
- 锁定：单门课点「锁定整门课」；分项点「确认」也能单独锁住那个分数
- 专业选修课：在卡片左侧勾上「计入」，填了分数才会算进 GPA
