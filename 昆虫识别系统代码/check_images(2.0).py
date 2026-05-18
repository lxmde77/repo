import os
import tensorflow as tf
import datetime
import re


def find_corrupted_images(dataset_dir):
    """
    检测并列出无法被TensorFlow解码的图片文件
    参数:
        dataset_dir: 数据集目录路径 (包含多个子目录，每个子目录是一个类别)
    """
    corrupted_files = []

    # 获取所有图片路径
    image_paths = []
    for root, _, files in os.walk(dataset_dir):
        for file in files:
            if file.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp')):
                full_path = os.path.join(root, file)
                image_paths.append(full_path)

    total_images = len(image_paths)
    if total_images == 0:
        print(f"警告: 在 {dataset_dir} 中没有找到任何图片文件!")
        return []

    print(f"开始检测 {total_images} 张图片...")

    # 使用简单的进度计数代替tqdm
    processed = 0
    for img_path in image_paths:
        processed += 1
        # 每处理100张图片或最后一张时打印进度
        if processed % 100 == 0 or processed == total_images:
            progress = (processed / total_images) * 100
            print(f"已检测: {processed}/{total_images} ({progress:.1f}%)")

        try:
            # 读取文件
            img_data = tf.io.read_file(img_path)
            # 尝试解码图片
            img = tf.io.decode_image(img_data, channels=3)
            # 验证图片尺寸 (确保有高度和宽度维度)
            if img.shape.rank != 3 or img.shape[0] is None or img.shape[1] is None:
                corrupted_files.append((img_path, f"无效的图片尺寸: {img.shape}"))
        except Exception as e:
            # 捕获解码过程中的任何异常
            corrupted_files.append((img_path, str(e)))

    return corrupted_files


def natural_sort_key(s):
    """
    自然排序键函数，确保文件名按数字顺序排序
    例如: "img1", "img2", "img10" 而不是 "img1", "img10", "img2"
    """
    return [int(text) if text.isdigit() else text.lower()
            for text in re.split(r'(\d+)', s)]


def delete_corrupted_images(corrupted_files):
    """
    删除检测到的无效图片并显示简洁反馈
    参数:
        corrupted_files: 检测到的无效图片列表
    """
    if not corrupted_files:
        return

    print("\n" + "=" * 80)
    print(f"发现 {len(corrupted_files)} 张无效图片")

    # 显示部分文件名（最多5个）
    sample_files = [os.path.basename(path) for path, _ in corrupted_files[:5]]
    print(f"示例无效图片: {', '.join(sample_files)}")
    if len(corrupted_files) > 5:
        print(f"以及其他 {len(corrupted_files) - 5} 张图片")

    # 询问用户是否删除
    choice = input("\n是否要删除这些无效图片? (y/n): ").lower()

    if choice == 'y':
        deleted_count = 0
        for img_path, _ in corrupted_files:
            try:
                os.remove(img_path)
                deleted_count += 1
            except Exception as e:
                print(f"删除失败 {os.path.basename(img_path)}: {str(e)}")

        # 显示简洁的删除结果
        print("\n" + "=" * 80)
        print(f"已成功删除 {deleted_count}/{len(corrupted_files)} 张无效图片")

        # 显示部分已删除的文件名
        sample_deleted = [os.path.basename(path) for path, _ in corrupted_files[:3]]
        print(f"已删除示例: {', '.join(sample_deleted)}")
        if len(corrupted_files) > 3:
            print(f"以及其他 {len(corrupted_files) - 3} 张图片")
    else:
        print("已取消删除操作")


# 使用示例
if __name__ == "__main__":
    # 替换为你的数据集路径
    dataset_path = "D:\\guoshu\\vegetables_tf2.3-master-cnn\\data\\split_data\\train"

    bad_images = find_corrupted_images(dataset_path)

    print("\n检测结果:")
    if bad_images:
        print(f"共发现 {len(bad_images)} 张问题图片")

        # 对无效图片列表按文件名进行自然排序
        bad_images.sort(key=lambda x: natural_sort_key(x[0]))

        # 创建更清晰的文件格式
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        report_filename = f"corrupted_images_report_{timestamp}.txt"

        # 保存问题文件列表到文本文件 - 使用UTF-8编码支持中文
        with open(report_filename, "w", encoding="utf-8") as f:
            # 添加报告标题
            f.write("=" * 80 + "\n")
            f.write(f"问题图片检测报告\n")
            f.write(f"生成时间: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"数据集路径: {dataset_path}\n")
            f.write(f"共发现 {len(bad_images)} 张问题图片\n")
            f.write("=" * 80 + "\n\n")

            # 添加问题图片列表标题
            f.write("问题图片列表 (已按文件名排序):\n")
            f.write("-" * 80 + "\n")

            # 按序号列出所有问题图片 - 使用自然排序后的顺序
            for index, (img_path, error) in enumerate(bad_images, 1):
                # 使用更清晰的格式
                f.write(f"[{index}] 文件路径: {img_path}\n")
                f.write(f"    错误信息: {error}\n")
                f.write("-" * 80 + "\n")

            # 添加报告结尾
            f.write("\n报告结束\n")

        print(f"问题图片报告已保存到 {report_filename}")

        # 提供自动删除功能
        delete_corrupted_images(bad_images)

        print("\n建议处理步骤:")
        print("1. 打开报告文件查看问题图片路径")
        print("2. 重新运行训练脚本")
    else:
        print("恭喜！未发现任何问题图片")
        print("可以直接运行训练脚本")