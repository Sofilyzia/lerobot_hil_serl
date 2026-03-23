import argparse
import cv2
from lerobot.cameras.opencv.configuration_opencv import OpenCVCameraConfig
from lerobot.cameras.opencv.camera_opencv import OpenCVCamera
from lerobot.cameras.configs import ColorMode, Cv2Rotation

# 1. 设置命令行参数解析器，让 Python 能从“外面”读取参数
parser = argparse.ArgumentParser(description="测试单个摄像头画面")
parser.add_argument(
    "--camera_id", 
    type=int, 
    default=0, 
    help="输入你要测试的摄像头索引编号，例如 0 或 2"
)
args = parser.parse_args()

print(f"🔌 准备加载摄像头索引: {args.camera_id} ...")

# 2. 根据外面传入的参数，动态选择对应的配置
if args.camera_id == 0:
    # 摄像头1 (默认前置，比如 15fps)
    config = OpenCVCameraConfig(
        index_or_path=0,
        fps=30,
        width=640,  
        height=480,
        color_mode=ColorMode.RGB,
        rotation=Cv2Rotation.NO_ROTATION
    )
elif args.camera_id == 2:
    # 摄像头2 (比如腕部，30fps)
    config = OpenCVCameraConfig(
        index_or_path=2,
        fps=30,
        width=640,  
        height=480,
        color_mode=ColorMode.RGB,
        rotation=Cv2Rotation.NO_ROTATION
    )

# 实例化并连接摄像头
camera = OpenCVCamera(config)
camera.connect()

print("正在打开摄像头画面... (在弹出的窗口中按下 'q' 键即可退出)")

try:
    # 2. 将原本的 for 循环改成 while True 无限循环，实现持续的视频流
    while True:
        frame = camera.async_read(timeout_ms=200)
        
        if frame is None:
            print("未能获取到画面，重试中...")
            continue
            
        # 3. 颜色通道转换
        # 由于你在配置中要求了 ColorMode.RGB，而 OpenCV 的 imshow 默认使用 BGR 格式
        # 如果不转换，你看到的画面颜色会很诡异（比如人脸变成阿凡达一样的蓝色）
        frame_bgr = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)

        # 4. 创建一个窗口并显示画面
        cv2.imshow("Camera Feed", frame_bgr)

        # 5. 刷新窗口，并监听键盘事件：按下小写字母 'q' 时退出循环
        # cv2.waitKey(1) 是必须的，否则画面会卡死无法刷新
        if cv2.waitKey(1) & 0xFF == ord('q'):
            print("退出视频流...")
            break

finally:
    # 6. 安全断开摄像头，并销毁所有 OpenCV 创建的窗口
    camera.disconnect()
    cv2.destroyAllWindows()
