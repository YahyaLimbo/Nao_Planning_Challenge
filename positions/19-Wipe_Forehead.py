import sys
import time
from naoqi import ALProxy


def main(robotIP, port):
    motionProxy = ALProxy("ALMotion", robotIP, port)

    motionProxy.setStiffnesses("RArm", 1.0)
    motionProxy.setStiffnesses("LArm", 1.0)
    motionProxy.setStiffnesses("Head", 1.0)

    names = ["RShoulderPitch", "RShoulderRoll", "RElbowYaw", "RElbowRoll", "RHand", "HeadPitch",
             "LShoulderPitch", "LShoulderRoll", "LElbowYaw", "LElbowRoll", "LWristYaw", "LHand"]

    angleLists = [
        [-0.40, -0.40, 1.40],
        [-0.15, -0.10],
        [1.60, 0.90, 1.70, 0.90, 1.20],
        [1.50, 1.50, 0.40],
        [0.60, 0.20],
        [0.15, 0.00],
        [1.40],
        [0.30],
        [-1.38],
        [-1.01],
        [0.00],
        [0.25],
    ]

    timeLists = [
        [1.2, 3.6, 4.6],
        [1.2, 4.6],
        [1.2, 2.0, 2.8, 3.6, 4.6],
        [1.2, 3.6, 4.6],
        [1.2, 4.6],
        [1.2, 4.6],
        [1.2],
        [1.2],
        [1.2],
        [1.2],
        [1.2],
        [1.2],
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
