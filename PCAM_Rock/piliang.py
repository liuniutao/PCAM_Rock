import os
import cv2
import numpy as np
import pandas as pd
import xml.etree.ElementTree as ET
from ultralytics import YOLO
from tqdm import tqdm  # ✅ 新增进度条


# ========================
#   工具函数
# ========================

def parse_2bl_xml(xml_file):
    """解析 CE4 .2BL 文件，获取相机中心与视角向量"""
    ns = {"pds": "http://pds.nasa.gov/pds4/pds/v1"}
    tree = ET.parse(xml_file)
    root = tree.getroot()

    Cx = float(root.find(".//pds:camera_center_position_x", ns).text)
    Cy = float(root.find(".//pds:camera_center_position_y", ns).text)
    Cz = float(root.find(".//pds:camera_center_position_z", ns).text)
    C = np.array([Cx, Cy, Cz])

    def vec(tag):
        return [
            float(root.find(f".//pds:{tag}/pds:x", ns).text),
            float(root.find(f".//pds:{tag}/pds:y", ns).text),
            float(root.find(f".//pds:{tag}/pds:z", ns).text),
        ]

    vecs = {
        "up_left": vec("up_left_point_observe_vector"),
        "up_right": vec("up_right_point_observe_vector"),
        "down_left": vec("down_left_point_observe_vector"),
        "down_right": vec("down_right_point_observe_vector"),
    }

    width = int(root.find(".//pds:Axis_Array[pds:axis_name='Sample']/pds:elements", ns).text)
    height = int(root.find(".//pds:Axis_Array[pds:axis_name='Line']/pds:elements", ns).text)

    return C, vecs, width, height


def norm(v):
    return v / np.linalg.norm(v)


def slerp(v1, v2, s):
    v1 = norm(v1)
    v2 = norm(v2)
    omega = np.arccos(np.clip(np.dot(v1, v2), -1, 1))
    if np.isclose(omega, 0):
        return v1
    return (np.sin((1 - s) * omega) / np.sin(omega)) * v1 + (np.sin(s * omega) / np.sin(omega)) * v2


def pixel_to_ray(u, v, W, H, UL, UR, DL, DR):
    s = u / (W - 1)
    t = v / (H - 1)
    top = slerp(UL, UR, s)
    bottom = slerp(DL, DR, s)
    return norm(slerp(top, bottom, t))


def project_to_plane(C, d):
    t = -C[2] / d[2]
    return C + t * d


def pixel_distance(p1, p2, W, H, C, UL, UR, DL, DR):
    """计算两个像素点的真实空间距离（单位：m）"""
    d1 = pixel_to_ray(*p1, W, H, UL, UR, DL, DR)
    d2 = pixel_to_ray(*p2, W, H, UL, UR, DL, DR)
    P1 = project_to_plane(C, d1)
    P2 = project_to_plane(C, d2)
    return np.linalg.norm(P1 - P2)


# ========================
#   单张图像处理函数
# ========================
def process_one_image(model, img_path, xml_path, output_dir):
    """对一张图像执行YOLO检测与直径测量"""
    try:
        C, vecs, _, _ = parse_2bl_xml(xml_path)
    except Exception as e:
        print(f"⚠️ XML解析失败 {xml_path}: {e}")
        return []

    UL = norm(np.array(vecs["up_left"]))
    UR = norm(np.array(vecs["up_right"]))
    DL = norm(np.array(vecs["down_left"]))
    DR = norm(np.array(vecs["down_right"]))

    img = cv2.imread(img_path)
    if img is None:
        print(f"⚠️ 无法读取图像: {img_path}")
        return []
    H, W = img.shape[:2]

    # YOLO 推理
    results = model(img, save=False, show=False, verbose=False)

    output_data = []
    for r in results:
        boxes = r.boxes.xyxy.cpu().numpy()
        confs = r.boxes.conf.cpu().numpy()
        classes = r.boxes.cls.cpu().numpy()

        for box, conf, cls in zip(boxes, confs, classes):
            x1, y1, x2, y2 = box.astype(int)
            label = model.names[int(cls)]

            w_pix = abs(x2 - x1)
            h_pix = abs(y2 - y1)
            long_pix = max(w_pix, h_pix)

            # 取长边两端点
            if w_pix >= h_pix:
                p1 = (x1, (y1 + y2) / 2)
                p2 = (x2, (y1 + y2) / 2)
            else:
                p1 = ((x1 + x2) / 2, y1)
                p2 = ((x1 + x2) / 2, y2)

            dist_m = pixel_distance(p1, p2, W, H, C, UL, UR, DL, DR)

            # 绘制框与文字
            cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 0), 2)
            text = f"{label} {dist_m:.2f} m"
            cv2.putText(img, text, (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)

            output_data.append({
                "image_name": os.path.basename(img_path),
                "class": label,
                "confidence": round(float(conf), 4),
                "x1": x1, "y1": y1, "x2": x2, "y2": y2,
                "long_side_pixels": long_pix,
                "diameter_meters": round(float(dist_m), 4)
            })

    # 保存标注图像
    out_img_path = os.path.join(output_dir, os.path.basename(img_path).replace(".png", "_result.png"))
    cv2.imwrite(out_img_path, img)
    return output_data


# ========================
#   主函数（带进度条）
# ========================
def batch_process(input_dir, output_dir, model_path):
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    model = YOLO(model_path)

    # 获取所有.png文件并匹配对应.2BL
    png_files = [f for f in os.listdir(input_dir) if f.lower().endswith(".png")]
    if not png_files:
        print("⚠️ 输入文件夹中未找到任何 PNG 文件！")
        return

    all_results = []

    # ✅ tqdm 进度条
    for file in tqdm(png_files, desc="Processing images", ncols=90):
        base_name = os.path.splitext(file)[0]
        img_path = os.path.join(input_dir, file)
        xml_path = os.path.join(input_dir, base_name + ".2BL")

        if not os.path.exists(xml_path):
            print(f"\n⚠️ 未找到对应的 2BL 文件: {xml_path}")
            continue

        res = process_one_image(model, img_path, xml_path, output_dir)
        if res:
            all_results.extend(res)

    # 导出汇总表
    if all_results:
        df = pd.DataFrame(all_results)
        csv_path = os.path.join(output_dir, "all_results.csv")
        df.to_csv(csv_path, index=False, encoding="utf-8-sig")
        print(f"\n✅ 全部处理完成！结果已保存到: {csv_path}")
    else:
        print("⚠️ 未检测到任何有效结果。")


# ========================
#   程序入口
# ========================
if __name__ == "__main__":
    input_dir = r"D:input"
    output_dir = r"D:output"
    model_path = r"D:runs\train\exp2\weights\best.pt"

    batch_process(input_dir, output_dir, model_path)
