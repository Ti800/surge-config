# surge-config

Surge 的规则列表和模块，供配置以远程 URL 引用（Surge tvOS 不支持本地外部资源）。

- `Lists/` — 规则集。`Learned-*.list` 由 surge-rules-learner 每天生成，自动同步。
- `Modules/` — 模块及脚本。模块文件本身由各设备从 iCloud 加载，`script-path` 指向本仓库 raw 地址。

源头在 iCloud 的 Surge 目录，本仓库是镜像：改动在 iCloud 里做，再运行 `./sync.sh` 推送。
Profiles（含密钥和订阅地址）不在本仓库。

引用格式：`https://raw.githubusercontent.com/Ti800/surge-config/main/Lists/<name>.list`
