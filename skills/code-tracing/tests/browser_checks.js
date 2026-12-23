const results = document.querySelector('#results');
const visibleCase = new URLSearchParams(location.search).get('show') ?? 'vpn_compact';
const visibleStep = Number(new URLSearchParams(location.search).get('step'));

function check(condition, label) {
  if (!condition) throw new Error(label);
}

function verify(page, name) {
  const get = (id) => page.getElementById(id);
  const text = (id) => get(id).textContent.trim();
  const active = () => Number(page.querySelector('[aria-current="step"]')?.dataset.line);
  const next = () => get('next').click();
  const previous = () => get('previous').click();
  const go = (index) => {
    get('restart').click();
    for (let i = 0; i < index; i++) next();
  };
  const fullStatuses = () => [...get('flow').querySelectorAll('.frame-status')].map((item) => item.textContent);
  const statuses = () => fullStatuses().map((status) => status.replace(/ (?:(?:from|at|on) )?line \d+$/, ''));
  const changes = (group) => [...get(group).querySelectorAll('.change-label')].map((item) => item.textContent);
  const trace = JSON.parse(get('trace-data').textContent);
  const style = (node) => page.defaultView.getComputedStyle(node);
  const compactSource = style(get('source-code'));
  const color = (name) => {
    const probe = page.createElement('i');
    probe.style.color = 'var(--' + name + ')';
    page.body.append(probe);
    const value = style(probe).color;
    probe.remove();
    return value;
  };

  check(page.querySelector('h1').textContent === 'Python Code Trace', 'Stable page title');
  const title = page.querySelector('h1');
  const icon = title.querySelector('img');
  check(icon?.src.startsWith('data:image/svg+xml;base64,') && icon.naturalWidth > 0 && icon.alt === '',
    'Title icon is embedded, loads, and is decorative');
  const iconBox = icon.getBoundingClientRect();
  const titleBox = title.getBoundingClientRect();
  check(iconBox.width === 22 && Math.round(iconBox.height) === 22, 'Title icon is 22px');
  check(iconBox.left === page.querySelector('.toolbar').getBoundingClientRect().left
    && Math.abs((iconBox.top + iconBox.bottom) - (titleBox.top + titleBox.bottom)) < 1,
    'Title icon lines up with the toolbar and the title');
  icon.hidden = true;
  check(title.getBoundingClientRect().height === titleBox.height, 'Title icon does not push the page down');
  icon.hidden = false;
  check(!get('provenance-details') && !get('arguments') && !get('other'), 'No provenance or argument chrome');
  check(!page.querySelector('progress') && text('step-count') === 'Step 1 of ' + trace.steps.length,
    'Text step counter');
  const bars = [...get('step-bars').children];
  check(get('step-bars').getAttribute('aria-hidden') === 'true' && bars.length === trace.steps.length
    && bars[0].classList.contains('is-current'), 'One progress bar per step');
  check(bars.every((bar, position) => bar.title === (position + 1) + '. ' + trace.steps[position].title),
    'Each bar names its step');
  check(style(bars[0]).height === '6px' && style(bars[0]).backgroundColor === color('active'),
    'Slim bars with a green current step');
  bars.at(-1).click();
  check(get('next').disabled, 'Clicking a bar jumps to its step');
  bars[0].click();
  check(get('previous').disabled, 'Clicking the first bar returns to the start');
  for (const heading of ['source-title', 'step-title', 'flow-title', 'values-title']) {
    check(style(get(heading)).fontSize === '13px' && style(get(heading)).color === color('muted'),
      'Quiet panel headings');
  }
  check(text('flow-title') === 'Execution Diagram', 'Diagram has its agreed title');
  check(text('step-title') === 'Current Step' && text('explanation') === trace.steps[0].explanation.replaceAll('`', ''),
    'Fixed header and visible explanation, even when stored title matches');
  check(compactSource.fontSize === '15px' && compactSource.fontFamily.includes('JetBrains Mono'),
    'Readable monospaced code');
  check(compactSource.fontVariantLigatures === 'none', 'Operators appear as typed');
  const sourceSurface = get('source-code').parentElement;
  for (const section of [sourceSurface, get('values-panel')]) {
    check(page.defaultView.getComputedStyle(section).overflow === 'visible', 'No nested scrollbars');
  }
  check(style(get('source-viewport')).overflow === 'auto', 'Source has a bounded viewport');
  const box = (id) => get(id).closest('.panel').getBoundingClientRect();
  const [sourcePanel, stepPanel, diagramPanel, valuesPanel] =
    ['source-title', 'step-title', 'flow-title', 'values-title'].map(box);
  if (page.documentElement.clientWidth > 1100) {
    check(stepPanel.top === sourcePanel.top && stepPanel.left > sourcePanel.right
      && diagramPanel.left === sourcePanel.left && diagramPanel.top > sourcePanel.bottom
      && valuesPanel.left === stepPanel.left && valuesPanel.top > stepPanel.bottom,
      'Code sits above the diagram, beside the explanation above the values');
    check(Math.abs(sourcePanel.width / (sourcePanel.width + stepPanel.width) - 0.55) < 0.01, 'Code gets 55 percent');
  } else {
    const order = [sourcePanel, stepPanel, valuesPanel, diagramPanel];
    check(order.every((panel, position) => panel.left === sourcePanel.left
      && (position === 0 || panel.top > order[position - 1].bottom)), 'Narrow panels stack in reading order');
  }
  for (const [id, label] of [['restart', 'Restart'], ['previous', 'Previous step'], ['next', 'Next step']]) {
    const control = get(id);
    check(control.getAttribute('aria-label') === label && control.title === label
      && control.firstElementChild.getAttribute('aria-hidden') === 'true',
      'Icon control keeps its accessible name');
  }
  check(style(get('next')).color === color('active') && style(get('previous')).color === color('muted')
    && style(get('restart')).borderTopColor === 'rgba(0, 0, 0, 0)', 'Next stands out and Restart is quiet');
  const toolbar = get('next').closest('.toolbar');
  check(Math.abs(toolbar.getBoundingClientRect().right - get('next').getBoundingClientRect().right) < 1,
    'Navigation stays right-aligned when the counter wraps');

  const tops = () => ['step-title', 'flow-title', 'values-title'].map((id) =>
    get(id).closest('.panel').getBoundingClientRect().top).join();
  const firstTops = tops();
  const lines = [];
  while (lines.length < trace.steps.length) {
    lines.push(active());
    check(tops() === firstTops, 'Panels stay in place during navigation');
    check(get('source-viewport').scrollWidth <= get('source-viewport').clientWidth, 'Code never scrolls sideways');
    if (get('next').disabled) break;
    next();
  }
  check(lines.length === trace.steps.length && get('next').disabled, 'Every step is reachable');
  check(get('step-bars').querySelectorAll('.is-completed').length === trace.steps.length - 1
    && bars.at(-1).classList.contains('is-current'), 'Bars keep pace with navigation');
  previous();
  check(!get('next').disabled, 'Previous re-enables Next');
  const press = (key) => page.dispatchEvent(new page.defaultView.KeyboardEvent('keydown', { key, bubbles: true }));
  press('ArrowRight');
  check(get('next').disabled, 'Right arrow key moves forward');
  press('ArrowLeft');
  check(!get('next').disabled, 'Left arrow key moves back');

  if (name.startsWith('vpn_')) {
    go(trace.steps.length - 1);
    if (name === 'vpn_blank' || name === 'vpn_nonstr') {
      const blank = name === 'vpn_blank';
      check(text('flow-note').includes('Unhandled error'), 'The error leaves the caller');
      previous();
      check(active() === (blank ? 14 : 12), 'The exact guard raises the error');
      previous();
      check(text('condition').includes('True') && text('condition').includes('.strip()') === blank,
        'Only the blank-string path reaches strip');
      check(get('view-switch').hidden, 'A trace without a summary has no Loop view');
      return;
    }
    check(statuses().join() === 'Resumed' && get('return-section').hidden, 'Caller resumes and discards None');
    check(get('source-code').querySelector('mark')?.textContent === 'validate_endpoint_batch(batch)',
      'Return destination is marked at the original call');
    previous();
    check(statuses().at(-1) === 'Returning' && text('flow').includes('returns None'),
      'Validator shows the short return on its arrow');
    if (name === 'vpn_legacy') {
      check(text('step-count') === 'Step 42 of 43' && text('locals').includes("'active'"),
        'Legacy event count and terminal bindings');
      go(8);
    } else {
      check(get('source-file').closest('.panel-header').contains(get('source-title')),
        'Source picker stays in the header');
      go(1);
      const toggle = () => get('parameters').querySelector('.binding-toggle');
      const detail = () => get('parameters').querySelector('pre');
      check(toggle().getAttribute('aria-expanded') === 'false' && detail().hidden
        && toggle().textContent.includes('List · 1 item') && changes('parameters').length === 0,
        'A large value seen in the caller collapses to its summary');
      toggle().click();
      check(!detail().hidden && detail().textContent.startsWith("[\n    {\n        'hostname':")
        && style(detail()).whiteSpace === 'pre', 'Opening it shows the complete indented value');
      next();
      check(!detail().hidden, 'An opened value stays open on later steps');
      toggle().click();
      previous();
      go(0);
      check(!detail().hidden && changes('parameters').includes('New'), 'A new large value starts open');
      go(2);
      check(text('condition').includes('not isinstance(batch, list)False'), 'Condition result is visible');
      go(9);
      check(text('loop-position') === 'Record 1 of 1 · Field 2–4 of 4', 'Nested loop range');
      page.querySelector('[data-view="loop"]').click();
      const rows = [...get('loop-view').querySelectorAll('tbody tr')].map((row) => row.textContent);
      check(rows.length === 3 && rows.every((row) => row.includes('Blank check is false.'))
        && rows[0].includes('client') && rows[1].includes('gateway') && rows[2].includes('status'),
        'Older summary rows keep each field and its outcome');
      page.querySelector('[data-view="values"]').click();
      check(text('locals').includes("'status'") && text('locals').includes("'active'"),
        'Summary keeps terminal bindings');
      check(get('locals').textContent.includes("record = {\n    'hostname':")
        && !get('values-panel').querySelector('details'), 'Dictionary opens in full with indentation');
      const changed = get('locals').querySelector('.change-label.is-changed');
      check(changed && style(changed).color === color('value-changed')
        && changed.previousElementSibling.querySelector('del').textContent === "'hostname'"
        && changed.previousElementSibling.lastElementChild.textContent === "'status'",
        'Amber label next to the old and new values');
    }
    const batch = get('parameters').querySelector('.binding');
    check(batch?.textContent.includes('hostname')
      && [...batch.querySelectorAll('.value')].every((part) => style(part).whiteSpace === 'pre'),
      'Values preserve Python indentation without wrapping');
    return;
  }

  if (name === 'find_endpoints') {
    go(1);
    check(!get('source-code').textContent.includes('initialize_database')
      && get('source-code').textContent.includes('def find_endpoints'), 'Source shows the traced function only');
    check(changes('parameters').join() === 'New,New,New', 'Database arguments are new parameters');
    for (const step of [5, 6, 7]) {
      go(step);
      check(active() === trace.steps[step].location.line
        && text('step-title') === 'Current Step' && text('explanation') === trace.steps[step].explanation,
        'Explanation stays with the highlighted operation and heading stays fixed');
    }
    check(get('locals').querySelector('.is-changed')?.textContent === 'State changed'
      && text('explanation').includes('exhausts the same cursor'), 'Fetching changes the existing cursor state');
    go(9);
    check([...get('locals').querySelectorAll('.binding')].some((row) =>
      row.textContent.includes('connection = SQLite connection (closed)')
      && row.querySelector('.change-label')?.textContent === 'State changed'), 'Closing changes the same connection');
    go(6);
    check(text('locals').includes('SELECT hostname') && changes('parameters').length === 0,
      'The query is readable and unchanged parameters stay quiet');
    go(10);
    const expected = trace.steps[10].transfer.value.display.detail;
    check(active() === 52 && statuses().join() === 'Waiting,Returning' && text('flow').includes('returns list'),
      'Long return shows the type on the return arrow');
    check(text('return-title') === 'Return value' && get('return-value').textContent === expected,
      'The complete list appears once in Values');
    next();
    check(statuses().join() === 'Resumed' && text('return-title') === 'Call result'
      && get('return-value').textContent === expected && Number.isNaN(active()),
      'Synthetic caller has the same result without an invented source line');
    check(page.documentElement.scrollWidth <= page.documentElement.clientWidth,
      'Long database expressions do not widen the page');
    go(10);
    return;
  }
  if (name === 'canonical') {
    const labels = () => [...get('locals').querySelectorAll('.binding')].map((row) =>
      row.querySelector('.change-label')?.textContent ?? '');
    go(1);
    check(labels().join() === 'New', 'New variable');
    go(4);
    check(labels().join() === 'State changed,State changed,', 'Same object changes for both aliases');
    check([...get('locals').querySelectorAll('.assignment-prefix')]
      .every((prefix) => prefix.scrollWidth <= prefix.clientWidth), 'Short assignment names fit intact');
    go(5);
    check(labels().join() === ',,Changed', 'Unchanged objects and changed scalar');
    go(6);
    check(labels().join() === 'Changed,,', 'Different reference despite identical text');
    go(trace.steps.length - 1);
    check(labels().join() === ',,,,,New', 'Unknown object state does not get a change label');
    check(text('locals').includes('    79,') && get('locals').querySelector('pre').textContent.split('\n').length === 82,
      'The large collection is fully present');
    check(page.documentElement.scrollWidth <= page.documentElement.clientWidth, 'Long values stay within page');
    const activeLine = get('source-code').querySelector('[aria-current]').getBoundingClientRect();
    const viewport = get('source-viewport');
    const viewportBox = viewport.getBoundingClientRect();
    check(viewport.scrollTop > 0 && activeLine.top >= viewportBox.top
      && activeLine.bottom <= viewportBox.top + viewport.clientHeight, 'Active source line stays in view');
    const bar = bars.at(-1).getBoundingClientRect();
    check(bar.right <= get('step-bars').getBoundingClientRect().right, 'Last bar follows navigation');
    return;
  }

  if (name === 'repeated_calls') {
    go(5);
    check(statuses().join() === 'Executing,Called', 'Combined call shows its destination');
    go(8);
    check(changes('locals').join() === 'State changed' && [...get('locals').querySelectorAll('.binding')]
      .find((row) => row.querySelector('.change-label')).textContent.startsWith('fw2'),
      'A condensed call marks only the object it changed');
    return;
  }
  const show = (view) => page.querySelector('[data-view="' + view + '"]').click();
  const cards = () => [...page.querySelectorAll('.object-card')];
  if (name === 'object_view') {
    go(1);
    check(!get('objects-view').hidden && cards().length === 2
      && cards()[0].querySelector('h3').textContent === 'fw1 self'
      && cards()[0].querySelector('.is-self').textContent === 'self', 'One card tags both names of an object');
    check([...get('explanation').querySelectorAll('code')].map((item) => item.textContent).join() === 'connected,True,fw1'
      && !text('explanation').includes('`'), 'Marked code uses the code font');
    check(fullStatuses().join() === 'Waiting,Executing line 3', 'The running function names its line');
    check(cards()[0].classList.contains('is-changed')
      && style(cards()[0].querySelector('.binding-value.is-changed')).color === color('value-changed'),
      'A changed attribute is amber');
    check(cards()[0].textContent.includes('False→True') && cards()[1].textContent.includes('fw2')
      && !cards()[1].classList.contains('is-touched'), 'Only the changed object is marked');
    check(text('flow').includes('Paused at fw1.connect()'), 'The waiting caller names its call');
    show('values');
    check(changes('parameters').join() === 'State changed', 'A known object is not labeled New');
    next();
    check(!get('values-view').hidden, 'The chosen view persists between steps');
    show('objects');
    next();
    check(cards()[1].classList.contains('is-touched') && !cards()[0].classList.contains('is-touched'),
      'A condensed call marks its own object');
    return;
  }
  if (name === 'object_limits') {
    go(0);
    check(cards().every((card) => !card.classList.contains('is-changed')), 'New objects are not marked as changed');
    const longLine = get('source-code').querySelector('[data-line="1"]');
    check(longLine.lastElementChild.getClientRects().length > 0
      && longLine.getBoundingClientRect().height > 40, 'A long line wraps under one line number');
    go(1);
    check(cards().length === 3 && text('objects-view').includes('Not shown: spare, tags'), 'Three cards at most');
    check(cards()[0].querySelector('dt').textContent === 'up'
      && cards()[0].querySelectorAll('dt').length === 6, 'Changed attributes come first');
    check(cards()[1].textContent.includes('→ core'), 'A nested object shows its name');
    check(cards()[0].classList.contains('is-changed') && !cards()[1].classList.contains('is-changed'),
      'A change to a linked object marks only its own card');
    cards()[0].querySelector('.more').click();
    check(cards()[0].querySelectorAll('dt').length === 9, 'All attributes are reachable');
    next();
    check(cards().some((card) => card.textContent.includes('tags alias')), 'A shared list gets a card');
    return;
  }
  if (name === 'finished_loop') {
    const rows = () => page.querySelectorAll('#loop-view tbody tr').length;
    go(1);
    check(rows() === 0 && text('loop-view') === 'The loop has not started.', 'No table before the first loop');
    for (const position of [4, 5]) {
      go(position);
      check(rows() === 2 && text('loop-view').endsWith('The loop has ended.'),
        'The table remains after its function returns');
    }
    go(6);
    check(rows() === 0 && text('loop-view') === 'The loop has not started.',
      'A second call does not show the passes of the first');
    next();
    check(rows() === 1 && !text('loop-view').includes('ended'), 'The second call starts its own table');
    return;
  }
  if (name === 'loop_view') {
    const rows = () => page.querySelectorAll('#loop-view tbody tr').length;
    go(1);
    check(rows() === 1, 'Later passes stay hidden until they run');
    go(4);
    const viewport = page.querySelector('.loop-viewport');
    const last = viewport.querySelector('tbody tr:last-child').getBoundingClientRect();
    check(rows() === 12 && viewport.scrollHeight > viewport.clientHeight
      && last.bottom <= viewport.getBoundingClientRect().bottom + 1, 'A long table scrolls to the current pass');
    next();
    check(rows() === 12 && text('loop-view').includes('The loop has ended'), 'The table remains after the loop');
    check(!text('loop-view').includes('did not run'), 'The dash note needs a dash');
    return;
  }
  if (name === 'recursion') {
    go(8);
    const boxes = () => page.querySelectorAll('#flow .frame').length;
    const more = () => get('flow').querySelector('.more');
    check(boxes() === 4 && more().textContent === '5 more waiting calls', 'A deep path keeps its ends');
    more().click();
    check(boxes() === 9 && more().getAttribute('aria-expanded') === 'true', 'Hidden calls can be shown');
    more().click();
    return;
  }
  if (name === 'direct_error') {
    go(2);
    check(active() === 4 && text('explanation').includes('Line 2:') && text('condition').includes('False'),
      'Combined checks highlight the last line and list each result');
    go(4);
    check(text('flow-note').includes('To <module>'), 'The error names its handling frame');
    check(fullStatuses().join() === 'Handles error,Left by error,Raised on line 7'
      && get('flow').querySelectorAll('.is-exception').length === 2, 'The error path crosses the waiting caller');
    const [handling, , raisingFrame] = get('flow').querySelectorAll('.frame');
    check(style(raisingFrame).borderLeftColor === color('error') && style(handling).borderLeftColor === color('active')
      && style(get('source-code').querySelector('[aria-current]')).borderLeftColor === color('error'),
      'Errors are rose and the handler is green');
    next();
    check(!get('workspace').classList.contains('is-raising'), 'The error color ends with the error');
    return;
  }

  const answers = {
    simple: ['answer', '7', '10,5,6,7,10'],
    nested: ['answer', '14', '9,5,6,1,2,6,6,1,2,6,7,9'],
    double_sum: ['result', '14', '9,5,6,1,2,3,6,7,9'],
    loop: ['answer', '5', '8,1,2,3,4,5,3,4,3,4,5,3,6,8'],
    mutation: ['answer', 'None', '9,4,5,5,9'],
    exception: ['answer', '0', '11,5,7,1,2,2,8,9,11'],
    multiple_files: ['answer', '12', '14,30,31,14'],
    combined_calls: ['answer', '14', '9,6,2,6,7,9'],
    repeated_passes: ['answer', '10', '8,2,3,4,5,3,4,5,3,8'],
    separate_handoffs: ['answer', '30', '7,8,1,3,5,3,8'],
  };
  const [binding, value, sequence] = answers[name];
  check(lines.join(',') === sequence, 'Chronological source highlights');
  next();
  check(text('locals').includes(binding + ' = ' + value) && changes('locals').includes('New'),
    'Caller final assignment and its New label');
  check(get('return-section').hidden && statuses().join() === 'Resumed', 'The assignment shows the result once');

  if (name === 'simple') {
    go(1);
    check(text('parameters').includes('a = 3') && changes('parameters').join() === 'New,New', 'Parameter entry');
    const introduced = get('parameters').querySelector('.change-label.is-new');
    check(style(introduced).color === color('value-new')
      && introduced.previousElementSibling.textContent === 'a = 3', 'Blue label beside its assignment');
    check(style(get('parameters').closest('section').querySelector('h3')).fontSize === '12px',
      'Subheadings have the requested size');
    const arrow = get('flow').querySelector('.flow-arrow');
    check(style(arrow).fontSize === '17px' && style(arrow).gridColumnStart === '2'
      && style(arrow.nextElementSibling).fontSize === '13px', 'Centered arrow and readable label');
    const [waiting, executing] = get('flow').querySelectorAll('.frame');
    check(style(executing).backgroundColor === color('active-dark')
      && style(executing).borderLeftColor === color('active') && style(waiting).borderLeftColor === color('border'),
      'The running function matches the highlighted line');
    go(2);
    check(changes('parameters').length === 0 && changes('locals').join() === 'New', 'Only total is new');
    next();
    check(statuses().at(-1) === 'Returning' && text('flow').includes('returns 7'), 'Short return on arrow');
    previous();
    check(changes('locals').join() === 'New', 'Backward navigation restores the labels');
  }
  if (name === 'nested') {
    go(5);
    for (const [step, column] of [[5, 13], [9, 25]]) {
      go(step);
      const mark = get('source-code').querySelector('mark');
      const content = mark?.closest('.source-line')?.lastElementChild;
      check(mark?.textContent === 'add(a, b)' && content, 'The exact call expression is marked');
      const position = page.createRange();
      position.selectNodeContents(content);
      position.setEndBefore(mark);
      check(position.toString().length === column - 1, 'Identical calls use distinct columns');
    }
    go(7);
    check(changes('parameters').join() === 'New,New', 'Second call has independent bindings');
  }
  if (name === 'combined_calls') {
    go(2);
    check(changes('parameters').join() === 'New,New', 'The first step inside the function introduces parameters');
  }
  if (name === 'repeated_passes') {
    show('loop');
    go(7);
    check(text('loop-position') === 'Pass 3–5 of 5'
      && get('loop-view').querySelectorAll('tbody tr').length === 3, 'Condensed passes keep one row each');
  }
  if (name === 'double_sum') {
    go(3);
    check(statuses().join() === 'Waiting,Waiting,Executing'
      && !text('source-code').includes('def double_sum'), 'Nested function, focused source');
    go(5);
    check(text('flow').includes('returns 7') && statuses().at(-1) === 'Returning', 'Inner return');
    next();
    check(statuses().join() === 'Waiting,Resumed' && text('locals').includes('subtotal = 7')
      && get('return-section').hidden, 'Inner result belongs to the assignment');
    go(5);
    return;
  }
  if (name === 'loop') {
    go(6);
    check(text('locals').includes('n = 2→-1') && changes('locals').join() === 'Changed', 'Loop binding change');
    next();
    check(text('explanation').includes('Skip the body') && changes('locals').length === 0, 'False branch');
  }
  if (name === 'mutation') {
    go(2);
    check(text('mutations').includes("'hits': 0") && text('mutations').includes("'hits': 1")
      && !get('mutations').querySelector('details'), 'Both dictionary snapshots are visible');
    go(4);
    check(text('locals').includes('alias = Counter') && text('locals').includes('counter = Counter'),
      'Both aliases show their values');
  }
  if (name === 'exception') {
    go(5);
    check(page.querySelector('.is-exception') && text('flow-note').includes('To recover'), 'Exception identifies handler');
    next();
    check(active() === 8 && text('locals').includes("error = ValueError('bad')"), 'Handler frame and binding');
  }
  if (name === 'multiple_files') {
    go(2);
    check(get('source-file').value === 'helper.py' && text('flow').includes('returns 12')
      && text('active-line').endsWith('L31'), 'Cross-file active return');
    check(trace.steps[2].provenance === 'observed' && !text('explanation').includes('synthetic record'),
      'Observed evidence stays in trace data');
    get('source-file').value = 'main.py';
    get('source-file').dispatchEvent(new page.defaultView.Event('change'));
    check(Number.isNaN(active()) && text('active-line') === 'Active · helper.py:31', 'Inspect inactive source');
    next();
    check(get('source-file').value === 'main.py' && active() === 14, 'Automatically follow resumed file');
  }
  get('restart').click();
  check(get('previous').disabled && text('step-count') === 'Step 1 of ' + trace.steps.length, 'Restart resets state');
}

for (const [name, html] of Object.entries(fixtures)) {
  const frame = document.createElement('iframe');
  const result = document.createElement('p');
  result.textContent = name + ': waiting';
  results.append(result);
  frame.title = name;
  if (name !== visibleCase) {
    frame.style.position = 'fixed';
    frame.style.top = '-2400px';
    frame.style.left = '0';
  }
  frame.onload = async () => {
    try {
      const page = frame.contentDocument;
      for (const family of ['Inter', 'JetBrains Mono']) {
        const fonts = await page.fonts.load('400 14px "' + family + '"');
        check(fonts.some((font) => font.status === 'loaded'), family + ' loads offline');
      }
      // Panel heights are measured again once the embedded fonts are ready.
      await page.fonts.ready;
      await new Promise((resolve) => setTimeout(resolve, 100));
      verify(page, name);
      if (name === visibleCase && visibleStep > 0) {
        page.getElementById('restart').click();
        for (let step = 1; step < visibleStep; step++) page.getElementById('next').click();
      }
      result.textContent = name + ': PASS';
    } catch (error) {
      result.textContent = name + ': FAIL — ' + error.message;
    }
  };
  frame.srcdoc = html;
  document.body.append(frame);
}
