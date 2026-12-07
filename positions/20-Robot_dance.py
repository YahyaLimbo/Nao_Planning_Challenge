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
    end = 8.2
    sway = 0.30
    turn = 0.50
    pulse = 0.4607
    offset = 0.117
    deep = 0.40
    light = 0.20
    lift = 0.35

    keys = dict((n, []) for n in names)

    def bend(side, t, knee, hip, ankle):
        keys[side + "KneePitch"].append((t, base[side + "KneePitch"] + knee))
        keys[side + "HipPitch"].append((t, base[side + "HipPitch"] - hip))
        keys[side + "AnklePitch"].append((t, base[side + "AnklePitch"] - ankle))

    lifts = {"L": [], "R": []}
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
        lifts["R" if left else "L"].append(t)

    for side in ("L", "R"):
        for t in lifts[side]:
            bend(side, t, deep + 2 * lift, deep / 2 + 1.3 * lift, deep / 2 + 0.7 * lift)
        k = 0
        while True:
            t = offset + k * pulse
            if t > end - 0.6:
                break
            down = deep if k % 2 == 0 else light
            for mark, amount in ((t, down), (t + pulse / 2, 0.05)):
                if mark < 0.3 or mark > end - 0.4:
                    continue
                if any(abs(mark - l) < 0.3 for l in lifts[side]):
                    continue
                bend(side, mark, amount, amount / 2, amount / 2)
            k += 1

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
