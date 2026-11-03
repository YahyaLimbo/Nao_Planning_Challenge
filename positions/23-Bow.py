import sys
import time
from naoqi import ALProxy


def main(robotIP, port):
    motionProxy = ALProxy("ALMotion", robotIP, port)

    motionProxy.setStiffnesses("Body", 1.0)

    names = ["HeadYaw", "HeadPitch",
             "RShoulderPitch", "RShoulderRoll", "RElbowYaw", "RElbowRoll", "RWristYaw", "RHand",
             "LShoulderPitch", "LShoulderRoll", "LElbowYaw", "LElbowRoll", "LWristYaw", "LHand",
             "LHipPitch", "LKneePitch", "LAnklePitch",
             "RHipPitch", "RKneePitch", "RAnklePitch"]

    sweep = [0.00, 0.00,
             0.65, 0.30, 0.45, 1.40, 0.10, 0.60,
             0.00, 1.25, -1.40, -0.10, -0.50, 1.00,
             -0.45, 0.70, -0.35,
             -0.45, 0.70, -0.35]

    bow = [-0.25, 0.45,
           0.65, 0.30, 0.45, 1.40, 0.10, 0.60,
           -1.40, 1.00, -1.40, -0.05, -0.50, 1.00,
           -0.95, 0.85, -0.40,
           -0.95, 0.85, -0.40]

    rest = [0.00, 0.00,
            1.40, -0.30, 1.38, 1.01, 0.00, 0.25,
            1.40, 0.30, -1.38, -1.01, 0.00, 0.25,
            -0.45, 0.70, -0.35,
            -0.45, 0.70, -0.35]

    times = [1.0, 2.4, 3.6, 5.0]
    angleLists = [[a, b, b, c] for a, b, c in zip(sweep, bow, rest)]
    timeLists = [times] * len(names)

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
