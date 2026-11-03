import sys
import time
from naoqi import ALProxy


def main(robotIP, port):
    motionProxy = ALProxy("ALMotion", robotIP, port)

    motionProxy.setStiffnesses("RArm", 1.0)
    motionProxy.setStiffnesses("LArm", 1.0)
    motionProxy.setStiffnesses("Head", 1.0)

    names = ["RShoulderPitch", "RShoulderRoll", "RElbowYaw", "RElbowRoll", "RHand", "HeadYaw",
             "LShoulderPitch", "LShoulderRoll", "LElbowYaw", "LElbowRoll", "LWristYaw", "LHand"]

    angleLists = [
        [-0.90, 1.40],
        [-0.35, -0.10],
        [1.20, 1.20],
        [1.00, 0.40, 1.20, 0.40, 1.20, 0.40],
        [1.00, 0.30],
        [-0.25, 0.00],
        [1.40],
        [0.30],
        [-1.38],
        [-1.01],
        [0.00],
        [0.25],
    ]

    timeLists = [
        [1.0, 4.4],
        [1.0, 4.4],
        [1.0, 4.4],
        [1.0, 1.6, 2.2, 2.8, 3.4, 4.4],
        [1.0, 4.4],
        [1.0, 4.4],
        [1.0],
        [1.0],
        [1.0],
        [1.0],
        [1.0],
        [1.0],
    ]

    motionProxy.angleInterpolation(names, angleLists, timeLists, True)
    time.sleep(0.2)


if __name__ == "__main__":
    robotIP = "127.0.0.1"
    port = 9559
    if len(sys.argv) <= 1:
        print "(robotIP default: 127.0.0.1)"
    elif len(sys.argv) <= 2:
        robotIP = sys.argv[1]
    else:
        port = int(sys.argv[2])
        robotIP = sys.argv[1]
    main(robotIP, port)
