# -*- coding: utf-8 -*-


import warnings
warnings.filterwarnings('ignore')
from ultralytics import YOLO

if __name__ == '__main__':
    model = YOLO(model=r'D:research')
    # model.load('yolo11n.pt') # 加载预训练权重,改进或者做对比实验时候不建议打开，因为用预训练模型整体精度没有很明显的提升
    model.train(data=r'rock mold2.yaml',
                imgsz=640,
                epochs=200,
                patience=20,
                batch=-1,
                workers=0,
                device='',
                optimizer='AdamW',
                close_mosaic=10,
                resume=False,
                project='runs/train',
                name='expZ',
                single_cls=False,
                cache=False,
                max_det=1500,
                )