# -*- coding: utf-8 -*-
# PyCharm
# 将数据集划分为训练集、验证集和测试集
import os
import random
from shutil import copy2


def data_set_split(src_data_folder, target_data_folder, train_scale=0.8, val_scale=0.1, test_scale=0.1):
    '''
    读取源数据文件夹，生成划分好的文件夹，分为trian、val、test三个文件夹进行
    :param src_data_folder: 源文件夹 E:/biye/gogogo/note_book/torch_note/data/utils_test/data_split/src_data
    :param target_data_folder: 目标文件夹 E:/biye/gogogo/note_book/torch_note/data/utils_test/data_split/target_data
    :param train_scale: 训练集比例
    :param val_scale: 验证集比例
    :param test_scale: 测试集比例
    :return:
    '''
    print("开始数据集划分")
    if abs(train_scale + val_scale + test_scale - 1.0) > 1e-6:
        raise ValueError("train_scale, val_scale 和 test_scale 的和必须等于 1.0")
    class_names = os.listdir(src_data_folder)
    # 在目标目录下创建文件夹
    split_names = ['train', 'val', 'test']
    for split_name in split_names:
        split_path = os.path.join(target_data_folder, split_name)
        os.makedirs(split_path, exist_ok=True)
        # 然后在split_path的目录下创建类别文件夹
        for class_name in class_names:
            class_split_path = os.path.join(split_path, class_name)
            os.makedirs(class_split_path, exist_ok=True)

    # 按照比例划分数据集，并进行数据图片的复制
    # 首先进行分类遍历
    for class_name in class_names:
        current_class_data_path = os.path.join(src_data_folder, class_name)
        current_all_data = os.listdir(current_class_data_path)
        current_data_length = len(current_all_data)
        current_data_index_list = list(range(current_data_length))
        random.shuffle(current_data_index_list)

        train_folder = os.path.join(os.path.join(target_data_folder, 'train'), class_name)
        val_folder = os.path.join(os.path.join(target_data_folder, 'val'), class_name)
        test_folder = os.path.join(os.path.join(target_data_folder, 'test'), class_name)
        train_count = int(current_data_length * train_scale)
        val_count = int(current_data_length * val_scale)
        test_count = current_data_length - train_count - val_count
        if test_count < 0:
            raise ValueError("train_scale + val_scale + test_scale 必须小于或等于 1.0")
        train_num = 0
        val_num = 0
        test_num = 0
        for current_idx, i in enumerate(current_data_index_list):
            src_img_path = os.path.join(current_class_data_path, current_all_data[i])
            if current_idx < train_count:
                copy2(src_img_path, train_folder)
                train_num += 1
            elif current_idx < train_count + val_count:
                copy2(src_img_path, val_folder)
                val_num += 1
            else:
                copy2(src_img_path, test_folder)
                test_num += 1

        print("*********************************{}*************************************".format(class_name))
        print(
            "{}类按照{}：{}：{}的比例划分完成，一共{}张图片".format(class_name, train_scale, val_scale, test_scale, current_data_length))
        print("训练集{}：{}张".format(train_folder, train_num))
        print("验证集{}：{}张".format(val_folder, val_num))
        print("测试集{}：{}张".format(test_folder, test_num))


if __name__ == '__main__':
    src_data_folder = "D:\\guoshu\\vegetables_tf2.3-master-cnn\\data\\src_data"   # todo 修改你的原始数据集路径
    target_data_folder = "D:\\guoshu\\vegetables_tf2.3-master-cnn\\data\\split_data"  # todo 修改为你要存放的路径
    data_set_split(src_data_folder, target_data_folder)
