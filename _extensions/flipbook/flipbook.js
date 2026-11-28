window.RevealFlipbook = () => ({
  id: "flipbook",
  init(deck) {
    // Build the two permanent windows before Codewindow's ready handler runs.
    const books = [];
    function element(tag, cls, parent) {
      const node = document.createElement(tag);
      node.className = cls;
      parent.append(node);
      return node;
    }
    for (const root of deck.getSlidesElement().querySelectorAll(".flipbook[data-book]")) {
      const book = JSON.parse(root.dataset.book);
      root.removeAttribute("data-book");
      root.style.gridTemplateColumns = book.ratio.map(n => 'minmax(0,' + n + 'fr)').join(' ');
      function pane(title, lang) {
        const node = element("div", "fb-panel", root);
        if (book.codewindow) {
          node.classList.add("codewindow", lang);
          node.setAttribute("name", title);
          node.setAttribute("chrome", "none");
          // Codewindow consumes the first paragraph as its filename slot.
          element("p", "fb-title", node).textContent = title;
        } else {
          element("header", "fb-title", node).textContent = title;
        }
        return element("div", "fb-body", node);
      }
      const left = pane(book.code_title, book.language);
      const right = pane(book.output_title, "console");
      const code = element("code", "", element("pre", "", left));
      const fragments = [];
      const chunks = book.steps.map((step, i) => {
        if (i) fragments.push(element("span", "fragment fb-trigger", root));
        const span = element("span", "", code);
        span.textContent = step.code;
        return span;
      });
      // Reuse the same output node across silent steps and backward navigation.
      const outputs = new Map();
      let previous = -1;
      function show() {
        const i = fragments.filter(f => f.classList.contains("visible")).length;
        chunks.forEach((node, j) => {
          node.hidden = j > i;
          node.classList.toggle("fb-old", j < i);
        });
        const key = book.steps[i].output;
        if (key !== previous) {
          if (outputs.has(previous)) outputs.get(previous).hidden = true;
          if (key !== null) {
            if (!outputs.has(key)) {
              const box = element("div", "fb-output", right);
              box.innerHTML = book.outputs[key];
              outputs.set(key, box);

            }
            outputs.get(key).hidden = false;
          }
          previous = key;
        }
        const active = outputs.get(key);
        requestAnimationFrame(() => {
          if (!root.closest("section.present")) return;
          if (chunks[i].offsetTop + chunks[i].offsetHeight > left.scrollTop + left.clientHeight ||
              chunks[i].offsetTop < left.scrollTop) {
            left.scrollTop = Math.max(0, chunks[i].offsetTop + chunks[i].offsetHeight - left.clientHeight);
          }
          if (active?.querySelector(".html-widget")) {
            window.HTMLWidgets?.staticRender();
            window.dispatchEvent(new Event("resize"));
            window.Highcharts?.charts.forEach(chart => {
              if (chart && active.contains(chart.renderTo)) chart.reflow();
            });
          }
        });
      }
      books.push({root, show});
    }
    if (!deck.hasPlugin("RevealCodewindow")) window.FlipbookCodewindow().init(deck);
    const refresh = () => books.forEach(({root, show}) => {
      if (deck.getCurrentSlide()?.contains(root)) show();
    });
    ["ready", "slidechanged", "fragmentshown", "fragmenthidden"].forEach(e => deck.on(e, refresh));
  }
});
