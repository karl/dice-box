// The configurator synchronises location.href on each change, including Reset.
document.getElementById('qr').onclick = async () => {
  const url = location.href
  const body = document.getElementById('body')
  body.innerHTML = `
    <h2>Design QR code</h2>
    <p>Scan to open this design, including your grip text.</p>
    <p role="status">Creating QR code…</p>`
  const status = body.querySelector('[role=status]')
  document.getElementById('modal').showModal()

  try {
    const { Encoder, QRErrorCorrectLevel } = await import('./qr-encoder.js')
    const code = new Encoder(0, QRErrorCorrectLevel.M)
    code.addData(url)
    code.make()

    // Paint whole modules with a four-module white margin for scanners.
    const count = code.getModuleCount()
    const scale = Math.ceil(1024 / (count + 8))
    const canvas = document.createElement('canvas')
    canvas.width = canvas.height = (count + 8) * scale
    const ctx = canvas.getContext('2d')
    ctx.fillStyle = '#fff'
    ctx.fillRect(0, 0, canvas.width, canvas.height)
    ctx.fillStyle = '#000'
    for (let y = 0; y < count; y++) {
      for (let x = 0; x < count; x++) {
        if (code.isDark(y, x)) ctx.fillRect((x + 4) * scale, (y + 4) * scale, scale, scale)
      }
    }

    const image = new Image()
    image.id = 'qrImage'
    image.alt = 'QR code for the current dice box design'
    image.src = canvas.toDataURL('image/png')
    const download = document.createElement('a')
    download.id = 'qrDownload'
    download.download = 'dice-box-qr.png'
    download.href = image.src
    download.textContent = 'Download QR code (PNG)'
    status.replaceWith(image, download)
  } catch {
    status.textContent = 'Could not create a QR code. Use Share to copy the design link.'
  }
}
