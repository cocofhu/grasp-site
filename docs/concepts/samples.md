# Grasp 概念漫画 · 三篇审阅稿

## 为什么需要沙箱？

AI 改代码时会真的读写文件、安装依赖、执行命令。Grasp 为每次独立运行准备一个沙箱，让这些操作先落在这次任务的项目副本和进程上。这样，两项任务即使改同一份源代码，也可以分别试错。同一次运行的测试会读到刚改过的文件。

### 第一格

DeepSeek 和 Claude 分别拿到同一个项目的工作副本。

> 你加导出，我改筛选。改的是同一张订单页，删错文件会怎样？

### 第二格

Claude 在自己的工作台删错了文件，DeepSeek 手里的另一份仍然完好。

> 我删了导出工作区的文件。看，你那份还在！两个沙箱各有一份副本。

### 第三格

Claude 在原工作台恢复文件，测试显示通过。

> 我在自己的副本里撤销，再跑测试。通过以后，把改动交给你审。

这个隔离对沙箱里的文件和进程生效。如果给任务配置了能推送 Git 或写数据库的凭据，它仍能修改对应的外部资源。

[Grasp 的沙箱生命周期](https://cocofhu.github.io/grasp-site/help/sandbox-lifecycle/)

[在线阅读](https://cocofhu.github.io/grasp-site/concepts/q-why-sandbox/) · [查看完整配字图](https://cocofhu.github.io/grasp-site/assets/concepts/q-why-sandbox.png)

## E2B 沙箱是什么？

E2B 是为 AI 提供隔离运行环境的服务。一个 E2B 沙箱就是一台按需启动的 Linux 微型虚拟机，有自己的内核和文件系统。选用 E2B 后，Grasp 通过网关按模板启动这台机器，AI 在里面读写项目、执行命令和跑测试，你在浏览器里查看结果。

### 第一格

DeepSeek 在自己的笔记本上启动任务。

> 我在浏览器点了运行。E2B 给这次任务准备的是什么？

### 第二格

模板旁的一台独立虚拟机里，Claude 用终端处理项目文件。

> 一台独立的 Linux 虚拟机！模板预装了工具，我在这里改代码、跑测试。

### 第三格

DeepSeek 在自己的浏览器导出两行订单，Claude 的应用仍在远端运行。

> 应用在沙箱里跑。我在自己的浏览器点导出，下载的表里正好两行。

Grasp 可以按配置暂停空闲的 E2B 沙箱。原生暂停会保存磁盘和进程内存，恢复后可以接着工作，之前的网络连接需要重新建立。

[E2B 对沙箱和模板的定义](https://docs.e2b.dev/) · [在 Grasp 中部署 E2B](https://cocofhu.github.io/grasp-site/help/deploy-e2b/)

[在线阅读](https://cocofhu.github.io/grasp-site/concepts/q-e2b-sandbox/) · [查看完整配字图](https://cocofhu.github.io/grasp-site/assets/concepts/q-e2b-sandbox.png)

## 沙箱一直「准备中」，怎么找出卡在哪一步？

先在运行详情里看启动时间，再到网关日志里找同一次启动。有沙箱 ID 时，用 `sandbox_id` 筛选。找到最后成功的一步，再读下一步的第一条错误。比如 E2B 已经开好机器，下载运行时包却报 `Could not resolve host`，就先核对下载地址，再检查沙箱能否解析这个域名。

### 第一格

Grok 对着一直转圈的屏幕想重启。Kimi 指向这次运行的日志。

> 还在准备。要重启吗？

> 先记下启动时间，去网关日志找这一次。

排障示例 · 运行详情

```text
状态：准备中
等待就绪的默认上限：20 分钟
```

### 第二格

Kimi 对照实例记录，用手指点出下载日志中最早的一行错误。

> 实例开起来了。下载包时说「无法解析主机名」，先查域名。

E2B 引导日志 · 错误示例

```text
curl: (6) Could not resolve host: runtmie.example.test
```

### 第三格

Grok 将错误里的域名和部署配置逐字对照，找到了拼反的两个字母。

> 找到了！下载地址把 runtime 拼成了 runtmie。

对照部署中约定的地址 · 示例

```text
runtmie.example.test → runtime.example.test
```

### 第四格

Kimi 在沙箱里验证域名解析，Grok 在另一台电脑确认新运行已经就绪。

> 地址改好后，沙箱里能查到它了。再开一次运行，已经就绪。

在沙箱里验证 · 请换成实际域名

```text
getent hosts runtime.example.test
新运行：就绪
```

### 启动时还可能看到的错误

- `ImagePullBackOff`　Kubernetes 还没拉到镜像。打开该 Pod 的事件，按具体报错查镜像名称、拉取权限或镜像仓库连通性。
- `grasp-bootstrap` · `MANIFEST`　脚本已经收到了下载内容，但它不是预期的压缩包，或包里缺少清单。核对下载地址实际返回的文件和 Grasp 提供的运行时包。

Compose 部署可以从 `docker compose logs gateway` 查起。E2B 的引导脚本报错退出时，网关会尝试附上 `/run/grasp-e2b/bootstrap.log` 的末尾 20 行。

[查看 Grasp 分阶段排障说明](https://cocofhu.github.io/grasp-site/help/troubleshooting/#diagnose)

[在线阅读](https://cocofhu.github.io/grasp-site/concepts/questions/448/) · [查看完整配字图](https://cocofhu.github.io/grasp-site/assets/concepts/questions/448.webp)
