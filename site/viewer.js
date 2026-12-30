import * as T from 'three'
import { OrbitControls } from 'three/addons/controls/OrbitControls.js'
import { viewProgress, interpolateOrbit } from './view-transition.js'

export function viewer(canvas) {
  const renderer = new T.WebGLRenderer({ canvas, alpha: true, antialias: true })
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2))
  renderer.shadowMap.enabled = true
  renderer.shadowMap.type = T.PCFSoftShadowMap
  const scene = new T.Scene()
  const camera = new T.PerspectiveCamera(28, 1, 0.5, 2000)
  const controls = new OrbitControls(camera, canvas)
  controls.enableDamping = true
  controls.dampingFactor = 0.13
  controls.minDistance = 24
  controls.maxDistance = 1100
  controls.zoomSpeed = 1.3
  controls.panSpeed = 0.65
  controls.zoomToCursor = true
  controls.enablePan = true
  const material = new T.MeshStandardMaterial({ vertexColors: true })
  // Keep grain and flecks anchored to each printed part as the lid moves.
  const finish = { value: 0 }
  const accent = { value: new T.Color() }
  material.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, { finish, accent })
    shader.vertexShader =
      'varying vec3 printPoint;\n' +
      shader.vertexShader.replace(
        '#include <begin_vertex>',
        '#include <begin_vertex>\n printPoint = position;',
      )
    shader.fragmentShader =
      `
      varying vec3 printPoint;
      uniform int finish;
      uniform vec3 accent;
    ` +
      shader.fragmentShader.replace(
        '#include <color_fragment>',
        `
      if (finish == 1) {
        // Coextruded silk shows different colours from different directions.
        float shift = normalize(vViewPosition).x + 0.65 * normalize(vNormal).x;
        diffuseColor.rgb = mix(diffuse, accent, smoothstep(-0.26, 0.26, shift));
      } else if (finish == 2) {
        float ring = printPoint.y + printPoint.z + 0.6*sin(printPoint.x*0.13);
        diffuseColor.rgb *= 1.0 + 0.09*sin(ring*6.0) + 0.05*sin(ring*14.0);
      } else if (finish == 3) {
        // Red Granite: a near-solid terracotta polymer with sparse, dark
        // rounded inclusions. Use a 3D field (mm) rather than colouring
        // whole voxel cells, so the flecks remain fixed as the box rotates.
        vec3 fleckPoint = printPoint / 0.7;
        vec3 cell = floor(fleckPoint);
        vec3 random = fract(sin(vec3(
          dot(cell, vec3(127.1, 311.7, 74.7)),
          dot(cell, vec3(269.5, 183.3, 246.1)),
          dot(cell, vec3(113.5, 271.9, 124.6))
        )) * 43758.5453);
        vec3 centre = mix(vec3(.24), vec3(.76), random);
        float seed = fract(sin(dot(cell, vec3(179.2, 83.1, 193.3))) * 43758.5453);
        // Actual inclusion diameters vary from about 0.15 to 0.23 mm.
        float radius = mix(.105, .165, seed);
        float distanceToFleck = length(fract(fleckPoint) - centre);
        float pixelRadius = max(length(dFdx(fleckPoint)), length(dFdy(fleckPoint))) * .5;
        float edge = clamp(pixelRadius, .012, .24);
        float fleck = 1.0 - smoothstep(max(0.0, radius - edge), radius + edge, distanceToFleck);
        // Fade sub-pixel inclusions to avoid shimmering / noisy distant views.
        fleck *= min(1.0, radius * radius / max(pixelRadius * pixelRadius, .0001));
        if (seed < .25) fleck = 0.0;
        diffuseColor.rgb *= mix(1.0, .33, fleck);
      } else if (finish == 4) {
        // Approximate light scattered through red walls without revealing internal faces.
        float rim = 1.0 - abs(dot(normalize(vNormal),normalize(vViewPosition)));
        diffuseColor.rgb += vec3(.33,.025,.015)*rim*rim;
      }
      #include <color_fragment>
    `,
      )
  }
  const pieces = [0, 1].map(() => {
    const mesh = new T.Mesh(new T.BufferGeometry(), material)
    mesh.castShadow = true
    mesh.receiveShadow = true
    scene.add(mesh)
    return mesh
  })
  const [base, lid] = pieces
  base.rotation.x = -Math.PI / 2
  const ambient = new T.HemisphereLight(0xfffdf7, 0xffe9d8, 1.45)
  scene.add(ambient)
  const lights = [
    [[-50, 90, 25], 2.35, 0xfff9f0],
    [[60, 38, -65], 1.35, 0xfff8ef],
    [[30, 4, 60], 0.48, 0xf2f5ff],
  ].map(([pos, intensity, color]) => {
    const light = new T.DirectionalLight(color, intensity)
    light.position.set(...pos)
    scene.add(light)
    return light
  })
  const [key, rear, fill] = lights
  // A raking key casts actual shadows into shallow engravings, without
  // darkening the lettering's material. Retain the original open-view light.
  Object.assign(key.shadow.camera, {
    left: -100, right: 100, top: 75, bottom: -75, near: 1, far: 320,
  })
  key.shadow.camera.updateProjectionMatrix()
  key.shadow.mapSize.set(2048, 2048)
  key.shadow.bias = -0.00003
  key.shadow.normalBias = 0.015
  function lightView(amount) {
    ambient.intensity = T.MathUtils.lerp(0.95, 1.45, amount)
    key.position.set(-95, 65, 40).lerp(new T.Vector3(-50, 90, 25), amount)
    key.intensity = T.MathUtils.lerp(2.65, 2.35, amount)
    key.castShadow = amount < 1
    key.shadow.intensity = 1 - amount
    rear.intensity = T.MathUtils.lerp(1.0, 1.35, amount)
    fill.position.set(25, 8, 65).lerp(new T.Vector3(30, 4, 60), amount)
    fill.intensity = T.MathUtils.lerp(0.3, 0.48, amount)
  }
  lightView(0)

  // Feather the contact shadow independently of the transparent WebGL background.
  function shadow(blur, opacity, dx, dz) {
    const c = document.createElement('canvas')
    c.width = 768
    c.height = 300
    const ctx = c.getContext('2d')
    ctx.filter = 'blur(' + blur + 'px)'
    ctx.fillStyle = '#432e21'
    ctx.fillRect(114, 101, 540, 98)
    const m = new T.Mesh(
      new T.PlaneGeometry(256, 100),
      new T.MeshBasicMaterial({
        map: new T.CanvasTexture(c),
        transparent: true,
        opacity,
        depthWrite: false,
      }),
    )
    m.rotation.x = -Math.PI / 2
    m.position.set(dx, -0.15, dz)
    scene.add(m)
    return m
  }
  const shadows = [0, 1].map(() => [
    shadow(36, 0.25, 5, 4),
    shadow(9, 0.28, 0, 0),
  ])
  let open = false,
    grip = false,
    amount = 0,
    transition = null,
    initialized = false,
    frame,
    width = 0,
    height = 0
  function fitDistance() {
    return grip
      ? Math.max(61, (110 * height) / width + 15)
      : Math.max(
          ((width / height < 1 ? 450 : 475) * height) / width,
          open ? 305 : 260,
        )
  }
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)')
  function fittedPose() {
    const target = new T.Vector3(0, grip ? 14.8 : open ? 6 : 13, 0)
    const orbit = new T.Spherical().setFromVector3(
      new T.Vector3(...(grip ? [0.045, 0.055, 1] : open ? [0.28, 1.6, 1] : [0.25, 0.32, 1]))
        .setLength(fitDistance()),
    )
    return { target, orbit }
  }
  function applyPose(target, orbit) {
    controls.target.copy(target)
    camera.position.setFromSpherical(orbit).add(target)
    controls.update()
  }
  function stopCameraMotion() {
    if (transition) transition.camera = null
    controls.enableDamping = true
  }
  function fit() {
    if (!width || !height) return
    stopCameraMotion()
    const { target, orbit } = fittedPose()
    // Recentring must discard any remaining drag inertia.
    controls.enableDamping = false
    controls.update()
    applyPose(target, orbit)
    controls.enableDamping = true
    invalidate()
  }
  function draw(now) {
    frame = 0
    if (transition) {
      const t = reducedMotion.matches ? 1 : viewProgress(now - transition.started)
      amount = T.MathUtils.lerp(transition.from, Number(open), t)
      lightView(amount)
      if (transition.camera) {
        const { target, orbit } = fittedPose()
        const start = transition.camera
        applyPose(start.target.clone().lerp(target, t), interpolateOrbit(start.orbit, orbit, t))
      }
      if (t === 1) {
        transition = null
        controls.enableDamping = true
      } else invalidate()
    }
    base.position.z = 23 * amount
    lid.position.set(
      0,
      29.6 * (1 - amount) + 32 * Math.sin(amount * Math.PI),
      -23 * amount,
    )
    lid.rotation.x = Math.PI * (0.5 - amount)
    for (let i = 0; i < 2; i++)
      for (let j = 0; j < 2; j++) {
        const s = shadows[i][j]
        s.position.z = pieces[i].position.z + (j ? 0 : 4)
        s.visible = camera.position.y > 0
        s.material.opacity = (j ? 0.27 : 0.22) * (i ? amount ** 3 : 1)
      }
    controls.update()
    renderer.render(scene, camera)
  }
  function invalidate() {
    if (!frame) frame = requestAnimationFrame(draw)
  }
  controls.addEventListener('change', invalidate)
  controls.addEventListener('start', stopCameraMotion)
  new ResizeObserver(() => {
    if (!canvas.clientWidth || !canvas.clientHeight) return
    const previous = width && fitDistance()
    width = canvas.clientWidth
    height = canvas.clientHeight
    camera.aspect = width / height
    camera.updateProjectionMatrix()
    renderer.setSize(width, height, false)
    // Preserve orientation, target and the user's zoom relative to the fitted view.
    if (!previous) fit()
    else {
      const factor = fitDistance() / previous
      if (transition?.camera) transition.camera.orbit.radius *= factor
      zoom(factor, false)
    }
  }).observe(canvas)
  function zoom(factor, manual = true) {
    if (manual) stopCameraMotion()
    const v = camera.position.clone().sub(controls.target)
    camera.position.copy(controls.target).add(v.multiplyScalar(factor))
    controls.update()
    invalidate()
  }
  // Touch coordinates are viewport-relative, even after the sticky viewer scrolls.
  // Own touch gestures on browsers with Touch Events. OrbitControls still handles
  // mouse, pen and pointer-only platforms.
  if ('ontouchstart' in window) {
    canvas.addEventListener(
      'pointerdown',
      (e) => {
        if (e.pointerType === 'touch') e.stopImmediatePropagation()
      },
      { capture: true },
    )
    let previous
    function gesture(e) {
      if (e.cancelable) e.preventDefault()
      if (e.type === 'touchstart') stopCameraMotion()
      const [a, b] = e.targetTouches
      if (!a || e.targetTouches.length > 2) {
        previous = null
        return
      }
      const point = b
        ? {
            x: (a.clientX + b.clientX) / 2,
            y: (a.clientY + b.clientY) / 2,
            span: Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY),
          }
        : { x: a.clientX, y: a.clientY }
      const start = previous
      previous = point
      if (!start || e.type !== 'touchmove') return
      const dx = point.x - start.x,
        dy = point.y - start.y
      const offset = camera.position.clone().sub(controls.target)
      if (!b) {
        const orbit = new T.Spherical().setFromVector3(offset)
        const speed = Math.PI / Math.min(width, height)
        orbit.theta -= dx * speed
        orbit.phi -= dy * speed
        camera.position.setFromSpherical(orbit.makeSafe()).add(controls.target)
        controls.update()
        invalidate()
      } else if (start.span > 0 && point.span > 0) {
        const scale =
          (2 *
            offset.length() *
            Math.tan(T.MathUtils.degToRad(camera.fov / 2))) /
          height
        const pan = new T.Vector3(-dx, dy, 0)
          .multiplyScalar(scale)
          .applyQuaternion(camera.quaternion)
        controls.target.add(pan)
        camera.position.add(pan)
        zoom(start.span / point.span)
      }
    }
    for (const type of ['touchstart', 'touchmove', 'touchend', 'touchcancel'])
      canvas.addEventListener(type, gesture, { passive: false })
    // Safari also dispatches page-level pinch gestures.
    for (const type of ['gesturestart', 'gesturechange'])
      canvas.addEventListener(type, (e) => e.preventDefault(), {
        passive: false,
      })
  }
  canvas.onkeydown = (e) => {
    if (['+', '=', '-'].includes(e.key)) zoom(e.key === '-' ? 1.24 : 0.8)
    if (!e.key.startsWith('Arrow')) return
    stopCameraMotion()
    e.preventDefault()
    const v = new T.Spherical().setFromVector3(
      camera.position.clone().sub(controls.target),
    )
    v.theta += { ArrowLeft: -0.18, ArrowRight: 0.18 }[e.key] || 0
    v.phi += { ArrowUp: -0.18, ArrowDown: 0.18 }[e.key] || 0
    camera.position.setFromSpherical(v.makeSafe()).add(controls.target)
    controls.update()
    invalidate()
  }
  // The recess is the same material as the rest of a single-colour print.
  // Keep its exact vertex ranges so contrast can be switched without recutting.
  let gripContrast = false
  const gripFloors = [[], []]
  function setGripContrast(enabled) {
    gripContrast = enabled
    for (let i = 0; i < pieces.length; i++) {
      const color = pieces[i].geometry.getAttribute('color')
      if (!color) continue
      for (const j of gripFloors[i])
        color.array.fill(enabled ? 0.24 : 1, j * 3, j * 3 + 9)
      color.needsUpdate = true
    }
    invalidate()
  }
  function setParts(parts) {
    parts.forEach(({ vertProperties, triVerts }, i) => {
      const geo = new T.BufferGeometry()
      geo.setAttribute('position', new T.BufferAttribute(vertProperties, 3))
      geo.setIndex(new T.BufferAttribute(triVerts, 1))
      const flat = geo.toNonIndexed()
      flat.computeVertexNormals()
      // Record grip floors separately so contrast is an optional preview aid.
      gripFloors[i] = []
      const pos = flat.attributes.position,
        tint = new Float32Array(pos.count * 3).fill(1)
      for (let j = 0; j < pos.count; j += 3) {
        const grip = [j, j + 1, j + 2].every(
          (k) =>
            Math.abs(Math.abs(pos.getY(k)) - 14.532) < 0.002 &&
            Math.abs(pos.getX(k)) < 19.1 &&
            pos.getZ(k) > 10,
        )
        const icon =
          i &&
          [j, j + 1, j + 2].every((k) => Math.abs(pos.getZ(k) - 2.4) < 0.001)
        if (grip) {
          gripFloors[i].push(j)
          if (gripContrast) tint.fill(0.24, j * 3, j * 3 + 9)
        } else if (icon) tint.fill(0.24, j * 3, j * 3 + 9)
        else
          for (let k = j; k < j + 3; k++) {
            const z = pos.getZ(k)
            // Add occlusion in the roof grooves and the recessed pocket walls.
            if (i && z < 0.48)
              tint.fill(1 - (0.38 * z) / 0.45, k * 3, k * 3 + 3)
            if (
              !i &&
              z > 2 &&
              z < 16 &&
              Math.abs(pos.getY(k)) < 12 &&
              Math.abs(pos.getX(k)) < 79
            )
              tint.fill(0.56 + (0.44 * z) / 16, k * 3, k * 3 + 3)
          }
      }
      flat.setAttribute('color', new T.BufferAttribute(tint, 3))
      pieces[i].geometry.dispose()
      pieces[i].geometry = flat
    })
    invalidate()
  }
  return {
    fit,
    zoom,
    setParts,
    setGripContrast,
    setColor({
      hex,
      second,
      grain,
      flecks,
      translucent,
      roughness = 0.67,
      metalness = 0.02,
    }) {
      material.color.set(hex)
      material.roughness = roughness
      material.metalness = metalness
      finish.value = second ? 1 : grain ? 2 : flecks ? 3 : translucent ? 4 : 0
      if (second) accent.value.set(second)
      invalidate()
    },
    setView(view) {
      open = view === 'open'
      grip = view === 'grip'
      if (!initialized || !width || !height || reducedMotion.matches) {
        initialized = true
        transition = null
        amount = Number(open)
        lightView(amount)
        fit()
        invalidate()
        return
      }
      // A single easing clock drives the lid, lighting, target and camera.
      // Interrupted transitions start from the currently displayed pose.
      controls.enableDamping = false
      controls.update()
      transition = {
        started: performance.now(),
        from: amount,
        camera: {
          target: controls.target.clone(),
          orbit: new T.Spherical().setFromVector3(camera.position.clone().sub(controls.target)),
        },
      }
      invalidate()
    },
  }
}
