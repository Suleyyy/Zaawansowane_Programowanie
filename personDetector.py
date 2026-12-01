from ultralytics import YOLO

model = YOLO("yolo11n.pt")


def count_people(url: str) -> int:
    results = model.predict(source=url, classes=[0], verbose=False)
    if not results:
        return 0
    return len(results[0].boxes)
