import cadquery as cq
from math import pi, radians, cos, sin, tan, acos

# ============================================================
# NN型少齿差行星减速器 名义装配 STEP 生成
# 固定内齿圈 zB=61
# 输出内齿圈 zD=60
# 双联行星轮大端 zE=15，小端 zC=14
# m=1.0, 中心距 a=23, 4个行星轮均布
# 齿轮包络总宽 20 mm，整体名义外形 Ø80 × 约34 mm
# ============================================================

M = 1.0
ALPHA_DEG = 20.0
CENTER_R = 23.0
N_PLANET = 4
HOLE_D = 8.0

# ------------------------------------------------------------
# 外齿轮轮廓点
# ------------------------------------------------------------
def external_gear_points(z, m, alpha_deg, x, n=18):
    alpha = radians(alpha_deg)
    r = m * z / 2.0
    rb = r * cos(alpha)
    ra = r + m * (1.0 + x)
    rf = r - m * (1.25 - x)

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

        pts.append((rf, phi - theta_base))
        pts.append((rb, phi - theta_base))

        for j in range(n + 1):
            R = rb + (ra - rb) * j / n
            th = theta_at_R(R)
            pts.append((R, phi - th))

        th_ra = theta_at_R(ra)
        for j in range(1, 6):
            ang = (phi - th_ra) + (2.0 * th_ra) * j / 5.0
            pts.append((ra, ang))

        for j in range(n + 1):
            R = ra - (ra - rb) * j / n
            th = theta_at_R(R)
            pts.append((R, phi + th))

        pts.append((rb, phi + theta_base))
        pts.append((rf, phi + theta_base))

        next_phi = phi + pitch
        start = phi + theta_base
        end = next_phi - theta_base
        for j in range(1, 6):
            ang = start + (end - start) * j / 5.0
            pts.append((rf, ang))

    xy = [(R * cos(a), R * sin(a)) for R, a in pts]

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


def make_external_gear(z, m, x, width, z0, hole_d=8.0):
    pts = external_gear_points(z, m, ALPHA_DEG, x)
    body = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(width)
        .translate((0, 0, z0))
    )
    hole = (
        cq.Workplane("XY")
        .circle(hole_d / 2.0)
        .extrude(width + 2.0)
        .translate((0, 0, z0 - 1.0))
    )
    return body.cut(hole).val()


# ------------------------------------------------------------
# 内齿圈内齿槽近似轮廓
# 内齿圈内孔：齿顶半径小，齿根/槽底半径大
# ------------------------------------------------------------
def internal_gear_points(z, m):
    r = m * z / 2.0
    ra = r - m              # 内齿顶半径，材料凸向中心
    rf = r + 1.25 * m       # 内齿根/槽底半径
    pitch = 2.0 * pi / z
    pts = []

    offsets = [
        (-0.50, rf), (-0.35, rf), (-0.25, rf),
        (-0.15, ra), (0.00, ra), (0.15, ra),
        (0.25, rf), (0.35, rf), (0.50, rf),
    ]

    for i in range(z):
        phi = i * pitch
        for off, R in offsets:
            ang = phi + off * pitch
            pts.append((R * cos(ang), R * sin(ang)))

    clean = []
    for p in pts:
        if not clean:
            clean.append(p)
        else:
            dx = p[0] - clean[-1][0]
            dy = p[1] - clean[-1][1]
            if abs(dx) > 1e-7 or abs(dy) > 1e-7:
                clean.append(p)
    return clean


def make_internal_ring(z, m, width, z0, outer_d):
    outer = (
        cq.Workplane("XY")
        .circle(outer_d / 2.0)
        .extrude(width)
        .translate((0, 0, z0))
    )
    pts = internal_gear_points(z, m)
    inner_cut = (
        cq.Workplane("XY")
        .polyline(pts)
        .close()
        .extrude(width + 2.0)
        .translate((0, 0, z0 - 1.0))
    )
    return outer.cut(inner_cut).val()


def place(shape, angle_deg, radius=0.0, z=0.0):
    a = radians(angle_deg)
    return (
        shape
        .rotate((0, 0, 0), (0, 0, 1), angle_deg)
        .translate((radius * cos(a), radius * sin(a), z))
    )


# ------------------------------------------------------------
# 1. 固定内齿圈 zB=61，齿宽9，z=0..9
# ------------------------------------------------------------
fixed_ring = make_internal_ring(
    z=61, m=M, width=9.0, z0=0.0, outer_d=71.5
)

# ------------------------------------------------------------
# 2. 输出内齿圈 zD=60，齿宽10，z=10..20
# ------------------------------------------------------------
output_ring = make_internal_ring(
    z=60, m=M, width=10.0, z0=10.0, outer_d=70.5
)

# 输出内齿圈连接筒 z=20..24，外径70.5，内径58
output_neck = (
    cq.Workplane("XY")
    .circle(70.5 / 2.0)
    .extrude(4.0)
    .translate((0, 0, 20.0))
    .cut(
        cq.Workplane("XY")
        .circle(58.0 / 2.0)
        .extrude(6.0)
        .translate((0, 0, 19.0))
    )
    .val()
)

# 输出法兰 z=24..27，外径78，内径58
output_flange = (
    cq.Workplane("XY")
    .circle(78.0 / 2.0)
    .extrude(3.0)
    .translate((0, 0, 24.0))
    .cut(
        cq.Workplane("XY")
        .circle(58.0 / 2.0)
        .extrude(5.0)
        .translate((0, 0, 23.0))
    )
    .val()
)

# ------------------------------------------------------------
# 3. 4组双联行星轮，大端 z=15 宽9，小端 z=14 宽10
#    组合总宽 20，内孔Ø8，连接套外Ø8/内Ø6
# ------------------------------------------------------------
planet_shapes = []

for i in range(N_PLANET):
    ang = i * 360.0 / N_PLANET

    big = make_external_gear(
        z=15, m=M, x=0.30, width=9.0, z0=0.0, hole_d=HOLE_D
    )
    small = make_external_gear(
        z=14, m=M, x=0.35, width=10.0, z0=10.0, hole_d=HOLE_D
    )

    sleeve = (
        cq.Workplane("XY")
        .circle(8.0 / 2.0)
        .extrude(20.0)
        .cut(
            cq.Workplane("XY")
            .circle(6.0 / 2.0)
            .extrude(22.0)
            .translate((0, 0, -1.0))
        )
        .val()
    )

    planet_shapes.append(place(big, ang, CENTER_R, 0.0))
    planet_shapes.append(place(small, ang, CENTER_R, 0.0))
    planet_shapes.append(place(sleeve, ang, CENTER_R, 0.0))

# ------------------------------------------------------------
# 4. 行星架：左侧板 + 4根销轴 + 输入轴
# ------------------------------------------------------------
carrier_plate = (
    cq.Workplane("XY")
    .circle(63.0 / 2.0)
    .extrude(4.0)
    .translate((0, 0, -4.0))
    .cut(
        cq.Workplane("XY")
        .circle(8.0 / 2.0)
        .extrude(6.0)
        .translate((0, 0, -5.0))
    )
    .val()
)

input_shaft = (
    cq.Workplane("XY")
    .circle(8.0 / 2.0)
    .extrude(10.0)
    .translate((0, 0, -14.0))
    .val()
)

pin_shapes = []
for i in range(N_PLANET):
    ang = i * 360.0 / N_PLANET
    pin = (
        cq.Workplane("XY")
        .circle(6.0 / 2.0)
        .extrude(28.0)
        .translate((0, 0, -4.0))
        .val()
    )
    pin_shapes.append(place(pin, ang, CENTER_R, 0.0))

# ------------------------------------------------------------
# 5. 壳体：外筒 + 左端盖
# ------------------------------------------------------------
housing_outer = (
    cq.Workplane("XY")
    .circle(80.0 / 2.0)
    .extrude(28.0)
    .translate((0, 0, -4.0))
)
housing_inner = (
    cq.Workplane("XY")
    .circle(72.0 / 2.0)
    .extrude(30.0)
    .translate((0, 0, -5.0))
)
housing = housing_outer.cut(housing_inner).val()

left_cover = (
    cq.Workplane("XY")
    .circle(80.0 / 2.0)
    .extrude(3.0)
    .translate((0, 0, -7.0))
    .cut(
        cq.Workplane("XY")
        .circle(10.0 / 2.0)
        .extrude(5.0)
        .translate((0, 0, -8.0))
    )
    .val()
)

# ------------------------------------------------------------
# 6. 汇总装配并导出
# ------------------------------------------------------------
all_shapes = [
    fixed_ring,
    output_ring,
    output_neck,
    output_flange,
    carrier_plate,
    input_shaft,
    housing,
    left_cover,
]

all_shapes += planet_shapes
all_shapes += pin_shapes

assembly = cq.Compound.makeCompound(all_shapes)

cq.exporters.export(assembly, "NN_reducer_assembly.step")
cq.exporters.export(fixed_ring, "NN_fixed_ring_z61.step")
cq.exporters.export(output_ring, "NN_output_ring_z60.step")
cq.exporters.export(carrier_plate, "NN_carrier_plate.step")
cq.exporters.export(housing, "NN_housing.step")

# 导出单组双联行星轮
single_big = make_external_gear(15, M, 0.30, 9.0, 0.0, HOLE_D)
single_small = make_external_gear(14, M, 0.35, 10.0, 10.0, HOLE_D)
single_sleeve = (
    cq.Workplane("XY")
    .circle(8.0 / 2.0)
    .extrude(20.0)
    .cut(
        cq.Workplane("XY")
        .circle(6.0 / 2.0)
        .extrude(22.0)
        .translate((0, 0, -1.0))
    )
    .val()
)
planet_compound = cq.Compound.makeCompound(
    [single_big, single_small, single_sleeve]
)
cq.exporters.export(planet_compound, "NN_planet_z15_z14.step")

print("已生成：")
print("  NN_reducer_assembly.step       整个减速器名义装配")
print("  NN_fixed_ring_z61.step         固定内齿圈")
print("  NN_output_ring_z60.step        输出内齿圈")
print("  NN_planet_z15_z14.step         单组双联行星轮")
print("  NN_carrier_plate.step          行星架侧板")
print("  NN_housing.step                壳体外筒")
