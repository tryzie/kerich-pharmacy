// Kerich Pharmaceuticals demo: cart (localStorage), shop search/filter, WhatsApp checkout.
// Plain JS, no libraries, loaded with `defer`.
(() => {
  const B = document.body.dataset.base || "";
  const WA = document.body.dataset.wa;
  const KEY = "kp_cart";
  const fmt = (v) => "KSh " + Number(v).toLocaleString("en-KE", { maximumFractionDigits: 2 });
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const imgUrl = (id, size) => `${B}/img/p/${id}-${size}.webp`;

  // ---- cart storage (wrapped: storage can be unavailable in private modes)
  const load = () => { try { return JSON.parse(localStorage.getItem(KEY)) || []; } catch { return []; } };
  const save = (c) => { try { localStorage.setItem(KEY, JSON.stringify(c)); } catch {} badge(); };
  const badge = () => {
    const n = load().reduce((a, x) => a + x.q, 0);
    document.querySelectorAll("[data-count]").forEach((el) => { el.textContent = n; });
  };
  const toast = (msg) => {
    const t = document.querySelector(".toast");
    if (!t) return;
    t.textContent = msg; t.classList.add("show");
    clearTimeout(toast.t); toast.t = setTimeout(() => t.classList.remove("show"), 2200);
  };
  const add = (p, q = 1) => {
    const c = load();
    const hit = c.find((x) => x.id === p.id);
    if (hit) hit.q += q; else c.push({ id: p.id, n: p.n, p: p.p, s: p.s, i: p.i, q });
    save(c);
    toast(`Added to cart: ${p.n}`);
  };

  document.addEventListener("click", (ev) => {
    const b = ev.target.closest("button.add");
    if (!b) return;
    const p = JSON.parse(b.dataset.p);
    const qEl = b.dataset.qty && document.querySelector(b.dataset.qty);
    add(p, Math.max(1, parseInt(qEl ? qEl.value : 1, 10) || 1));
  });
  badge();

  const openWA = (text) => { window.location.href = `https://wa.me/${WA}?text=${encodeURIComponent(text)}`; };
  const pic = (x, size, cls = "") => x.i
    ? `<img class="${cls}" src="${imgUrl(x.id, size)}" width="${size}" height="${size}" alt="${esc(x.n)}" loading="lazy" decoding="async">`
    : `<div class="${cls} noimg" role="img" aria-label="${esc(x.n)}"></div>`;

  // ---- cart page
  const cartEl = document.querySelector("[data-cart]");
  if (cartEl) {
    const form = document.querySelector("[data-checkout]");
    const render = () => {
      const c = load();
      if (!c.length) {
        cartEl.innerHTML = `<p class="muted">Your cart is empty. <a href="${B}/shop/">Start shopping</a>.</p>`;
        form.hidden = true; return;
      }
      const total = c.reduce((a, x) => a + x.p * x.q, 0);
      cartEl.innerHTML = c.map((x) => `
        <div class="line">${pic(x, 300)}
          <div><a href="${B}/product/${x.s}/">${esc(x.n)}</a><div class="muted small">${fmt(x.p)} each</div>
          <button class="rm" data-rm="${x.id}">Remove</button></div>
          <div class="qty"><button data-dq="${x.id}" data-d="-1" aria-label="Decrease quantity">−</button><span>${x.q}</span><button data-dq="${x.id}" data-d="1" aria-label="Increase quantity">+</button></div>
          <b class="lt">${fmt(x.p * x.q)}</b></div>`).join("") +
        `<div class="total"><span>Subtotal</span><span>${fmt(total)}</span></div><p class="muted small">Delivery fee is confirmed on WhatsApp.</p>`;
      form.hidden = false;
    };
    cartEl.addEventListener("click", (ev) => {
      const t = ev.target;
      let c = load();
      if (t.dataset.rm) c = c.filter((x) => x.id !== +t.dataset.rm);
      else if (t.dataset.dq) {
        const it = c.find((x) => x.id === +t.dataset.dq);
        it.q += +t.dataset.d;
        if (it.q < 1) c = c.filter((x) => x !== it);
      } else return;
      save(c); render();
    });
    form.addEventListener("submit", (ev) => {
      ev.preventDefault();
      const f = new FormData(form), c = load();
      const total = c.reduce((a, x) => a + x.p * x.q, 0);
      const lines = c.map((x) => `• ${x.q} × ${x.n} = ${fmt(x.p * x.q)}`).join("\n");
      openWA(`Hello Kerich Pharmacy, I would like to place an order:\n\n${lines}\n\nSubtotal: ${fmt(total)}\n\n` +
        `Name: ${f.get("name")}\nPhone: ${f.get("phone")}\nLocation: ${f.get("loc")}\nPayment: ${f.get("pay")}` +
        (f.get("notes") ? `\nNotes: ${f.get("notes")}` : ""));
    });
    render();
  }

  // ---- prescription form
  const rx = document.querySelector("[data-rx]");
  if (rx) rx.addEventListener("submit", (ev) => {
    ev.preventDefault();
    const f = new FormData(rx);
    openWA(`Hello Kerich Pharmacy, I would like to submit a prescription (photo attached).\n\nName: ${f.get("name")}\nPhone: ${f.get("phone")}` +
      (f.get("loc") ? `\nLocation: ${f.get("loc")}` : "") + (f.get("notes") ? `\nNotes: ${f.get("notes")}` : ""));
  });

  // ---- shop: client-side search over products.json (fetched only on this page)
  const gridEl = document.querySelector("[data-grid]");
  const filters = document.querySelector("[data-filters]");
  if (gridEl && filters) {
    const PAGE = 24;
    let all = [], view = [], shown = 0;
    const moreBtn = document.querySelector("[data-more]");
    const resEl = document.querySelector("[data-results]");
    const params = new URLSearchParams(location.search);
    ["q", "c", "sort"].forEach((k) => { if (params.get(k)) filters.elements[k].value = params.get(k); });
    if (params.get("sale")) filters.elements.sale.checked = true;
    const headerQ = document.getElementById("q");
    if (headerQ && params.get("q")) headerQ.value = params.get("q");

    const card = (x) => {
      const url = `${B}/product/${x.s}/`;
      const off = x.o && x.r > x.p ? Math.round(100 - (x.p / x.r) * 100) : 0;
      const data = esc(JSON.stringify({ id: x.id, n: x.n, p: x.p, s: x.s, i: !!x.i }));
      return `<article class="card">${off ? `<span class="badge">-${off}%</span>` : ""}
        <a href="${url}" class="cimg">${pic(x, 300, "pimg")}</a>
        <div class="cbody"><span class="ccat">${esc(x.cn)}</span>
        <h3 class="cname"><a href="${url}">${esc(x.n)}</a></h3>
        <p class="price"><span class="now">${fmt(x.p)}</span>${off ? ` <s class="was">${fmt(x.r)}</s>` : ""}</p>
        ${x.k ? `<button class="btn add" data-p="${data}">Add to cart</button>` : `<span class="oos">Out of stock</span>`}</div></article>`;
    };
    const norm = (s) => s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
    const apply = () => {
      const q = norm(filters.elements.q.value.trim()).split(/\s+/).filter(Boolean);
      const c = filters.elements.c.value, sale = filters.elements.sale.checked, sort = filters.elements.sort.value;
      view = all.filter((x) => (!c || x.c.includes(c)) && (!sale || x.o) && q.every((w) => x._n.includes(w)));
      if (sort === "low") view.sort((a, b) => a.p - b.p);
      else if (sort === "high") view.sort((a, b) => b.p - a.p);
      else if (sort === "az") view.sort((a, b) => a.n.localeCompare(b.n));
      shown = 0; gridEl.innerHTML = "";
      resEl.textContent = `${view.length.toLocaleString()} products`;
      if (!view.length) gridEl.innerHTML = `<p class="muted">No products match. Try another word, or <a href="https://wa.me/${WA}">ask us on WhatsApp</a>.</p>`;
      more();
      const u = new URLSearchParams();
      if (filters.elements.q.value.trim()) u.set("q", filters.elements.q.value.trim());
      if (c) u.set("c", c); if (sale) u.set("sale", "1"); if (sort !== "pop") u.set("sort", sort);
      history.replaceState(null, "", "?" + u.toString());
    };
    const more = () => {
      gridEl.insertAdjacentHTML("beforeend", view.slice(shown, shown + PAGE).map(card).join(""));
      shown += PAGE;
      moreBtn.hidden = shown >= view.length;
    };
    moreBtn.addEventListener("click", more);
    let t;
    filters.addEventListener("input", () => { clearTimeout(t); t = setTimeout(apply, 150); });
    filters.addEventListener("submit", (ev) => { ev.preventDefault(); apply(); });
    fetch(`${B}/products.json`).then((r) => r.json()).then((d) => {
      all = d.map((x) => ({ ...x, _n: norm(x.n + " " + x.cn) }));
      apply();
    }).catch(() => { gridEl.innerHTML = `<p class="muted">Could not load products. Please refresh.</p>`; });
  }
})();
