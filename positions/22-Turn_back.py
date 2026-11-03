import sys
import time
import motion
from naoqi import ALProxy


def main(robotIP, port):
    motionProxy = ALProxy("ALMotion", robotIP, port)
    postureProxy = ALProxy("ALRobotPosture", robotIP, port)
    motionProxy.stiffnessInterpolation("Body", 1.0, 1.0)
    postureProxy.goToPosture("StandInit", 0.8)

    motionProxy.wbEnable(True)
    motionProxy.wbFootState("Fixed", "LLeg")
    motionProxy.wbFootState("Plane", "RLeg")
    motionProxy.positionInterpolation("Torso", motion.FRAME_ROBOT,
                                      [0.0, 0.0, 0.15, 0.0, 0.0, -0.05], 63, 3.0, False)
    motionProxy.wbEnable(False)
    time.sleep(3)

    motionProxy.wbEnable(True)
    motionProxy.wbFootState("Fixed", "RLeg")
    motionProxy.wbFootState("Plane", "LLeg")
    postureProxy.goToPosture("StandInit", 0.8)
    motionProxy.wbEnable(False)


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
