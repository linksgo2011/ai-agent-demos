下面给你一份**工程级可落地的 Markdown 规格文档**，可以直接交给 AI 编程工具实现。重点是把“像素风生成”从**不稳定的 Prompt**，变成**稳定的 Pipeline**。

---

# RPG 日式像素风人像生成系统规格（Pixel Avatar Pipeline Spec）

## 1. 目标（Goal）

将输入人像图片转换为：

* 日式 JRPG 风格（类似 Chrono Trigger / Final Fantasy VI）
* 严格像素画（true pixel art）
* 每个像素块 = 10x10 实际像素
* 每个块 **单一颜色（无子像素）**
* 块与块之间有 **黑色边框（grid）**
* 风格统一、可批量生成

---

## 2. 总体架构（Pipeline）

```
Input Image
   ↓
[Step 1] 人像预处理（对齐 / 裁剪）
   ↓
[Step 2] AI 风格生成（低分辨率像素图）
   ↓
[Step 3] 像素清洗（去子像素 / 颜色量化）
   ↓
[Step 4] 最近邻放大（×10）
   ↓
[Step 5] 网格叠加（黑色边框）
   ↓
Output Image（最终结果）
```

---

## 3. 输入规范（Input Spec）

* 格式：JPG / PNG
* 推荐尺寸：≥ 512x512
* 内容：

  * 单人正脸或轻微侧脸
  * 光线清晰
* 可选参数：

```json
{
  "style": "jrpg_pixel",
  "pixel_size": 10,
  "base_resolution": 64,
  "palette_size": 32,
  "grid_color": "#000000",
  "grid_width": 1
}
```

---

## 4. Step 1：人像预处理

### 目标

统一输入，避免生成偏移

### 操作

* 人脸检测（可选：MediaPipe / OpenCV）
* 裁剪为正方形（居中人脸）
* Resize → 512x512

---

## 5. Step 2：AI 像素风生成（核心 Prompt）

### 分辨率

* 强制输出：`32x32` 或 `64x64`

---

### Prompt（固定版）

```
Japanese JRPG pixel art portrait, SNES era style, strict consistent sprite style,
true pixel art, each pixel is a single solid color,
no sub-pixel detail, no internal texture,

low resolution (64x64), limited color palette (16-32 colors),
flat shading, 2-3 tone shading only,
no gradients, no dithering,

no anti-aliasing, hard edges only,

anime-inspired face, simplified but recognizable,
preserve identity, hairstyle, expression,

centered portrait,

uniform style, strictly Japanese pixel art aesthetic,
inspired by Chrono Trigger and Final Fantasy VI
```

---

### Negative Prompt

```
sub-pixel detail, dithering, gradient, smooth shading,
anti-aliased edges, blurry, realistic, 3D render,
high resolution texture, painterly
```

---

### 推荐模型能力

* 支持 image-to-image（必须）
* 支持风格控制（如 SD / DALL·E / MJ）

---

## 6. Step 3：像素清洗（关键步骤）

### 目标

确保：

* 一个像素 = 一个颜色
* 没有“一个格子多个颜色”

---

### 处理逻辑

#### 6.1 颜色量化（Color Quantization）

* 方法：K-Means / Median Cut
* 参数：

```json
{
  "colors": 16-32
}
```

---

#### 6.2 去抖动（Anti-dithering）

* 禁止相邻像素“棋盘格混色”
* 可选方法：

  * 模糊 + 再量化
  * 连通域合并

---

#### 6.3 像素对齐检查

规则：

* 每个像素必须是纯色
* 不允许渐变

---

## 7. Step 4：最近邻放大（核心）

### 目标

实现：

> 1 像素 → 10x10 实际像素

---

### 方法

* 插值算法：**Nearest Neighbor（必须）**

---

### 示例（Python）

```python
from PIL import Image

img = Image.open("pixel.png")  # 64x64
img = img.resize((640, 640), Image.NEAREST)
img.save("scaled.png")
```

---

## 8. Step 5：网格叠加（黑色边框）

### 目标

实现：

* 每个 10x10 块之间有黑色分隔线

---

### 参数

```json
{
  "grid_size": 10,
  "grid_color": "#000000",
  "grid_width": 1
}
```

---

### 实现逻辑

#### 方式一：绘制网格线（推荐）

```python
from PIL import ImageDraw

draw = ImageDraw.Draw(img)

for x in range(0, width, 10):
    draw.line((x, 0, x, height), fill="black", width=1)

for y in range(0, height, 10):
    draw.line((0, y, width, y), fill="black", width=1)
```

---

#### 方式二：扩展像素（不推荐）

* 每块之间插入黑像素
* 会改变尺寸结构

---

## 9. 输出规范（Output Spec）

* 格式：PNG（推荐）
* 尺寸：

| 原始    | 输出      |
| ----- | ------- |
| 64x64 | 640x640 |
| 32x32 | 320x320 |

---

* 特性：

  * 每块纯色
  * 无子像素
  * 清晰黑色网格
  * 风格统一

---

## 10. 一致性控制（批量生成关键）

### 方法

#### 10.1 固定参数

* prompt 固定
* palette size 固定
* resolution 固定

---

#### 10.2 固定随机种子（如支持）

```json
{
  "seed": 12345
}
```

---

#### 10.3 可选：参考图锁定

* 使用 IP-Adapter / ControlNet
* 保持脸部一致性

---

## 11. 常见问题（FAQ）

### Q1：出现“一个格子多个颜色”

原因：

* AI生成非离散像素

解决：

* 强制 Step 3（量化）

---

### Q2：网格不对齐

原因：

* 放大不是整数倍

解决：

* 必须使用 ×10
* 必须 Nearest Neighbor

---

### Q3：风格漂移

原因：

* prompt 不稳定

解决：

* 固定 SNES + JRPG + 参考游戏
