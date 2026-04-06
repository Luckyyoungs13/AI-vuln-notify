#!/bin/bash
set -e

PROJECT_NAME="ai-vuln-notify"
WORKSPACE="/root/.openclaw/workspace"
SOURCE_DIR="${WORKSPACE}/${PROJECT_NAME}"
BUILD_DIR="${WORKSPACE}/build"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
OUTPUT_FILE="${WORKSPACE}/${PROJECT_NAME}_${TIMESTAMP}.tar.gz"

echo "📦 开始打包 ${PROJECT_NAME}..."
echo "源目录：${SOURCE_DIR}"
echo "输出文件：${OUTPUT_FILE}"

# 创建临时构建目录
rm -rf "${BUILD_DIR}"
mkdir -p "${BUILD_DIR}"

# 复制项目，排除不需要的文件
echo "📋 复制文件..."
rsync -av --progress \
    --exclude 'node_modules/' \
    --exclude '__pycache__/' \
    --exclude '*.pyc' \
    --exclude '*.pyo' \
    --exclude 'logs/' \
    --exclude '*.log' \
    --exclude '.git/' \
    --exclude 'dist/' \
    --exclude 'build/' \
    "${SOURCE_DIR}/" \
    "${BUILD_DIR}/${PROJECT_NAME}/"

# 创建 tar.gz 包
echo "🗜️ 创建压缩包..."
cd "${BUILD_DIR}"
tar -czf "${OUTPUT_FILE}" "${PROJECT_NAME}"

# 显示包大小
PACKAGE_SIZE=$(du -h "${OUTPUT_FILE}" | cut -f1)
echo "✅ 打包完成!"
echo "文件大小：${PACKAGE_SIZE}"
echo "保存位置：${OUTPUT_FILE}"

# 清理临时目录
rm -rf "${BUILD_DIR}"

echo -e "\n📤 上传到 GitHub 的步骤:"
echo "1. 将 ${OUTPUT_FILE} 下载到本地"
echo "2. 解压：tar -xzf ${PROJECT_NAME}_${TIMESTAMP}.tar.gz"
echo "3. 在 GitHub 创建新仓库"
echo "4. cd ${PROJECT_NAME} && git init && git add . && git commit -m 'Initial commit'"
echo "5. git remote add origin <your-repo-url>"
echo "6. git push -u origin main"
