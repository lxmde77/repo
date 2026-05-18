# -*- coding: utf-8 -*-
import tensorflow as tf
import matplotlib.pyplot as plt
import os
from time import time

def data_load(data_dir, test_data_dir, img_height, img_width, batch_size):
    if not os.path.exists(data_dir):
        raise FileNotFoundError(f"训练集路径不存在: {data_dir}")
    if not os.path.exists(test_data_dir):
        raise FileNotFoundError(f"测试集路径不存在: {test_data_dir}")

    train_ds = tf.keras.preprocessing.image_dataset_from_directory(
        directory=data_dir,
        label_mode='categorical',
        seed=123,
        image_size=(img_height, img_width),
        batch_size=batch_size)

    val_ds = tf.keras.preprocessing.image_dataset_from_directory(
        directory=test_data_dir,
        label_mode='categorical',
        seed=123,
        image_size=(img_height, img_width),
        batch_size=batch_size)

    return train_ds, val_ds, train_ds.class_names


def model_load(IMG_SHAPE=(224, 224, 3), class_num=12):
    model = tf.keras.Sequential([
        # 关键修正：使用experimental预处理层
        tf.keras.layers.experimental.preprocessing.Rescaling(1.0 / 255, input_shape=IMG_SHAPE),
        tf.keras.layers.Conv2D(32, (3, 3), activation='relu'),
        tf.keras.layers.MaxPooling2D(2, 2),
        tf.keras.layers.Conv2D(64, (3, 3), activation='relu'),
        tf.keras.layers.MaxPooling2D(2, 2),
        tf.keras.layers.Flatten(),
        tf.keras.layers.Dense(128, activation='relu'),
        tf.keras.layers.Dense(class_num, activation='softmax')
    ])

    model.compile(
        optimizer=tf.keras.optimizers.SGD(),
        loss='categorical_crossentropy',
        metrics=['accuracy']
    )
    model.summary()
    return model


def show_loss_acc(history):
    os.makedirs('results', exist_ok=True)

    plt.figure(figsize=(8, 8))
    plt.subplot(2, 1, 1)
    plt.plot(history.history['accuracy'], label='Training Accuracy')
    plt.plot(history.history['val_accuracy'], label='Validation Accuracy')
    plt.legend(loc='lower right')
    plt.ylabel('Accuracy')
    plt.ylim([0, 1])
    plt.title('Training and Validation Accuracy')

    plt.subplot(2, 1, 2)
    plt.plot(history.history['loss'], label='Training Loss')
    plt.plot(history.history['val_loss'], label='Validation Loss')
    plt.legend(loc='upper right')
    plt.ylabel('Cross Entropy')
    plt.title('Training and Validation Loss')
    plt.xlabel('epoch')
    plt.savefig('results/results_cnn.png', dpi=100)
    plt.close()


def train(epochs):
    os.makedirs('models', exist_ok=True)
    begin_time = time()
    history = None  # 显式初始化

    try:
        train_dir = r"D:\\guoshu\\vegetables_tf2.3-master-cnn\\data\\split_data\\train"
        test_dir = r"D:\\guoshu\\vegetables_tf2.3-master-cnn\\data\\split_data\\test"

        train_ds, val_ds, class_names = data_load(train_dir, test_dir, 224, 224, 16)
        print("数据集类别:", class_names)

        model = model_load(class_num=len(class_names))
        history = model.fit(
            train_ds,
            validation_data=val_ds,
            epochs=epochs,
            verbose=1
        )
        model.save("models/cnn_fv.h5")

    except Exception as e:
        print(f"训练过程中发生错误: {str(e)}")
        return  # 避免继续执行finally中的绘图代码

    finally:
        print(f'总耗时: {time() - begin_time:.2f}s')
        if history:  # 仅在history存在时调用
            show_loss_acc(history)


if __name__ == '__main__':
    # 可选GPU配置
    gpus = tf.config.experimental.list_physical_devices('GPU')
    if gpus:
        try:
            for gpu in gpus:
                tf.config.experimental.set_memory_growth(gpu, True)
        except RuntimeError as e:
            print(e)

    train(epochs=30)