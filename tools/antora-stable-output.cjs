'use strict'

// Keep the ordering adapter local to the pinned Lunr extension.
const lunr = require('@antora/lunr-extension')
const compare = (a, b) => a < b ? -1 : a > b ? 1 : 0
const identity = page => [page.out?.path, page.src.component, page.src.version, page.src.module, page.src.relative].join('\0')

module.exports.register = function ({ config }) {
  const context = this
  context.on('siteMapped', ({ playbook, siteCatalog }) => {
    const epoch = playbook.env.SOURCE_DATE_EPOCH
    if (!/^\d+$/.test(epoch || '')) throw new Error('The local runner must provide the source commit timestamp')
    const stamp = new Date(Number(epoch) * 1000).toISOString()
    for (const file of siteCatalog.getFiles()) {
      if (!/^sitemap(?:-[^/]+)?\.xml$/.test(file.out?.path || '')) continue
      file.contents = Buffer.from(String(file.contents).replace(/<lastmod>[^<]*<\/lastmod>/g, '<lastmod>' + stamp + '</lastmod>'))
    }
  })
  lunr.register.call({
    getLogger: context.getLogger.bind(context),
    on (event, handler) {
      context.on(event, event === 'beforePublish' ? (vars) => {
        const { contentCatalog } = vars
        const orderedCatalog = Object.create(contentCatalog)
        orderedCatalog.getPages = (...args) => [...contentCatalog.getPages(...args)].sort((a, b) => compare(identity(a), identity(b)))
        return handler({ ...vars, contentCatalog: orderedCatalog })
      } : handler)
    },
  }, { config })
}
