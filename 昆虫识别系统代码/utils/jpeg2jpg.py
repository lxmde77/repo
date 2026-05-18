import os
from PIL import Image


def convert_jpeg_to_jpg(train_folder, target_folder):
    os.makedirs(target_folder, exist_ok=True)

    for subfolder in os.listdir(train_folder):
        subfolder_path = os.path.join(train_folder, subfolder)
        if not os.path.isdir(subfolder_path):
            continue

        target_folder_path = os.path.join(target_folder, subfolder)
        os.makedirs(target_folder_path, exist_ok=True)

        for img_name in os.listdir(subfolder_path):
            img_path = os.path.join(subfolder_path, img_name)
            img_new_name = os.path.splitext(img_name)[0] + '.jpg'
            img_new_path = os.path.join(target_folder_path, img_new_name)
            with Image.open(img_path) as src_img:
                src_img.save(img_new_path, quality=95)
            print(f"{img_new_name} saved")


if __name__ == '__main__':
    # 请修改下面两个路径为你的源目录和目标目录
    train_folder = r"F:/datas/tmp/data/tttt/trash"
    target_folder = r"F:/datas/tmp/data/tttt/trash_jpg"
    convert_jpeg_to_jpg(train_folder, target_folder)
