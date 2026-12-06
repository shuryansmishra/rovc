# FreeCAD startup script to load ROVC project and center the 3D view
import os
import FreeCAD as App
import FreeCADGui as Gui

cad_dir = "/Users/shuryansmishra/Desktop/rovc1/cad"
fcstd_path = os.path.join(cad_dir, "DTU_ROVC_2026_Full_Assembly.FCStd")

print(f"Loading assembly: {fcstd_path}")
doc = App.openDocument(fcstd_path)
Gui.setActiveDocument(doc)
if Gui.ActiveDocument and Gui.ActiveDocument.ActiveView:
    Gui.ActiveDocument.ActiveView.viewAxometric()
    Gui.ActiveDocument.ActiveView.fitAll()
    print("3D view centered and set to Axometric!")

