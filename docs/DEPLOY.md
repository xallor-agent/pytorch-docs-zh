# 网站发布与回滚

[教程首页](https://pytorch.xallor.com/tutorials/) · [文档首页](https://pytorch.xallor.com/docs/2.16/) · [C++ API 首页](https://pytorch.xallor.com/cppdocs/) · [发布记录](https://github.com/xallor-agent/pytorch-docs-zh/actions/workflows/deploy.yml)

## 日常发布

上游发布标签和教程提交只触发[增量更新流程](UPGRADE.md)。完成翻译、构建和逐页评审后，将原文快照清单 `sources.lock.json`、译稿、必要的静态资源和验收记录一起合入 `main`。原始快照保存在按内容摘要寻址、由锁文件固定并校验的 Release 资产中。

1. 面向 `main` 的 PR 只运行[工作流](../.github/workflows/deploy.yml)的只读检查 `verify`，按 `sources.lock.json` 下载并校验原文资产，从当前提交构建站点并验证正文、搜索目录、规范网址、站点地图和内部链接。PR 运行页的 `pytorch-docs-zh` 是待审站点，解压后访问 `tutorials/index.html`、`docs/2.16/index.html` 或 `cppdocs/index.html`。
2. 构建输入合入 `main` 后重新构建。只改 README 不发布。`publish` 只接收本次通过验证的产物，在 `production` 上生成仅含 `site/` 的新提交。提交说明记录源码 SHA；[离线下载](https://github.com/xallor-agent/pytorch-docs-zh/archive/refs/heads/production.zip)与 ECS 来自同一分支。
3. ECS 每 5 分钟查询一次本仓库的 `production` 提交号。仅在版本变化时下载，解出 `site/` 到新目录。服务器不执行提交中的脚本，GitHub 无需保存 ECS 登录凭证。
4. 发布脚本原子切换 `current`，通过 HTTPS 检查提交号、教程首页、C++ API 首页、文档版本首页和版本清单。失败时切回旧目录，成功时保留上一版为 `previous`。工作流再从公网核对[线上提交号](https://pytorch.xallor.com/deployed-revision.txt)、版本清单、教程首页、C++ API 首页和各版本文档首页。

## 多版本站点

文档路径与官方一致：当前文档位于 `/docs/2.16/`，归档文档位于 `/docs/<version>/`，教程保持官方无版本化的 `/tutorials/`，C++ API 保持官方无版本化的 `/cppdocs/`。版本根地址由站点根 [versions.json](../versions.json) 声明，归档条目必须用 40 位提交号固定在 `ref`。发布工作流在 PR 和 `main` 上验证当前文档、当前教程、共享 C++ API 与全部归档文档，只有 `main` 的验证结果才会写入 `production`。每个版本目录以及共享的教程、C++ API 目录至少包含首页、搜索和 `sitemap.xml`，切换器按 PyData 主题逻辑在 `/docs/<version>/` 之间保留当前页面路径。

更新归档时，先在对应 `release/<version>` 分支完成翻译和验收，再在 `main` 更新 [versions.json](../versions.json) 中的固定提交号并运行发布工作流；release 分支的普通提交不会自动改变线上归档。归档发布只包含官方有版本概念的文档，不复制旧教程。在 Actions 中手动运行发布工作流时同样选择 `main`。如果公网检查超时，先对照线上提交号与 `production` 的发布提交号（不同于 `main` 的源码提交号），再查 ECS 日志。公网检查失败不会自动撤回已推进的分支。

## ECS 配置

静态站点复用现有 HTTPS 网关。独立的 [Nginx 容器](../deploy/compose.yml)只读挂载发布目录，仅在网关网络监听 8080。更新页面无需重启容器。服务器配置由管理员维护，修改 `deploy/` 后需单独安装并验证。

- `/etc/pytorch-docs/`：来自 [deploy/](../deploy/) 的配置和脚本，归 root 所有。两个脚本需可执行。网关将 `gateway.conf` 和 `tls/` 分别只读挂载到 `/etc/nginx/conf.d/pytorch.conf` 和 `/etc/nginx/pytorch/`。
- `/srv/pytorch-docs/`：由无登录权限的 `pytorch-docs` 用户管理，含以公开 HTTPS 仓库为 origin 的裸仓库 `repo.git`、`public/releases/` 和切换用的符号链接。首次启动需先准备可访问的站点和证书。
- `/etc/systemd/system/pytorch-docs.{service,timer}`：安装同名文件，执行 `systemctl daemon-reload` 后用 `systemctl enable --now pytorch-docs.timer` 启用。
- Certbot 通过网关的 `/var/www/certbot` 完成验证。`certbot.timer` 负责续期，`/etc/letsencrypt/renewal-hooks/deploy/pytorch-docs` 指向 [renew.sh](../deploy/renew.sh)，更新证书并检查、重载网关。

```bash
docker compose -f /etc/pytorch-docs/compose.yml ps
systemctl list-timers pytorch-docs.timer certbot.timer
journalctl -u pytorch-docs.service -n 30 --no-pager
curl -fsS https://pytorch.xallor.com/deployed-revision.txt
```

## 临时回滚

先暂停定时器，确认没有正在运行的发布任务且 `previous` 存在。回滚后检查线上提交号和首页。

```bash
systemctl stop pytorch-docs.timer
systemctl is-active pytorch-docs.service
readlink /srv/pytorch-docs/public/previous
runuser -u pytorch-docs -- /etc/pytorch-docs/publish.sh rollback
```

在 `main` 修复或撤销有问题的提交。等发布检查通过、`production` 指向修复版后，再执行 `systemctl start pytorch-docs.timer` 和 `systemctl start pytorch-docs.service`。提前恢复会再次发布有问题的版本。
