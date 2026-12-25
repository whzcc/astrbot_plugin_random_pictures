# Random Pictures 2.0

使用 `/抽明信片` 随机发送图片及介绍。

在 AstrBot 插件数据目录 random_pictures/pictures 下放置 JPG、JPEG、PNG 或 WebP 图片，文件名无需连续编号。可创建 info.json，键为文件名（含或不含扩展名），值为介绍文字，例如 `{"1":"广州的夕阳"}`。若未提供用户图片，回退至仓库内的示例图片。

原有 pictures 目录自定义素材建议复制到插件数据目录，避免更新覆盖。采用内存 JPEG 发送，不依赖 HTML 渲染或公共图片服务。

面向 AstrBot 4.30.5；其他版本与实际消息平台仍需验证。
