# -*- coding: utf-8 -*-
import requests
import os
import time
import imghdr
import hashlib
import random
import re
from urllib.parse import quote
from io import BytesIO
from PIL import Image

# 搜索引擎配置
SEARCH_ENGINES = {
    '1': {
        'name': 'Bing',
        'url': 'https://www.bing.com/images/search',
        'params': lambda q, page: {'q': q, 'first': (page - 1) * 10},
        'parser': lambda html: extract_bing_images(html)
    },
    '2': {
        'name': '百度',
        'url': 'https://image.baidu.com/search/flip',
        'params': lambda q, page: {'tn': 'baiduimage', 'ie': 'utf-8', 'word': q, 'pn': (page - 1) * 20},
        'parser': lambda html: extract_baidu_images(html)
    }
}

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/103.0.5060.114 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5',
    'Referer': 'https://www.google.com/'
}


def extract_bing_images(html):
    """从Bing搜索结果中提取图片URL"""
    img_urls = []
    pattern = r'murl&quot;:&quot;(https?://[^&]+)'
    matches = re.findall(pattern, html)
    for url in matches:
        # 解码HTML实体
        url = url.replace('&amp;', '&')
        img_urls.append(url)
    return img_urls[:40]  # 返回最多40个URL


def extract_baidu_images(html):
    """从百度搜索结果中提取图片URL"""
    img_urls = []
    pattern = r'"objURL":"(https?://[^"]+)"'
    matches = re.findall(pattern, html)
    for url in matches:
        # 解码Unicode转义序列
        url = url.encode('utf-8').decode('unicode_escape')
        img_urls.append(url)
    return img_urls[:40]  # 返回最多40个URL


def validate_image(content):
    """验证图片内容是否有效"""
    if not content:
        return False

    # 检查内容长度
    if len(content) < 1024:  # 小于1KB可能是无效图片
        return False

    # 检查常见的图片文件头
    if len(content) > 10:
        # JPEG: FF D8 FF
        if content.startswith(b'\xFF\xD8\xFF'):
            return True
        # PNG: 89 50 4E 47
        if content.startswith(b'\x89PNG\r\n\x1a\n'):
            return True
        # GIF: GIF87a or GIF89a
        if content.startswith(b'GIF87a') or content.startswith(b'GIF89a'):
            return True

    # 使用imghdr作为备选
    img_type = imghdr.what(None, content)
    return img_type is not None


def convert_to_jpg(image_content):
    """将图片转换为JPG格式"""
    try:
        # 使用PIL打开图片
        img = Image.open(BytesIO(image_content))

        # 如果图片有透明度通道，转换为RGB
        if img.mode in ('RGBA', 'LA', 'P'):
            img = img.convert('RGB')

        # 创建JPG格式的字节流
        jpg_buffer = BytesIO()
        img.save(jpg_buffer, format='JPEG', quality=90)
        return jpg_buffer.getvalue()
    except Exception as e:
        print(f"图片转换失败: {str(e)}")
        return None


def download_image(url, save_dir, page_num, img_index):
    """下载图片并保存为JPG格式，使用唯一文件名"""
    try:
        # 下载图片内容
        response = requests.get(url, headers=headers, timeout=15)
        if response.status_code != 200:
            return False, f"HTTP错误 {response.status_code}"

        content = response.content

        # 检查图片大小
        if len(content) < 1024 or len(content) > 5 * 1024 * 1024:
            return False, "无效的文件大小"

        # 验证图片格式
        if not validate_image(content):
            return False, "无效的图片格式"

        # 转换为JPG格式
        jpg_content = convert_to_jpg(content)
        if not jpg_content:
            return False, "转换为JPG失败"

        # 生成唯一的文件名 - 使用哈希值确保唯一性
        url_hash = hashlib.md5(url.encode()).hexdigest()
        filename = f"page{page_num}_img{img_index}_{url_hash[:8]}.jpg"
        filepath = os.path.join(save_dir, filename)

        # 保存图片
        with open(filepath, 'wb') as f:
            f.write(jpg_content)

        return True, filename

    except Exception as e:
        return False, str(e)


def main():
    # 检查Pillow库是否安装
    try:
        from PIL import Image
    except ImportError:
        print("\n需要安装Pillow库进行图片格式转换")
        print("请运行: pip install pillow")
        print("程序将在安装后退出")
        return

    # 获取用户输入
    keyword = input('请输入要搜索的图片类别：')

    # 选择搜索引擎
    print("\n请选择搜索引擎：")
    print("1. Bing (推荐，图片质量高)")
    print("2. 百度 (备选)")
    engine_choice = input("请输入选择 (1 或 2): ").strip()

    if engine_choice not in SEARCH_ENGINES:
        print("无效选择，默认使用Bing")
        engine_choice = '1'

    engine = SEARCH_ENGINES[engine_choice]
    print(f"\n使用搜索引擎: {engine['name']}")

    # 输入验证
    while True:
        page_input = input('\n请输入要爬取的页数（每页10张图片）: ')
        if page_input.isdigit() and int(page_input) > 0:
            page_count = int(page_input)
            break
        print("输入无效，请重新输入！")

    # 创建存储目录
    save_dir = os.path.join('data', keyword.replace(' ', '_'))
    if not os.path.exists(save_dir):
        os.makedirs(save_dir)

    # 初始化计数器
    total_target = page_count * 10
    success_count = 0
    fail_count = 0
    duplicate_count = 0
    current_page = 1
    seen_urls = set()

    print(f'\n开始爬取 {keyword} 图片...目标: {page_count}页 ({total_target}张JPG图片)')
    start_time = time.time()

    # 不使用线程池，改为顺序处理确保稳定性
    while current_page <= page_count and success_count < total_target:
        print(f"\n=== 开始处理第 {current_page}/{page_count} 页 ===")
        page_success = 0
        page_attempts = 0
        max_attempts = 50  # 每页最多尝试50个URL

        # 获取当前页的图片URL
        try:
            # 构建请求
            url = engine['url']
            params = engine['params'](keyword, current_page)

            # 发送请求
            response = requests.get(url, headers=headers, params=params, timeout=15)
            response.raise_for_status()

            # 提取图片URL
            image_urls = engine['parser'](response.text)

            if not image_urls:
                print(f"️ 第 {current_page} 页未找到图片，跳过...")
                current_page += 1
                continue

            print(f"找到 {len(image_urls)} 个图片URL")

            # 打乱URL顺序提高成功率
            random.shuffle(image_urls)

        except Exception as e:
            print(f"获取第 {current_page} 页失败: {str(e)}")
            current_page += 1
            continue

        # 遍历URL尝试下载
        for img_url in image_urls:
            if page_success >= 10 or page_attempts >= max_attempts:
                break

            page_attempts += 1

            # 检查URL是否重复
            url_hash = hashlib.md5(img_url.encode()).hexdigest()
            if url_hash in seen_urls:
                duplicate_count += 1
                print(f" 跳过重复URL: {img_url[:50]}...")
                continue
            seen_urls.add(url_hash)

            # 下载图片
            success, result = download_image(img_url, save_dir, current_page, page_success + 1)

            if success:
                page_success += 1
                success_count += 1
                print(f"成功下载第 {current_page} 页第 {page_success} 张JPG图片: {result}")
            else:
                fail_count += 1
                print(f" 下载失败 ({page_attempts}/{max_attempts}): {result}")

        # 如果本页成功下载了10张图片，继续下一页
        if page_success >= 10:
            print(f" 第 {current_page} 页完成 10/10")
            current_page += 1
        else:
            print(f"️ 第 {current_page} 页完成 {page_success}/10 张图片")
            current_page += 1

    # 输出统计结果
    total_time = time.time() - start_time
    print('\n' + '=' * 50)
    print(f'爬取完成! 目标: {page_count}页 ({total_target}张JPG图片)')
    print(f'实际下载: {success_count}张')
    print(f'重复跳过: {duplicate_count}张')
    print(f'下载失败: {fail_count}张')

    # 计算成功率
    success_rate = success_count / total_target * 100 if total_target > 0 else 0
    print(f'成功率: {success_rate:.1f}%')

    if success_count < total_target:
        print(f'警告: 只完成了 {success_count}/{total_target} 张图片')
    else:
        print(' 成功下载所有目标图片!')

    print(f'所有图片已转换为JPG格式并保存至: {os.path.abspath(save_dir)}')
    print(f'\n总耗时: {total_time:.2f}秒')
    print(f'平均速度: {success_count / total_time:.2f}张/秒 (如速度过慢建议更换搜索引擎)')


if __name__ == "__main__":
    main()