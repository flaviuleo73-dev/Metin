import sys; sys.path.insert(0, __file__.rsplit('/', 1)[0])
from kit import *; import scenes
n, out = sys.argv[1:3]; reset(); setup(576, 768, 24); scenes.SCENES[n][0](); bpy.context.scene.render.threads_mode='FIXED'; bpy.context.scene.render.threads=2; render(out)
