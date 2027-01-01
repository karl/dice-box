import assert from 'node:assert/strict'
import { patternGroups, patterns, reliefs } from './options.js'

const all = patternGroups.flatMap(([, keys]) => keys)
assert.deepEqual([...all].sort(), Object.keys(patterns).sort())
assert.deepEqual(patternGroups[0][1], [...Object.keys(reliefs), 'ChainmailRaised'])
console.log(all.length, 'exteriors in', patternGroups.length, 'groups')
