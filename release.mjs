export function assertPrivate(mode) {
  if (mode && mode !== 'private') throw new Error('Public release blocked pending content permissions')
}
