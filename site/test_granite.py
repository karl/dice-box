"""Render the actual WebGL2-compatible GLSL in a headless OpenGL ES 3 context.

Linux with Mesa EGL and PyOpenGL: python site/test_granite.py
"""
import json
import os
import subprocess
from pathlib import Path

os.environ.setdefault("PYOPENGL_PLATFORM", "egl")
os.environ.setdefault("EGL_PLATFORM", "surfaceless")
import numpy as np
from OpenGL import EGL, GLES3 as GL
from OpenGL.GL.shaders import compileProgram, compileShader

ROOT = Path(__file__).resolve().parent.parent
shader = json.loads(subprocess.check_output(
    ["node", "--input-type=module", "-e",
     "import { graniteShader } from './site/granite.js'; console.log(JSON.stringify(graniteShader))"],
    cwd=ROOT, text=True,
))

size = 512
display = EGL.eglGetDisplay(EGL.EGL_DEFAULT_DISPLAY)
major, minor = EGL.EGLint(), EGL.EGLint()
assert EGL.eglInitialize(display, major, minor)
assert EGL.eglBindAPI(EGL.EGL_OPENGL_ES_API)
attrs = (EGL.EGLint * 15)(
    EGL.EGL_SURFACE_TYPE, EGL.EGL_PBUFFER_BIT,
    EGL.EGL_RENDERABLE_TYPE, 0x0040,  # EGL_OPENGL_ES3_BIT
    EGL.EGL_RED_SIZE, 8, EGL.EGL_GREEN_SIZE, 8, EGL.EGL_BLUE_SIZE, 8,
    EGL.EGL_ALPHA_SIZE, 8, EGL.EGL_DEPTH_SIZE, 0, EGL.EGL_NONE,
)
configs = (EGL.EGLConfig * 1)()
count = EGL.EGLint()
assert EGL.eglChooseConfig(display, attrs, configs, 1, count) and count.value
surface = EGL.eglCreatePbufferSurface(display, configs[0], (EGL.EGLint*5)(
    EGL.EGL_WIDTH, size, EGL.EGL_HEIGHT, size, EGL.EGL_NONE))
context = EGL.eglCreateContext(display, configs[0], EGL.EGL_NO_CONTEXT,
                               (EGL.EGLint*3)(EGL.EGL_CONTEXT_CLIENT_VERSION, 3, EGL.EGL_NONE))
assert EGL.eglMakeCurrent(display, surface, surface, context)
program = compileProgram(
    compileShader("""#version 300 es
    void main() {
      vec2 p = vec2((gl_VertexID << 1) & 2, gl_VertexID & 2);
      gl_Position = vec4(p * 2.0 - 1.0, 0.0, 1.0);
    }""", GL.GL_VERTEX_SHADER),
    compileShader("""#version 300 es
    precision highp float;
    uniform vec3 origin, u, v;
    out vec4 colour;
    """ + shader + """
    void main() {
      vec2 ab = (gl_FragCoord.xy / 512.0 - .5) * 28.0;
      float fleck = graniteSpeckle(origin + ab.x*u + ab.y*v);
      colour = vec4(vec3(fleck), 1.0);
    }""", GL.GL_FRAGMENT_SHADER),
    validate=False,
)
GL.glUseProgram(program)
GL.glViewport(0, 0, size, size)


def render(o, u, v):
    for name, value in (("origin", o), ("u", u), ("v", v)):
        GL.glUniform3f(GL.glGetUniformLocation(program, name), *value)
    GL.glDrawArrays(GL.GL_TRIANGLES, 0, 3)
    pixels = np.empty((size, size, 4), dtype=np.uint8)
    GL.glReadPixels(0, 0, size, size, GL.GL_RGBA, GL.GL_UNSIGNED_BYTE, pixels)
    return pixels[:, :, 0].astype(float) / 255


x, y, z = (1,0,0), (0,1,0), (0,0,1)
q = 2**-.5
for name, plane in {
    "flatBed": ((0,0,0), x, y),
    "flatOffset": ((0,0,.35), x, y),
    "end": ((0,0,0), y, z),
    "side": ((0,0,0), x, z),
    "bevel": ((0,0,0), x, (0,q,q)),
}.items():
    p = render(*plane)
    coverage, mean = (p > .25).mean(), p.mean()
    print(f"{name}: {coverage:.2%} visible flecks; {mean:.2%} mean mask")
    assert .004 < coverage < .04, (name, coverage)
    assert .003 < mean < .025, (name, mean)

delta = np.abs(render((0,0,.7-.00001),x,y) - render((0,0,.7+.00001),x,y)).mean()
assert delta < .0005, delta
print(f"Continuous across cell boundary: mean difference {delta:.6f}")

EGL.eglMakeCurrent(display, EGL.EGL_NO_SURFACE, EGL.EGL_NO_SURFACE, EGL.EGL_NO_CONTEXT)
EGL.eglDestroyContext(display, context)
EGL.eglDestroySurface(display, surface)
EGL.eglTerminate(display)
