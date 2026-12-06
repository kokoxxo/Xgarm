# Xgarm iOS / GitHub IPA 构建

Xgarm 基于 Telegram 官方公开的 iOS 源码。首版修改了应用显示名称、主图标、Bundle ID 和 URL scheme，并关闭聊天记录、News 信息流和搜索结果里的赞助内容入口。应用仍连接 Telegram 服务，需要你自己的 Telegram API 参数。

## 在 GitHub 上打包

1. 打开 [my.telegram.org/apps](https://my.telegram.org/apps)，创建应用并取得自己的 `api_id` 和 `api_hash`。
2. 在 Xgarm 仓库打开 **Settings → Secrets and variables → Actions → New repository secret**，分别添加 `TELEGRAM_API_ID` 和 `TELEGRAM_API_HASH`。不要把它们写进公开源码或 Issue。
3. 打开仓库的 **Actions → Build Xgarm IPA → Run workflow**。流程先验证配置，通过后才分配 macOS 编译机器。
4. 等待工作流成功，在该次运行页面下方的 **Artifacts** 下载 `Xgarm-unsigned-编号`，解压得到 `Xgarm-unsigned.ipa`、SHA256 和构建信息。

默认 Bundle ID 是 `com.xgarm.messenger`，如需调整，在 Actions 的 Variables 中设置 `XGARM_BUNDLE_ID`。工作流使用 `xcode-27` ARM64 机器，并严格选择 `versions.json` 指定的 Xcode 27.1。首次编译需下载大量依赖，实际时间与可用磁盘取决于 GitHub 机器；工作流最长运行 6 小时。依赖上游固定版本，不自动切换到其他 Xcode。

这份 IPA **未签名，安装前需要自行签名**。可使用适合你设备的签名/侧载工具与自己的 Apple 账户或证书；应用扩展、共享 App Group 等权限也需由签名工具正确处理。免费签名和不同工具可能限制扩展、推送或安装有效期。未签名构建不包含 Apple 推送签名配置；需要完整推送能力时，应使用自己团队的证书和匹配的描述文件重新构建。

工作流只保存下载产物 14 天。IPA 中包含运行应用必须的 API 参数；请按自己的分发范围管理产物。云端只上传最终产物和不含 API 参数的构建清单，不上传配置文件或 Bazel 缓存。

## 在 Mac 上自行编译

需要 `versions.json` 指定的 Xcode。先导出自己的 `TELEGRAM_API_ID`、`TELEGRAM_API_HASH`，然后运行：

```sh
python3 build-system/xgarm/configure.py --output build-input/xgarm-configuration.json
python3 -u build-system/Make/Make.py \
  --bazelUserRoot="$HOME/xgarm-bazel" \
  build \
  --configurationPath=build-input/xgarm-configuration.json \
  --unsigned \
  --configuration=release_arm64 \
  --buildNumber=1 \
  --outputBuildArtifactsPath=build-output
python3 build-system/xgarm/package.py --artifacts build-output
```

若已有自己的 Apple 证书与描述文件，复制 `build-system/xgarm-development-configuration.template.json` 到 `.gitignore` 中指定的本地配置文件，填写自己的 API 参数和真实 Team ID，使用上游的 `--codesigningInformationPath` 签名构建；它与 `--unsigned` 互斥。

## 验证范围与开源

构建流程验证产物是 ARM64 iPhone IPA，并核对 Xgarm 名称和 Bundle ID。自动检查不能替代真机登录、聊天、广告入口及签名安装验证。本地 Windows 环境无法运行 Xcode 或 iOS 模拟器，不能据此声称 IPA 已编译或真机运行已通过。

保留上游许可证；向他人提供修改后的应用时，应依上游许可证提供对应源码。Xgarm 是第三方客户端，与 Telegram 官方应用有不同名称和主图标。
