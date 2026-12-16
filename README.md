# 毛毛打字桌宠

![打字动作预览](preview.gif)

毛毛会跟着你敲键盘，视线随鼠标移动。桌宠使用 GTK 3 和 Cairo 绘制，交互灵感来自 [KuroCat](https://github.com/chanke17/KuroCat)。

## 安装与启动

已在 Ubuntu 22.04 的 X11 桌面上测试。需要开启桌面合成，暂不支持 Wayland。运行 `echo "$XDG_SESSION_TYPE"` 可查看当前会话类型。

```sh
sudo apt install git python3-gi python3-gi-cairo python3-cairo gir1.2-gtk-3.0 libxi6 libx11-6
git clone https://github.com/Olg1erdzz/maomao.git
cd maomao
./maomao.py
```

桌宠默认出现在主屏右下角。再次运行可将已有窗口移回该位置。

## 操作

- 在其他应用中打字，毛毛会按标准 Xorg 键盘的左右分区敲击。小键盘是简化布局，亮起的键位仅示意动作。同侧多个键共用一只手。
- 鼠标移动时视线跟随，左键轻点会笑，按住拖动可挪位置。停止打字约一分钟会打盹，敲键可唤醒。
- 滚轮缩放。右键菜单可选择尺寸、回到右下角、切换视线跟随、关闭或重新打开打字联动、退出。
- 开启打字联动时，程序会通过 XInput2 接收整个 X11 会话的按键按下和松开事件，包括在密码框中输入时。仅在内存中维护动作状态，不解析文本，不写按键日志，不联网。关闭联动即断开该事件连接。
- 未设置开机自启。退出后尺寸和位置恢复默认值。

## 文件

`artwork.py` 绘制图层，`input_x11.py` 接收事件，`maomao.py` 管理动作和 GTK 窗口。运行 `/usr/bin/python3 preview.py` 可重新生成预览图和图标，需要额外安装 python3-pil。
