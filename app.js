(() => {
  'use strict';
  const byId = id => document.getElementById(id);
  const menu = new Map(JSON.parse(byId('catalog').textContent).map(item => [item.id, item]));
  const branch = document.body.dataset.branch;
  const key = 'lento-preview-tray-v2-' + branch;
  const money = amount => 'AED ' + amount.toLocaleString('en-AE');
  const sauces = ['Chipotle mayo', 'Garlic mayo', 'Korean spicy sauce', 'Honey mustard', 'BBQ'];
  const sauceOptions = sauces.map(name => [name, 0]);
  const extras = {
    '219077': [['Bacon jam', 5], ['Caramelized onions', 0], ['Grilled onions', 0], ['Pickles', 0], ['Jalapeños', 0]],
    '225417': [['Bacon jam', 5], ['Caramelized onions', 0], ['Pickles', 0], ['Jalapeños', 0]],
    '141615': [['Bacon jam', 5]], '142039': [['Bacon jam', 5]],
    '189181': [['Sunny-side-up egg', 5]], '112739': [['Sichuan chili oil', 3]]
  };
  const choices = {
    '74822': sauceOptions, '73084': sauceOptions, '40981': sauceOptions, '74821': sauceOptions,
    '217529': [['Ranch', 0], ['Honey mustard', 0]], '153118': [['Cola', 0], ['Zero', 0]]
  };
  for (const id of ['40981', '74821']) extras[id] = sauces.map(name => ['Extra ' + name.toLowerCase(), 3]);
  function optionsFor(id) { return new Map([...(choices[id] || []), ...(extras[id] || [])]); }
  function unitPrice(line) {
    const prices = optionsFor(line.id);
    return menu.get(line.id).price + line.options.reduce((sum, name) => sum + prices.get(name), 0);
  }
  const lineKey = line => JSON.stringify([line.id, line.options]);
  let lines = [];
  function readTray() {
    try {
      const saved = JSON.parse(localStorage.getItem(key) || '[]');
      lines = Array.isArray(saved) ? saved.filter(line => {
        const item = menu.get(line?.id);
        return item && !item.unavailable && Number.isInteger(line.qty) && line.qty >= 1 && line.qty <= 99 &&
          Array.isArray(line.options) && line.options.every(name => optionsFor(item.id).has(name));
      }) : [];
    } catch { lines = []; }
  }
  let timer;
  function notify(text) {
    byId('feedback').textContent = text;
    clearTimeout(timer);
    timer = setTimeout(() => { byId('feedback').textContent = ''; }, 2600);
  }
  function badge() {
    document.querySelectorAll('[data-count]').forEach(node => {
      node.textContent = lines.reduce((n,line) => n + line.qty, 0);
    });
  }
  function save() {
    try { localStorage.setItem(key, JSON.stringify(lines)); }
    catch { notify('Your browser could not save this tray.'); }
    badge();
  }
  function el(tag, text, cls) {
    const node = document.createElement(tag);
    if (text != null) node.textContent = text;
    if (cls) node.className = cls;
    return node;
  }
  const dialog = byId('detail');
  if (dialog) {
    const search = byId('search');
    const groups = [...document.querySelectorAll('.group')];
    let selected, opener;
    byId('searchbar').hidden = false;
    function filter() {
      const term = search.value.trim().toLowerCase();
      let count = 0;
      for (const group of groups) {
        let matches = 0;
        for (const card of group.querySelectorAll('.dish')) {
          card.hidden = !(card.dataset.search + ' ' + group.querySelector('h2').textContent.toLowerCase()).includes(term);
          if (!card.hidden) matches++;
        }
        group.hidden = !matches;
        document.querySelector('.cats [href="#' + group.id + '"]').hidden = !matches;
        count += matches;
      }
      byId('result-count').textContent = term ? count + (count === 1 ? ' match' : ' matches') : '';
      byId('no-results').hidden = count !== 0;
    }
    search.addEventListener('input',filter);
    byId('clear').onclick = () => { search.value = ''; filter(); search.focus(); };
    const form = dialog.querySelector('form');
    function selectedOptions() {
      const select = form.querySelector('select');
      return [...(select ? [select.value] : []), ...[...form.querySelectorAll(':checked')].filter(n=>n.type==='checkbox').map(n=>n.value)];
    }
    function updateAdd() {
      const qty = Number(byId('qty').value);
      const price = unitPrice({id:selected.id, options:selectedOptions()});
      byId('add').textContent = 'Add to tray · ' + money(price * (Number.isInteger(qty) && qty > 0 ? qty : 1));
    }
    function setOptions(item) {
      const container = byId('options');
      container.replaceChildren();
      if (choices[item.id]) {
        const label = el('label', item.id==='153118' ? 'Drink ' : 'Sauce ');
        const select = el('select');
        for (const [name] of choices[item.id]) select.append(new Option(name, name));
        label.append(select); container.append(label);
      }
      if (extras[item.id]) {
        const set = el('fieldset'); set.append(el('legend','Extras'));
        for (const [name,price] of extras[item.id]) {
          const label = el('label'); const box = el('input');
          box.type = 'checkbox'; box.value = name;
          label.append(box, ' ' + name + (price ? ' · +' + money(price) : ' · free')); set.append(label);
        }
        container.append(set);
      }
    }
    function showFromHash() {
      const match = location.hash.match(/^#dish-(\d+)$/);
      const item = match && menu.get(match[1]);
      if (!item) { if (dialog.open) dialog.close(); return; }
      selected = item;
      byId('item-photo').src = item.photo;
      byId('item-cat').textContent = branch.replace('-', ' ') + ' / ' + item.category;
      byId('item-title').textContent = item.name;
      byId('item-description').textContent = [item.description, money(item.price)].filter(Boolean).join(' · ');
      form.hidden = !!item.unavailable; byId('unavailable').hidden = !item.unavailable;
      byId('qty').value = 1;
      setOptions(item); updateAdd();
      if (!dialog.open) dialog.showModal();
    }
    function closeItem() {
      dialog.close();
      if (history.state?.lentoDish) history.back();
      else history.replaceState(null,'',location.pathname + location.search);
      (opener || document.querySelector('#dish-' + selected.id + ' .dish-link'))?.focus({preventScroll:true});
    }
    document.querySelectorAll('.dish-link').forEach(link => link.onclick = e => {
      if (e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
      e.preventDefault(); opener = link;
      history.pushState({lentoDish:true},'',link.hash); showFromHash();
    });
    dialog.querySelector('.close').onclick = closeItem;
    dialog.addEventListener('cancel',e=>{e.preventDefault();closeItem();});
    form.oninput = updateAdd;
    form.onsubmit = e => {
      e.preventDefault(); const qty = Number(byId('qty').value);
      if (selected.unavailable || !Number.isInteger(qty) || qty < 1 || qty > 99) return;
      const line = {id:selected.id,options:selectedOptions(),qty};
      const existing = lines.find(entry=>lineKey(entry) === lineKey(line));
      if (existing && existing.qty + qty > 99) {
        byId('qty').setCustomValidity('Maximum 99 per selection.'); byId('qty').reportValidity();
        byId('qty').setCustomValidity(''); return;
      }
      if (existing) existing.qty += qty; else lines.push(line);
      save(); closeItem(); notify(selected.name + ' added to your tray.');
    };
    window.addEventListener('hashchange',showFromHash);
    window.addEventListener('popstate',showFromHash);
    filter(); showFromHash();
  }
  function total() { return lines.reduce((sum,line)=>sum + unitPrice(line)*line.qty,0); }
  function drawTray(focus) {
    const list = byId('lines'); if (!list) return;
    list.replaceChildren();
    byId('empty').hidden = !!lines.length || !byId('receipt').hidden;
    byId('tray-layout').hidden = !lines.length;
    for (const [index,line] of lines.entries()) {
      const item = menu.get(line.id);
      const row = el('article',null,'tray-item');
      row.append(el('h3',item.name),el('strong',money(unitPrice(line)*line.qty)));
      if (line.options.length) row.append(el('small',line.options.join(' · ')));
      const stepper = el('div',null,'stepper');
      const ctrl = (name,text,delta) => {
        const button=el('button',text); button.type='button';
        button.setAttribute('aria-label',name+' '+item.name); button.dataset.action=name;
        button.disabled = delta===1 && line.qty===99;
        button.onclick = () => {
          line.qty+=delta;
          if (line.qty<=0) lines.splice(index,1);
          save(); drawTray({index:Math.min(index,lines.length-1),name});
        };
        return button;
      };
      stepper.append(ctrl('Decrease','−',-1),el('span',line.qty),ctrl('Increase','+',1));
      const remove=ctrl('Remove','Remove',-line.qty); remove.className='remove';
      row.append(stepper,remove); list.append(row);
    }
    byId('total').textContent=money(total());
    if (focus) (list.children[focus.index]?.querySelector('[data-action="'+focus.name+'"]:enabled') ||
      list.children[focus.index]?.querySelector('button:enabled') || byId('empty').querySelector('a')).focus();
  }
  if (byId('finish')) byId('finish').onclick = () => {
    if (!lines.length) return;
    byId('receipt-lines').textContent = lines.map(l=>l.qty+' × '+menu.get(l.id).name+(l.options.length?' ('+l.options.join(', ')+')':'')).join(' · ');
    byId('receipt-total').textContent='Subtotal · '+money(total());
    lines=[]; save(); byId('receipt').hidden=false; drawTray(); byId('receipt').focus();
  };
  function restore() { readTray();badge();drawTray(); }
  window.addEventListener('pageshow',restore);
  window.addEventListener('storage',e=>{if(e.key===key || e.key===null)restore();});
  restore();
})();
