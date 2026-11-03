import sys
from naoqi import ALProxy


def main(robotIP, port):
    motionProxy = ALProxy("ALMotion", robotIP, port)
    motionProxy.setStiffnesses("Body", 1.0)

    arms = ["LShoulderPitch", "LShoulderRoll", "LElbowYaw", "LElbowRoll",
            "RShoulderPitch", "RShoulderRoll", "RElbowYaw", "RElbowRoll"]
    rolls = ["LHipRoll", "RHipRoll", "LAnkleRoll", "RAnkleRoll"]
    pitches = ["LKneePitch", "RKneePitch", "LHipPitch", "RHipPitch",
               "LAnklePitch", "RAnklePitch"]
    names = arms + rolls + pitches + ["HeadYaw"]
    base = dict(zip(names, motionProxy.getAngles(names, True)))

    high = [0.00, -0.90, 1.57, 1.45]
    low = [1.50, -0.25, 1.20, 0.40]

    def arm(side, pose):
        p, r, y, e = pose
        if side == "L":
            return [p, -r, -y, -e]
        return [p, r, y, e]

    beats = [1.0, 2.2, 3.4, 4.6, 5.8, 7.0]
    mids = [1.6, 2.8, 4.0, 5.2, 6.4]
    end = 8.2
    sway = 0.25
    dip = 0.20
    turn = 0.50

    keys = dict((n, []) for n in names)

    for i, t in enumerate(beats):
        left = i % 2 == 0
        pose = arm("L", low if left else high) + arm("R", high if left else low)
        for n, v in zip(arms, pose):
            keys[n].append((t, v))
        d = -sway if left else sway
        keys["LHipRoll"].append((t, base["LHipRoll"] + d))
        keys["RHipRoll"].append((t, base["RHipRoll"] + d))
        keys["LAnkleRoll"].append((t, base["LAnkleRoll"] - d))
        keys["RAnkleRoll"].append((t, base["RAnkleRoll"] - d))
        keys["HeadYaw"].append((t, turn if left else -turn))
        for side in ("L", "R"):
            keys[side + "KneePitch"].append((t, base[side + "KneePitch"] + dip))
            keys[side + "HipPitch"].append((t, base[side + "HipPitch"] - dip / 2))
            keys[side + "AnklePitch"].append((t, base[side + "AnklePitch"] - dip / 2))

    for t in mids:
        for n in pitches:
            keys[n].append((t, base[n]))

    angleLists = []
    timeLists = []
    for n in names:
        frames = sorted(keys[n]) + [(end, base[n])]
        timeLists.append([f[0] for f in frames])
        angleLists.append([f[1] for f in frames])

    motionProxy.angleInterpolation(names, angleLists, timeLists, True)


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
