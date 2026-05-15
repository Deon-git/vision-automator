# 项目依赖记录和卸载说明

## 已安装的主要包

```
# 核心依赖
opencv-python==4.6.0.66
numpy==1.26.4
paddlepaddle==2.6.2
paddleocr==2.7.0.0

# 图像处理
scikit-image
scipy
imgaug
Pillow

# 其他依赖
lmdb
attrdict
fire
lxml
rapidfuzz
matplotlib
fonttools
imageio
tifffile
lazy-loader
contourpy
cycler
kiwisolver
pyparsing
protobuf==3.20.2
decorator
astor
opt-einsum==3.3.0
shapely
pyclipper
tqdm
pywin32
mss
pynput
pygetwindow
```

## 完整卸载步骤

### Windows 完全卸载

1. 卸载所有包（保留pip）：
```powershell
py -m pip freeze > uninstall_list.txt
py -m pip uninstall -y -r uninstall_list.txt
```

2. 或者逐个卸载主要包：
```powershell
py -m pip uninstall -y paddlepaddle paddleocr opencv-python scikit-image imgaug scipy matplotlib
py -m pip uninstall -y paddleocr paddlepaddle
# 删除可能残留的模型目录
rmdir /s /q "%USERPROFILE%\.paddleocr"
rmdir /s /q "%USERPROFILE%\.paddlex"
```

3. 如果连Python都想卸载：
   - 打开"设置" > "应用" > "应用和功能"
   - 找到"Python 3.11.x"卸载
   - 手动删除 `%USERPROFILE%\AppData\Local\Programs\Python\Python311`

### 项目文件清理
```powershell
# 删除Python缓存
Get-ChildItem -Path . -Recurse -Directory -Filter __pycache__ | Remove-Item -Recurse -Force
Get-ChildItem -Path . -Recurse -Filter *.pyc | Remove-Item -Force
```

## 备注
- 本项目使用 Python 3.11（PaddlePaddle最高支持的版本）
- OCR模型会自动下载到 `%USERPROFILE%\.paddlex` 和 `%USERPROFILE%\.paddleocr`
