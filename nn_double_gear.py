import cadquery as cq
from math import pi, radians, cos, sin, tan, acos

# ============================================================
# NN型组合式双联行星轮
# 大端 z=15, 小端 z=14, m=1.0, 压力角20°
# 大端齿宽9, 小端齿宽10, 中间间隔1, 总宽20
# 两片齿轮内孔Ø8, 连接套外Ø8/内Ø6/长20
# ============================================================

M = 1.0
ALPHA_DEG = 20.0
HOLE_D = 8.0

def gear_points(z, m, alpha_deg, x, n=24):
    """
    生成直齿圆柱齿轮外轮廓点，单位mm。
    z: 齿数
    m: 模数
    alpha_deg: 压力角
    x: 变位系数
    n: 单侧渐开线分段数
    """
    alpha = radians(alpha_deg)
    r = m * z / 2.0
    rb = r * cos(alpha)
    ra = r + m * (1.0 + x)
    rf = r - m * (1.25 - x)

    # 分度圆半齿厚角
    half = (pi / 2.0 + 2.0 * x * tan(alpha)) / z
    inv_alpha = tan(alpha) - alpha
    theta_base = half + inv_alpha

    def theta_at_R(R):
        if R <= rb:
            return theta_base
        ratio = max(-1.0, min(1.0, rb / R))
        ar = acos(ratio)
        inv_r = tan(ar) - ar
        return half + inv_alpha - inv_r

    pts = []
    pitch = 2.0 * pi / z

    for i in range(z):
        phi = i * pitch

        # 左齿根径向段
        pts.append((rf, phi - theta_base))
        pts.append((rb, phi - theta_base))

        # 左渐开线 rb -> ra
        for j in range(n + 1):
            R = rb + (ra - rb) * j / n
            th = theta_at_R(R)
            pts.append((R, phi - th))

        # 齿顶圆弧：左齿顶 -> 右齿顶
        th_ra = theta_at_R(ra)
        for j in range(1, 6):
            ang = (phi - th_ra) + (2.0 * th_ra) * j / 5.0
            pts.append((ra, ang))

        # 右渐开线 ra -> rb
        for j in range(n + 1):
            R = ra - (ra - rb) * j / n
            th = theta_at_R(R)
            pts.append((R, phi + th))

        # 右基圆、右齿根
        pts.append((rb, phi + theta_base))
        pts.append((rf, phi + theta_base))

        # 齿根圆弧：当前齿右齿根 -> 下一齿左齿根
        next_phi = phi + pitch
        start = phi + theta_base
        end = next_phi - theta_base
        for j in range(1, 6):
            ang = start + (end - start) * j / 5.0
            pts.append((rf, ang))

    # 极坐标转笛卡尔
    xy = [(R * cos(a), R * sin(a)) for R, a in pts]

    # 去除连续重复点
    clean = []
    for p in xy:
        if not clean:
            clean.append(p)
        else:
            dx = p[0] - clean[-1][0]
            dy = p[1] - clean[-1][1]
            if abs(dx) > 1e-7 or abs(dy) > 1e-7:
                clean.append(p)
    return clean


def make_gear(z, m, x, width, z0, hole_d=8.0):
    pts = gear_points(z, m, ALPHA_DEG, x)
    body = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(width)
    )

    # 中心孔
    hole = (
        cq.Workplane("XY")
        .circle(hole_d / 2.0)
        .extrude(width + 2.0)
        .translate((0, 0, -1.0))
    )
    body = body.cut(hole)
    body = body.translate((0, 0, z0))
    return body


# 大端齿轮 z=15，齿宽9，位于 z=0..9
big_gear = make_gear(
    z=15,
    m=M,
    x=0.30,
    width=9.0,
    z0=0.0,
    hole_d=HOLE_D
)

# 小端齿轮 z=14，齿宽10，位于 z=10..20
small_gear = make_gear(
    z=14,
    m=M,
    x=0.35,
    width=10.0,
    z0=10.0,
    hole_d=HOLE_D
)

# 连接套：外径Ø8，内径Ø6，长20
sleeve_outer = cq.Workplane("XY").circle(4.0).extrude(20.0)
sleeve_inner = (
    cq.Workplane("XY")
    .circle(3.0)
    .extrude(22.0)
    .translate((0, 0, -1.0))
)
sleeve = sleeve_outer.cut(sleeve_inner)

# 分别导出单件STEP
cq.exporters.export(big_gear.val(), "big_gear_z15_m1.step")
cq.exporters.export(small_gear.val(), "small_gear_z14_m1.step")
cq.exporters.export(sleeve.val(), "sleeve_od8_id6_L20.step")

# 组合总成STEP
assembly = cq.Compound.makeCompound([
    big_gear.val(),
    small_gear.val(),
    sleeve.val()
])
cq.exporters.export(assembly, "NN_double_gear_combo.step")

print("已生成：")
print("  big_gear_z15_m1.step")
print("  small_gear_z14_m1.step")
print("  sleeve_od8_id6_L20.step")
print("  NN_double_gear_combo.step")
