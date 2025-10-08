import os
from glob import glob


classes = ['10000', '20000', '50000', '100000', '200000', '500000', 'background']
class_map = {name: idx for idx, name in enumerate(classes)}


base_dir = r'd:\PBL4\AI\datasets'
splits = ['train', 'valid', 'test']

for split in splits:
    split_dir = os.path.join(base_dir, split)
    for class_name in classes:
        img_dir = os.path.join(split_dir, class_name)
        if not os.path.isdir(img_dir):
            continue
        for img_path in glob(os.path.join(img_dir, '*.jpg')):
            # Tạo file nhãn .txt cùng tên
            label_path = img_path.replace('.jpg', '.txt')
            class_id = class_map[class_name]
            # Bounding box bao phủ toàn bộ ảnh: x_center=0.5, y_center=0.5, w=1, h=1
            with open(label_path, 'w') as f:
                f.write(f"{class_id} 0.5 0.5 1 1\n")
print("Đã tạo xong file nhãn cho tất cả ảnh.")