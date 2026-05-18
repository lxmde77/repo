import os
from PIL import Image

def check_image_integrity(dataset_dir):
    corrupted_files = []
    for root, dirs, files in os.walk(dataset_dir):
        for file in files:
            file_path = os.path.join(root, file)
            try:
                with Image.open(file_path) as img:
                    img.verify()  # 验证文件完整性
            except (IOError, SyntaxError, Image.UnidentifiedImageError) as e:
                print(f"损坏文件: {file_path}")
                corrupted_files.append(file_path)
    return corrupted_files

# 检查训练集和测试集

def main():
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
    train_dir = os.path.join(base_dir, 'data', 'split_data', 'train')
    test_dir = os.path.join(base_dir, 'data', 'split_data', 'test')

    print("正在扫描训练集...")
    corrupted_train = check_image_integrity(train_dir)
    print("正在扫描测试集...")
    corrupted_test = check_image_integrity(test_dir)

    print(f"发现损坏文件数 - 训练集: {len(corrupted_train)}, 测试集: {len(corrupted_test)}")


if __name__ == '__main__':
    main()