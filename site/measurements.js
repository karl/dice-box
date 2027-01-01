// The viewer preserves extra URL parameters when syncing design choices.
{
  const defaults = { d4: 16.94, d6: 14.82, d8: 14.70, d10: 15.82, d100: 15.62, d12: 18.52, d20: 19.92 }
  const panel = document.getElementById('measurements')
  const grid = document.getElementById('sizes')
  const fields = []
  for (const [key, size] of Object.entries(defaults)) {
    const label = document.createElement('label')
    label.textContent = key.toUpperCase()
    const input = document.createElement('input')
    input.type = 'number'
    input.name = key
    input.inputMode = 'decimal'
    input.min = '0.01'
    input.step = '0.01'
    input.required = true
    input.defaultValue = size.toFixed(2)
    label.append(input)
    grid.append(label)
    fields.push(input)
  }
  fields.push(document.getElementById('magnetWidth'))

  function sync() {
    const url = new URL(location.href)
    const valid = fields.every(el => el.validity.valid)
    document.getElementById('sizeError').textContent = valid ? '' :
      'Enter positive sizes with up to two decimal places to update the link.'
    for (const id of ['share', 'qr']) document.getElementById(id).disabled = !valid
    if (!valid) return
    for (const el of fields) {
      if (+el.value === (defaults[el.name] ?? 4)) url.searchParams.delete(el.name)
      else url.searchParams.set(el.name, el.value)
    }
    if (url.href !== location.href) history.replaceState(history.state, '', url)
  }
  function restore(reset = false) {
    const params = new URLSearchParams(reset ? '' : location.search)
    for (const el of fields) {
      el.value = params.get(el.name) ?? el.defaultValue ?? '4'
      if (params.has(el.name)) panel.open = true
    }
    sync()
  }
  panel.addEventListener('input', sync)
  window.addEventListener('popstate', () => restore())
  document.getElementById('reset').addEventListener('click', () => restore(true))
  document.getElementById('resetSizes').onclick = () => restore(true)
  restore()
}
