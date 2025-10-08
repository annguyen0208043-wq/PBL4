from ultralytics import YOLO 

def main():

    model = YOLO("yolo11n.pt")

    model.train(
        data="data.yaml",
        epochs=50,
        imgsz=416,
        device="cpu",
        batch=16
    )
    metrics = model.val()
    print(metrics)

if __name__ == "__main__":
    main()