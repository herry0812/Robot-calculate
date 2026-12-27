import os
import numpy as np
import vtk
from vtk.util.numpy_support import numpy_to_vtk, numpy_to_vtkIdTypeArray

import cadquery as cq
import nn_double_gear as model

OUT = "preview"
os.makedirs(OUT, exist_ok=True)

TOL, ANG = 0.02, 0.12


def to_polydata(shape, tol=TOL, ang=ANG):
    verts, tris = shape.tessellate(tol, ang)
    v = np.array([[p.x, p.y, p.z] for p in verts], dtype=float)
    t = np.array(tris, dtype=np.int64)

    points = vtk.vtkPoints()
    points.SetData(numpy_to_vtk(v, deep=True))

    offs = np.arange(0, 3 * t.shape[0] + 1, 3, dtype=np.int64)
    cells = vtk.vtkCellArray()
    cells.SetData(
        numpy_to_vtkIdTypeArray(offs, deep=True),
        numpy_to_vtkIdTypeArray(t.reshape(-1), deep=True),
    )

    pd = vtk.vtkPolyData()
    pd.SetPoints(points)
    pd.SetPolys(cells)
    return pd


def add_part(ren, shape, color, metallic=0.85, roughness=0.3,
             half_cut=False, edge_color=(0.10, 0.11, 0.13)):
    if half_cut:
        cutter = cq.Workplane("XY").box(120, 120, 160).translate((0, -60, 10)).val()
        shape = shape.cut(cutter)
        if not shape.Solids():
            return

    pd = to_polydata(shape)
    nrm = vtk.vtkPolyDataNormals()
    nrm.SetInputData(pd)
    nrm.SetFeatureAngle(35)
    nrm.ConsistencyOn()
    nrm.SplittingOff()
    nrm.Update()
    surf = nrm.GetOutput()

    mapper = vtk.vtkPolyDataMapper()
    mapper.SetInputData(surf)
    mapper.ScalarVisibilityOff()
    actor = vtk.vtkActor()
    actor.SetMapper(mapper)
    prop = actor.GetProperty()
    prop.SetInterpolationToGouraud()
    prop.SetColor(*color)
    prop.SetAmbient(0.32)
    prop.SetDiffuse(0.72)
    prop.SetSpecular(0.35)
    prop.SetSpecularPower(35.0)
    ren.AddActor(actor)

    fe = vtk.vtkFeatureEdges()
    fe.SetInputData(surf)
    fe.BoundaryEdgesOff()
    fe.NonManifoldEdgesOff()
    fe.ManifoldEdgesOff()
    fe.FeatureEdgesOn()
    fe.SetFeatureAngle(32)
    fe.ColoringOff()

    em = vtk.vtkPolyDataMapper()
    em.SetInputConnection(fe.GetOutputPort())
    em.ScalarVisibilityOff()
    ea = vtk.vtkActor()
    ea.SetMapper(em)
    ep = ea.GetProperty()
    ep.SetColor(*edge_color)
    ep.SetLineWidth(1.1)
    ep.SetAmbient(0.35)
    ep.SetDiffuse(0.65)
    ren.AddActor(ea)


def setup(ren, direction, up=(0, 0, 1), zoom=1.0):
    ren.SetBackground(0.95, 0.96, 0.97)

    lk = vtk.vtkLightKit()
    lk.SetKeyLightIntensity(0.9)
    lk.SetKeyToFillRatio(3.0)
    lk.SetKeyToHeadRatio(3.5)
    lk.SetKeyToBackRatio(4.0)
    lk.AddLightsToRenderer(ren)

    b = np.array(ren.ComputeVisiblePropBounds()).reshape(3, 2)
    center = b.mean(axis=1)
    cam = ren.GetActiveCamera()
    cam.ParallelProjectionOn()
    d = np.array(direction, dtype=float)
    d /= np.linalg.norm(d)
    cam.SetFocalPoint(*center)
    cam.SetPosition(*(center + d * 600.0))
    cam.SetViewUp(*up)
    ren.ResetCamera()
    cam.Zoom(zoom)
    ren.ResetCameraClippingRange()


def save(ren, path, size=(1500, 1200), ss=2):
    rw = vtk.vtkRenderWindow()
    rw.SetOffScreenRendering(1)
    rw.AddRenderer(ren)
    rw.SetSize(*size)
    rw.SetMultiSamples(4)
    rw.Render()

    w2i = vtk.vtkWindowToImageFilter()
    w2i.SetInput(rw)
    w2i.SetScale(ss)
    w2i.ReadFrontBufferOff()
    w2i.Update()

    wr = vtk.vtkPNGWriter()
    wr.SetFileName(path)
    wr.SetInputConnection(w2i.GetOutputPort())
    wr.Write()
    rw.Finalize()
    print("saved", path)


def new_ren():
    return vtk.vtkRenderer()


STEEL = (0.80, 0.83, 0.86)
BRONZE = (0.84, 0.60, 0.33)
BLUE = (0.40, 0.57, 0.78)


def scene_single(shape, color, direction, up, zoom, path, metallic=0.85, roughness=0.28):
    ren = new_ren()
    add_part(ren, shape, color, metallic, roughness)
    setup(ren, direction, up, zoom)
    save(ren, path)


def scene_assembly(half_cut, direction, up, zoom, path):
    ren = new_ren()
    add_part(ren, model.big_gear.val(), STEEL, half_cut=half_cut)
    add_part(ren, model.small_gear.val(), BRONZE, half_cut=half_cut)
    add_part(ren, model.sleeve.val(), BLUE, metallic=0.7, roughness=0.35, half_cut=half_cut)
    setup(ren, direction, up, zoom)
    save(ren, path)


# 单件预览
scene_single(model.big_gear.val(), STEEL, (1.0, -1.0, 0.85), (0, 0, 1), 1.25,
             f"{OUT}/01_big_gear_z15_iso.png")
scene_single(model.small_gear.val(), BRONZE, (1.0, -1.0, 0.85), (0, 0, 1), 1.25,
             f"{OUT}/02_small_gear_z14_iso.png")
scene_single(model.sleeve.val(), BLUE, (1.0, -1.0, 0.75), (0, 0, 1), 0.90,
             f"{OUT}/03_sleeve_iso.png")

# 总成
scene_assembly(False, (1.0, -1.0, 0.60), (0, 0, 1), 1.22, f"{OUT}/04_assembly_iso.png")
scene_assembly(False, (0.0, -1.0, 0.0), (0, 0, 1), 1.30, f"{OUT}/05_assembly_front.png")
scene_assembly(True, (1.0, -1.0, 0.60), (0, 0, 1), 1.22, f"{OUT}/06_assembly_section_iso.png")

# 齿形俯视（端面齿廓检查）
scene_single(model.big_gear.val(), STEEL, (0.0, -0.08, 1.0), (0, 1, 0), 1.1,
             f"{OUT}/07_big_gear_top.png")
scene_assembly(False, (0.0, -0.08, 1.0), (0, 1, 0), 1.1, f"{OUT}/08_assembly_top.png")
print("preview done")
