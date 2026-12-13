# vpngate-jp-sub

日本家宽节点 Mihomo 订阅，由 GitHub Actions 每 3 小时自动刷新。

## 订阅链接

- Raw（推荐，更新最快）: https://raw.githubusercontent.com/hansirhahaha/vpngate-jp-sub/main/vpngate-jp.yaml
- jsDelivr CDN（备用，有缓存延迟）: https://cdn.jsdelivr.net/gh/hansirhahaha/vpngate-jp-sub@main/vpngate-jp.yaml

客户端需 Mihomo 内核 ≥ 1.19.34（如 FlClash 最新版），旧内核不认 OpenVPN 出站。
订阅自动更新间隔建议设为 3 小时以内，导入后在「节点选择」里选「自动切换」。

## 原理

- 节点来源：VPN Gate（筑波大学公开学术项目）志愿者家宽节点，只取日本志愿者，
  剔除 public-vpn 公共中继段（IP 被大量共用、风控重点标记，不算家宽）。
- 生成器 `scripts/build_clash.py` 来自
  [erick-hj010/vpngate-auto-sub](https://github.com/erick-hj010/vpngate-auto-sub)
  （MIT，见 LICENSE），按 ip-api 的 proxy/hosting 判定排位：干净家宽在前，
  机房段剔除。池子 10 个节点，带 url-test 自动测速换班组。
- `scripts/refresh.py` 先拉官方清单，失败时改用每小时同步的公开镜像
  [GeorgeXie2333/vpngate-list-mirror](https://github.com/GeorgeXie2333/vpngate-list-mirror)
  并校验 sha256。刷新失败时保留旧订阅，不覆盖。

## 纪律

流量经陌生人家的电脑出口。重要账号、密码、支付不要走这条线；
注册登录类操作先手动选定一个节点、全程不换 IP。
