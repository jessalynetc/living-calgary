# 在自己的 Mac 上运行 Living Calgary

这份说明写给不是工程师的人，一步一步照着做即可。每一个灰色方框里的内容，都是要**复制、粘贴到「终端」(Terminal)，然后按回车**的指令。

> 只在自己电脑上运行，不会放到任何公开网址。不要把它部署到 Vercel 或其他公开服务（LC-019 / LC-027：City 尚未书面确认 OGL；LC-030：飞机数据公开使用需要 adsb.fi 许可）。

所需时间：第一次约 30–60 分钟，其中大部分是下载和等待。之后每次启动只要 1 分钟。

---

## 0. 打开「终端」

按 `⌘ + 空格`，输入 `Terminal`，按回车。之后所有指令都贴在这个窗口里。

## 1. 安装 Homebrew（Mac 的软件安装工具）

如果以前装过，可以跳过这一步。

```
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```

过程中会要求输入你的 Mac 登录密码。输入时屏幕上不会显示字，这是正常的。安装完成后，屏幕最后会提示你再执行两行 `echo ... >> ~/.zprofile` 和 `eval ...` 的指令，照着复制执行。

## 2. 安装需要的工具

```
brew install git node@22 python@3.12 gdal
```

- `git`：下载程序代码
- `node@22`：运行网站和服务器
- `python@3.12` 和 `gdal`：烘焙地图（处理 City 的 3D 建筑和地形数据）

让终端找得到 Node 22：

```
echo 'export PATH="$(brew --prefix node@22)/bin:$PATH"' >> ~/.zprofile && source ~/.zprofile
```

检查版本（应看到 `v22.…`）：

```
node --version
```

## 3. 下载程序代码

```
cd ~ && git clone https://github.com/jessalynetc/living-calgary.git && cd living-calgary
```

如果要看还没合并的分支（例如 PR #7 或这次修雪的 PR），再执行（把分支名换成 PR 页面上写的那个）：

```
git checkout phase-2a/calgary-character
```

安装网站需要的组件：

```
npm install
```

## 4. 准备 Python 环境（烘焙用，只需做一次）

```
"$(brew --prefix python@3.12)/bin/python3.12" -m venv ~/living-calgary/.geo/venv-calgary
```

```
~/living-calgary/.geo/venv-calgary/bin/pip install "numpy<2" "scipy<1.14" pyproj -r ~/living-calgary/tools/bake/requirements.txt
```

```
~/living-calgary/.geo/venv-calgary/bin/pip install "gdal==$(gdal-config --version)"
```

最后一行如果出错，通常是版本对不上，把错误信息贴给 Claude 即可。

## 5. 抓数据并烘焙地图（第一次约 10–30 分钟）

这一步会从 City of Calgary 开放数据、OpenStreetMap、Overture 下载原始数据（存在 `.geo/` 文件夹，不会上传到 Git），然后做成网页用的地图图块（`web/public/city`）。

```
cd ~/living-calgary && CITY=calgary CALGARY_VENV=$HOME/living-calgary/.geo/venv-calgary npm run bake
```

看到最后一行类似 `calgary baked into …/web/public/city` 就成功了。下载过的文件会保留，再烘焙一次会快很多。

## 6. 建立网站

```
cd ~/living-calgary && CITY=calgary npm run build
```

## 7. 启动

**不开飞机：**

```
cd ~/living-calgary && CITY=calgary PORT=8787 npm start
```

**开飞机（只供个人观看）：**

```
cd ~/living-calgary && CITY=calgary PORT=8787 CALGARY_AIRCRAFT_PERSONAL=1 npm start
```

看到 `Living Calgary server on http://localhost:8787` 后，打开浏览器（Chrome 或 Safari）进入：

http://localhost:8787

第一次打开要等 10–30 秒，地图才会载入。

停止：回到终端按 `Control + C`。

## 8. 之后每次再运行

只需要第 7 步。如果程序代码有更新：

```
cd ~/living-calgary && git pull && npm install && CITY=calgary npm run build
```

然后再执行第 7 步。**每次重新 build 之后都要重启服务器**（`Control + C`，再执行一次启动指令），否则看到的还是旧版本。

## 常见问题

| 情况 | 处理 |
|---|---|
| `command not found: brew` | 第 1 步最后两行没执行，重开终端再试 |
| `node --version` 不是 v22 | 重新执行第 2 步的 `echo … ~/.zprofile` 那行，再开一个新终端 |
| 烘焙时 `No module named osgeo` | 第 4 步最后一行（`gdal`）没成功 |
| 烘焙时提示 `web/public/city holds tiles for boston` | 先把 `web/public/city` 文件夹改名或移走，再烘焙 |
| 浏览器打开是空白 | 等半分钟；或按 `⌘ + Shift + R` 重新整理 |
| 画质：右上角「设置」→ Rendering | 有独立显卡的电脑可选 `high`，会有阴影和环境光遮蔽 |

## 需要说明的事实

- 天气来自 ECCC 机场观测站（离市中心 8.6 km）。该站不报告云量和能见度，所以下雪时的阴天、降雪强度和能见度是**推算值**（见 `cities/calgary/registry/sources.json`）。
- CTrain 是按时刻表推算的位置，标示为 "Scheduled, not live"。
