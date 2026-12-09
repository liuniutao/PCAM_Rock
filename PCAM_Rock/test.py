import warnings

warnings.filterwarnings('ignore')
from ultralytics import YOLO

if __name__ == '__main__':
    model = YOLO('best.pt')
    model.val(data=r'rock mold2.yaml',
              split='val',
              imgsz=640,
              batch=4,
              iou=0.3,
              rect=False,
              save_json=False,
              project='runs/val',
              name='exp',
              max_det=1500,
              )
