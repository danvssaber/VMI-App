# 快速开始指南 / Quick Start Guide

## 简单三步，开始使用 / 3 Simple Steps to Start

### 第一步：安装 / Step 1: Installation

**Windows 用户 / Windows Users:**
1. 解压缩 `delivery-prediction-app.zip` 到任意位置
2. 双击运行 `setup.bat`
3. 等待安装完成（约5-10分钟）

**Mac/Linux 用户 / Mac/Linux Users:**
1. 解压缩 `delivery-prediction-app.zip` 到任意位置
2. 打开终端，进入文件夹
3. 运行: `chmod +x setup.sh && ./setup.sh`
4. 等待安装完成

### 第二步：启动应用 / Step 2: Launch App

**Windows:**
- 双击运行 `run_app.bat`

**Mac/Linux:**
- 双击运行 `run_app.sh`
- 或在终端运行: `./run_app.sh`

### 第三步：使用 / Step 3: Use

1. 浏览器会自动打开 `http://localhost:8501`
2. 如果没有自动打开，手动打开浏览器访问该地址

---

## 使用流程 / Workflow

### 📤 1. 上传数据文件 / Upload Data Files

点击 **"Upload Data"** 标签页，上传3个Excel文件：

1. **销售数据** (Sales Data)
   - 例如: `红旗8-9月动销明细.xlsx`
   - 包含: 分场编码, 销售时间, 商品编码, 销售数量等

2. **配送退货数据** (Delivery/Return Data)
   - 例如: `红旗8-9送退货明细.xlsx`
   - 包含: 分店编码, 送货日期, 商品编码, 收货数量等

3. **门店信息** (Store Information)
   - 例如: `红旗门店_1027.xlsx`
   - 包含: 分场编码, 门店名称, 片区, 门店等级等

### ⚙️ 2. 设置（可选）/ Settings (Optional)

点击 **"Settings"** 标签页：
- 使用默认模型（推荐）
- 或上传自定义训练的模型

### 📊 3. 生成预测 / Generate Predictions

点击 **"Results"** 标签页：
1. 点击蓝色按钮 **"Process Data & Generate Predictions"**
2. 等待30-60秒处理
3. 查看预测结果统计

### 💾 4. 下载结果 / Download Results

1. 在结果页面向下滚动
2. 点击 **"Download Delivery Plan (CSV)"**
3. 保存文件，文件名格式: `delivery_plan_2024_11_16.csv`

**CSV文件包含4列 / CSV contains 4 columns:**
- `date` - 预测日期 (prediction date)
- `storeid` - 门店编号 (store ID)
- `product_num` - 商品编号 (product number)
- `recommended_delivery` - 建议配送数量 (recommended quantity)

---

## 常见问题 / FAQ

**Q: 程序无法启动 / App won't start**
- 确认安装了 Python 3.8 或更高版本
- 重新运行 `setup.bat` 或 `./setup.sh`
- 查看详细文档: `docs/TROUBLESHOOTING.md`

**Q: 文件上传失败 / File upload fails**
- 确保Excel文件已关闭（不在Excel中打开）
- 检查文件格式必须是 .xlsx 或 .xls
- 确认列名与标准格式一致

**Q: 预测结果为零 / Predictions are zero**
- 检查上传的数据是否正确
- 确认销售数据中有非零销量
- 验证日期范围是否合理

**Q: 如何停止程序 / How to stop the app**
- Windows: 关闭命令行窗口
- Mac/Linux: 在终端按 Ctrl+C

**Q: 需要更新模型 / Need to update model**
- 点击 Settings 标签页
- 选择 "Upload custom model"
- 上传新的 .pkl 模型文件

---

## 每日使用建议 / Daily Usage Tips

### 推荐工作流程 / Recommended Workflow:

**每天早上 / Every morning:**
1. 获取前一天的销售、配送、退货数据
2. 启动应用
3. 上传3个数据文件
4. 生成次日配送计划
5. 下载CSV文件
6. 发送给司机和仓库人员

**每周一次 / Once a week:**
- 检查预测准确性
- 如有需要，使用新训练的模型
- 联系管理员更新模型

---

## 需要帮助？ / Need Help?

1. **用户手册** / User Guide
   - 查看 `docs/USER_GUIDE.md`
   - 包含详细的操作说明和截图

2. **故障排除** / Troubleshooting
   - 查看 `docs/TROUBLESHOOTING.md`
   - 包含常见问题的解决方案

3. **联系支持** / Contact Support
   - 记录错误信息（截图）
   - 联系IT管理员
   - 提供您使用的数据文件信息

---

## 系统要求 / System Requirements

- **操作系统 / OS:** Windows 10+, macOS 10.14+, Linux
- **Python:** 3.8 或更高版本 / 3.8 or higher
- **内存 / RAM:** 最少4GB / 4GB minimum (推荐8GB / 8GB recommended)
- **存储空间 / Storage:** 500MB 可用空间 / 500MB free space
- **网络 / Network:** 不需要 / Not required (完全离线运行 / runs offline)

---

**版本 / Version:** 1.0.0
**更新日期 / Last Updated:** 2024-11-16

有问题随时联系技术支持！
For questions, contact technical support!
