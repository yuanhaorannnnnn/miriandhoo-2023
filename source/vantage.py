"""Standing, just before reaching the outdoor table. Keep the posts vertical."""
def lunch_view():
    cam=shot(34)
    print('OLD camera',cam.location[:],cam.data.lens,cam.data.shift_x,cam.data.shift_y)
    cam.location.z+=.314
    cam.data.lens=39.872
    cam.data.shift_x=-.0421
    cam.data.shift_y=-.0506
    bpy.context.view_layer.update()
lunch_view()
