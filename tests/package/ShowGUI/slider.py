import pygdk as GDK
GDK.init()
layer = GDK.createLayer("main")

slider = GDK.GUI.HSlider(
    u=-0.5, 
    v=0, 
    track_width=5, 
    track_length=300, 
    handle_radius=10, 
    min_value=0, 
    max_value=100, 
    step_value=0.1, 
    value=50, 
    border=GDK.Border(1, GDK.colors.WHITE)
)

label = GDK.GUI.Label(
    0, 0, str(slider.value)
)
label.stick(slider, GDK.Direction.BOTTOM)

@slider.OnValueChanged()
def on_valuechanged(new_value):
    label.set_text(str(new_value))    

layer.attach(label, slider)
layer.attach(
    GDK.GUI.VSlider(
        u=0.5, 
        v=0, 
        track_width=5, 
        track_length=200, 
        handle_radius=10, 
        min_value=0, 
        max_value=100, 
        step_value=5, 
        value=50, 
        border=GDK.Border(1, GDK.colors.WHITE)
    )
)

GDK.run()