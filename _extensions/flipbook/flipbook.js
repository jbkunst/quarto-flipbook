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
      const source = root.nextElementSibling;
      const numbered = source?.classList.contains("fb-source-steps")
        ? Array.from(source.querySelectorAll("pre.sourceCode")) : [];
      if (numbered.length) source.remove();
      const code = numbered.length ? null : element("code", "", element("pre", "", left));
      const full = book.code_mode === "full";
      const fullLines = full && numbered.length ? Array.from(numbered[0].querySelectorAll("code > span")) : [];
      if (fullLines.length) left.append(numbered[0]);
      let lineIndex = 0;
      const fragments = [];
      const chunks = book.steps.map((step, i) => {
        if (i) fragments.push(element("span", "fragment fb-trigger", root));
        if (fullLines.length) {
          const start = lineIndex + (step.code.match(/^\s*/)[0].match(/\n/g) || []).length;
          lineIndex += (step.code.match(/\n/g) || []).length;
          return fullLines.slice(start, lineIndex + 1);
        }
        if (numbered.length) {
          const pre = numbered[i];
          left.append(pre);
          const lines = pre.querySelectorAll("code > span");
          // A pipe at the end of the previous line introduces the verb below.
          const continuation = step.code.replace(/^\s*(?:\|>|%>%|\+)\s*\n/, "\n");
          const currentText = continuation.trim();
          const activeCount = currentText.split("\n").length;
          const oldLines = Math.max(0, lines.length - activeCount);
          for (const line of Array.from(lines).slice(0, oldLines)) {
            const content = document.createElement("span");
            content.className = "fb-old";
            const nodes = Array.from(line.childNodes).filter(node => node.nodeName !== "A");
            content.append(...nodes);
            line.append(content);
          }
          return pre;
        }
        const span = element("span", "", code);
        span.textContent = step.code;
        return span;
      });
      // Reuse the same output node across silent steps and backward navigation.
      const outputs = new Map();
      let previous = -1;
      function show() {
        const i = fragments.filter(f => f.classList.contains("visible")).length;
        if (fullLines.length) {
          const activeLines = new Set(chunks[i]);
          fullLines.forEach(node => node.classList.toggle("fb-current", activeLines.has(node)));
        } else chunks.forEach((node, j) => {
          node.hidden = numbered.length ? j !== i : !full && j > i;
          if (!numbered.length) node.classList.toggle("fb-old", !full && j < i);
          node.classList.toggle("fb-current", full && j === i);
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
          const focus = fullLines.length ? chunks[i][0] : numbered.length ? chunks[i].querySelector("code > span:last-child") : chunks[i];
          if (focus && (focus.offsetTop + focus.offsetHeight > left.scrollTop + left.clientHeight ||
              focus.offsetTop < left.scrollTop)) {
            left.scrollTop = Math.max(0, focus.offsetTop + focus.offsetHeight - left.clientHeight);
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
