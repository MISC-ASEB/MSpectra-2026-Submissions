from roboflow import Roboflow

rf = Roboflow(api_key="7lAhGrA2NBAYXGckEBGu")

# Free public cylinder dataset on Roboflow Universe
project = rf.workspace("hx-hezqh").project("barrel-detection-watkb")
version = project.version(6)
dataset = version.download("yolov8")

print("Dataset downloaded to:", dataset.location)   