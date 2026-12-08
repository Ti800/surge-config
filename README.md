# surge-config

Surge 的规则列表和模块，供配置以远程 URL 引用（Surge tvOS 不支持本地外部资源）。

- `Lists/` — 规则集。`Learned-*.list` 由 surge-rules-learner 每天生成，自动同步。
- `Modules/` — 模块及脚本，`script-path` 指向本仓库 raw 地址。各设备用 URL 安装（`surge:///install-module?url=<编码后的 raw 地址>`），iCloud 里不再放模块。

Lists 的源头在 iCloud（learner 写入），Modules 的源头是本仓库。改完运行 `./sync.sh` 推送；已安装的模块在 Surge 里点「更新」或等自动更新。
Profiles（含密钥和订阅地址）不在本仓库。

引用格式：`https://raw.githubusercontent.com/Ti800/surge-config/main/Lists/<name>.list`
