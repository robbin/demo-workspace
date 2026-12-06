/* Executed in the isolated Chromium print-media page. No changes survive this check.
 * Resolve ordinary @page cascades using the browser for declaration priority,
 * shorthand/longhand, !important, variables and lengths. Page selector specificity
 * (name, first/blank, left/right) maps to (ID, class, type) on a shadow-DOM probe.
 * Unsupported conditional/layer contexts fail closed rather than guessing.
 */
({width, height}) => {
  const slides = [...document.querySelectorAll('.slide')];
  const rules = [];
  const mediaMatches = media => !media || !media.mediaText || matchMedia(media.mediaText).matches;
  const visit = (list, unsupported = '') => {
    for (const rule of list) {
      const kind = rule.constructor.name;
      if (kind === 'CSSPageRule') {
        if (unsupported) throw Error(`Cannot verify @page margins inside ${unsupported}; use ordinary @page / @media print rules`);
        rules.push(rule);
      } else if (kind === 'CSSMediaRule') {
        if (mediaMatches(rule.media)) visit(rule.cssRules, unsupported);
      } else if (kind === 'CSSSupportsRule') {
        if (CSS.supports(rule.conditionText)) visit(rule.cssRules, unsupported);
      } else if (kind === 'CSSImportRule') {
        if (mediaMatches(rule.media) && (!rule.supportsText || CSS.supports(rule.supportsText)) && rule.styleSheet)
          visit(rule.styleSheet.cssRules, unsupported || (rule.layerName !== null && rule.layerName !== undefined ? '@import layer' : ''));
      } else if (rule.cssRules) {
        visit(rule.cssRules, unsupported || kind);
      }
    }
  };
  for (const sheet of [...document.styleSheets, ...document.adoptedStyleSheets]) {
    if (!sheet.disabled && mediaMatches(sheet.media)) visit(sheet.cssRules);
  }
  if (!rules.length) throw Error(`HTML requires @page { size: ${width}px ${height}px; margin: 0; } in active print CSS`);

  const rootStyle = getComputedStyle(document.documentElement);
  if (rootStyle.writingMode !== 'horizontal-tb')
    throw Error('Cannot verify @page side selectors with vertical writing mode');
  const parsed = rules.map(rule => {
    const selectors = rule.selectorText ? rule.selectorText.split(',') : [''];
    const patterns = selectors.map(selector => {
      const match = selector.trim().match(/^([-_a-zA-Z\u0080-\uffff][-_a-zA-Z0-9\u0080-\uffff]*)?((?::(?:first|left|right|blank))*)$/);
      if (!match) throw Error(`Unsupported @page selector: ${selector}`);
      const pseudos = match[2].split(':').filter(Boolean);
      return {name: match[1] || '', pseudos,
        specificity: [match[1] ? 1 : 0, pseudos.filter(p => p === 'first' || p === 'blank').length,
                      pseudos.filter(p => p === 'left' || p === 'right').length]};
    });
    // Keep raw shorthand substitutions (margin: var(--gap)); reconstructing from
    // longhand getPropertyValue() loses pending variable substitutions in CSSOM.
    const style = document.createElement('div').style;
    style.cssText = rule.style.cssText;
    for (const prop of [...style]) {
      if (!prop.startsWith('margin') && !prop.startsWith('--') && !prop.startsWith('font') &&
          prop !== 'line-height' && prop !== 'all') style.removeProperty(prop);
    }
    return {patterns, declarations: style.cssText};
  });

  const host = document.createElement('div');
  host.style.cssText = 'position:fixed;left:-100000px;top:0;visibility:hidden;pointer-events:none;display:block;contain:layout style;';
  // @page inherits from the root element, not from the body or a slide.
  for (const prop of ['font-size', 'font-family', 'line-height', 'margin-top', 'margin-right', 'margin-bottom', 'margin-left'])
    host.style.setProperty(prop, rootStyle.getPropertyValue(prop));
  const shadow = host.attachShadow({mode:'closed'});
  const sheet = document.createElement('style');
  const probe = document.createElement('div'); probe.id = 'probe'; probe.className = 'probe';
  shadow.append(sheet, probe);
  document.documentElement.append(host);
  try {
    return slides.map((slide, index) => {
      let name = 'auto';
      for (let node = slide; node; node = node.parentElement) {
        const style = getComputedStyle(node);
        if (['left','right','recto','verso'].includes(style.breakBefore) ||
            ['left','right','recto','verso'].includes(style.breakAfter))
          throw Error(`Page ${index+1}: side-forced breaks are unsupported; use page breaks without inserted blank pages`);
        if (name === 'auto' && style.page && style.page !== 'auto') name = style.page;
      }
      const right = (index % 2 === 0) !== (rootStyle.direction === 'rtl');
      const css = [':where(div) { margin: 0; }'];
      for (const rule of parsed) {
        for (const pattern of rule.patterns) {
          if (pattern.name && pattern.name !== name) continue;
          if (!pattern.pseudos.every(p => p === 'first' ? index === 0 : p === 'left' ? !right : p === 'right' ? right : false)) continue;
          const [a,b,c] = pattern.specificity;
          const selector = '#probe'.repeat(a) + '.probe'.repeat(b) + ':is(div)'.repeat(c);
          css.push(`${selector || ':where(div)'} { ${rule.declarations} }`);
        }
      }
      sheet.textContent = css.join('\n');
      const margins = {};
      for (const side of ['top','right','bottom','left']) {
        // In paged media vertical percentages use page height, horizontal ones width.
        host.style.width = `${side === 'top' || side === 'bottom' ? height : width}px`;
        const value = getComputedStyle(probe).getPropertyValue(`margin-${side}`);
        if (!/^[-+]?\d*\.?\d+px$/.test(value) || Math.abs(parseFloat(value)) > 0.001)
          throw Error(`Page ${index+1} (${name}): effective @page margin-${side} is ${value}; require margin: 0`);
        margins[side] = value;
      }
      return {page:index+1, name, side:right ? 'right' : 'left', margins};
    });
  } finally {
    host.remove();
  }
}
