import sys
from naoqi import ALProxy


def main(robotIP, port):
    motionProxy = ALProxy("ALMotion", robotIP, port)
    motionProxy.setStiffnesses("Body", 1.0)

    arm = ["ShoulderPitch", "ShoulderRoll", "ElbowYaw", "ElbowRoll", "WristYaw", "Hand"]
    rarm = ["R" + j for j in arm]
    larm = ["L" + j for j in arm]
    rolls = ["LHipRoll", "RHipRoll", "LAnkleRoll", "RAnkleRoll"]
    pitches = ["LKneePitch", "RKneePitch", "LHipPitch", "RHipPitch",
               "LAnklePitch", "RAnklePitch"]
    names = rarm + larm + rolls + pitches + ["HeadYaw"]
    base = dict(zip(names, motionProxy.getAngles(names, True)))

    poses = [
        [0.00, 0.00, 1.57, 0.04, -1.50, 1.00],
        [0.00, 0.00, 1.57, 0.04, 1.50, 1.00],
        [0.45, 0.25, 1.45, 1.54, 0.00, 0.30],
        [-1.40, -0.20, 1.60, 1.54, 0.00, 0.30],
        [1.45, 0.31, 1.90, 0.80, 0.00, 0.30],
        [1.40, -0.90, 0.50, 1.50, 0.00, 0.30],
    ]

    def mirror(p):
        return [p[0], -p[1], -p[2], -p[3], -p[4], p[5]]

    beat = 0.6
    first = 0.8
    times = [first + k * beat for k in range(16)]
    end = times[-1] + 1.0
    sway = 0.28
    groove = 0.10
    dip = 0.35
    turn = 0.25
    pulse = 0.4607
    offset = 0.09
    bounce = 0.25

    keys = dict((n, []) for n in names)

    r_pose = None
    l_pose = None
    for k in range(12):
        t = times[k]
        step = k // 2
        if k % 2 == 0:
            r_pose = poses[step]
        else:
            l_pose = mirror(poses[step])
        if r_pose is not None:
            for n, v in zip(rarm, r_pose):
                keys[n].append((t, v))
        if l_pose is not None:
            for n, v in zip(larm, l_pose):
                keys[n].append((t, v))

    for k in range(12, 16):
        t = times[k]
        for n, v in zip(rarm, r_pose):
            keys[n].append((t, v))
        for n, v in zip(larm, l_pose):
            keys[n].append((t, v))

    for k, side in zip(range(1, 11, 2), (-1, 1, -1, 1, -1)):
        t = times[k]
        d = side * groove
        keys["LHipRoll"].append((t, base["LHipRoll"] + d))
        keys["RHipRoll"].append((t, base["RHipRoll"] + d))
        keys["LAnkleRoll"].append((t, base["LAnkleRoll"] - d))
        keys["RAnkleRoll"].append((t, base["RAnkleRoll"] - d))
    for n in rolls + ["HeadYaw"]:
        keys[n].append((times[11], base[n]))

    for k, side in zip(range(12, 15), (-1, 1, -1)):
        t = times[k]
        d = side * sway
        keys["LHipRoll"].append((t, base["LHipRoll"] + d))
        keys["RHipRoll"].append((t, base["RHipRoll"] + d))
        keys["LAnkleRoll"].append((t, base["LAnkleRoll"] - d))
        keys["RAnkleRoll"].append((t, base["RAnkleRoll"] - d))
        keys["HeadYaw"].append((t, -side * turn))

    t = times[15]
    for n in rolls + ["HeadYaw"]:
        keys[n].append((t, base[n]))

    def bend(t, amount):
        for s in ("L", "R"):
            keys[s + "KneePitch"].append((t, base[s + "KneePitch"] + amount))
            keys[s + "HipPitch"].append((t, base[s + "HipPitch"] - amount / 2))
            keys[s + "AnklePitch"].append((t, base[s + "AnklePitch"] - amount / 2))

    k = 0
    while True:
        t = offset + k * pulse
        if t > times[15] - 0.4:
            break
        if t >= 0.4:
            bend(t, bounce)
        if 0.4 <= t + pulse / 2 <= times[15] - 0.3:
            bend(t + pulse / 2, 0.03)
        k += 1
    bend(times[15], dip)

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
