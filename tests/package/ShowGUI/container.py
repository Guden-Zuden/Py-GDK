import pygdk as GDK
GDK.profile.resizable = True
GDK.profile.surface_fill_screen = True
GDK.init()

from random import randint

layer = GDK.createLayer("main")
layer.attach(
    GDK.GUI.GridContainer(
        0, 
        0, 
        None, 
        None, 
        items=[
            GDK.GUI.Box(0, 0, randint(50, 100), randint(50, 100), color=(255,0,0), border=GDK.Border(1, GDK.colors.WHITE))
              for i in range(30)
        ], 
        grid_col = 6, 
        grid_row=5,
        space=8
    )
)

GDK.run()