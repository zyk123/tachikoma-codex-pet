# 塔奇克马 Codex 宠物

这是一个可被 Windows 版 Codex 原生读取的自定义宠物包。角色采用蓝色多足思考战车造型，包含 Codex v2 宠物所需的 11 行动画状态和 16 个朝向帧。

## 一键安装

1. 右键 `install.ps1`，选择“使用 PowerShell 运行”；或在本目录打开 PowerShell，执行：

   ```powershell
   powershell -ExecutionPolicy Bypass -File .\install.ps1
   ```

2. 在 Codex 打开“设置 → 个性化 → 宠物”。
3. 点击“刷新”，选择“塔奇克马 Tachikoma”，然后点击“唤醒宠物”。

安装目标为：

```text
%USERPROFILE%\.codex\pets\tachikoma\
├── pet.json
└── spritesheet.png
```

也可以不运行脚本，手动把整个文件夹复制到上述位置。

## 技术规格

- 精灵表版本：2
- 图片尺寸：1536 × 2288 px
- 网格：8 列 × 11 行
- 单帧：192 × 208 px
- 格式：PNG（透明背景）

## 重新生成精灵表

仓库附带 `build_pet.py`。它会从角色源图移除连通的浅色背景，并生成符合 Codex 尺寸要求的动画帧表。

```powershell
python .\build_pet.py .\tachikoma-source.png --output .\spritesheet.png
```

## 说明

这是供个人使用的非官方同人宠物包，与 OpenAI、Production I.G、士郎正宗或《攻壳机动队》权利方无关。请勿将素材用于商业用途或冒充官方内容。
