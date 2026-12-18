/* Decorator's Carpet Care, Inc. — Interactive Clean Pass Behaviors */
(() => {
  const RM = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const $ = (s, c = document) => c.querySelector(s);
  const $$ = (s, c = document) => Array.from(c.querySelectorAll(s));

  // 1. Scroll progress extraction bar
  const setSp = () => {
    const h = document.documentElement.scrollHeight - window.innerHeight;
    const sp = h > 0 ? Math.min(1, Math.max(0, window.scrollY / h)) : 0;
    document.documentElement.style.setProperty('--sp', sp.toFixed(4));
  };
  window.addEventListener('scroll', setSp, { passive: true });
  setSp();

  // 2. Skippable Extraction Pass intro (homepage only, once per session, <=2s, zero overlap)
  const intro = $('#pass-intro');
  const wand = $('#pass-intro-wand');
  if (intro && wand) {
    const skipIntro = RM || sessionStorage.getItem('dcc_intro') === '1' || new URLSearchParams(location.search).has('no_intro');
    if (skipIntro) {
      intro.remove();
      wand.remove();
    } else {
      sessionStorage.setItem('dcc_intro', '1');
      intro.hidden = false;
      wand.hidden = false;
      let finished = false;
      const sweep = () => {
        if (finished) return;
        finished = true;
        intro.classList.add('sweeping');
        wand.classList.add('sweeping');
        setTimeout(() => {
          intro.classList.add('done');
          wand.classList.add('done');
          setTimeout(() => { intro.remove(); wand.remove(); }, 220);
        }, 740);
      };
      const t = setTimeout(sweep, 950);
      const fastSkip = () => { clearTimeout(t); sweep(); };
      intro.addEventListener('click', fastSkip, { once: true });
      window.addEventListener('keydown', fastSkip, { once: true });
    }
  }

  // 3. Desktop Services Dropdown & Mobile Drawer
  const dd = $('.has-dd');
  if (dd) {
    const trig = $('.dd-trig', dd);
    const menu = $('.dd-menu', dd);
    const setOpen = (v) => {
      dd.classList.toggle('open', v);
      trig.setAttribute('aria-expanded', String(v));
      menu.hidden = !v;
    };
    trig.addEventListener('click', (e) => { e.stopPropagation(); setOpen(menu.hidden); });
    document.addEventListener('click', (e) => { if (!dd.contains(e.target)) setOpen(false); });
    document.addEventListener('keydown', (e) => { if (e.key === 'Escape') setOpen(false); });
  }

  const burger = $('#burger');
  const mnav = $('#mnav');
  if (burger && mnav) {
    burger.addEventListener('click', () => {
      const open = mnav.hidden;
      mnav.hidden = !open;
      burger.setAttribute('aria-expanded', String(open));
      document.body.style.overflow = open ? 'hidden' : '';
    });
    $$('a', mnav).forEach(a => a.addEventListener('click', () => {
      mnav.hidden = true;
      burger.setAttribute('aria-expanded', 'false');
      document.body.style.overflow = '';
    }));
  }

  // 4. Floor-Pass Viewer (Signature Prop #1)
  const pv = $('#pass-viewer');
  if (pv) {
    const slides = $$('.pv-slide', pv);
    const wandEl = $('.pv-wand', pv);
    const codeEl = $('.pv-code', pv);
    const nameEl = $('.pv-name', pv);
    let idx = 0;
    let timer = null;

    const showSlide = (nextIdx, animate = true) => {
      const prev = slides[idx];
      idx = (nextIdx + slides.length) % slides.length;
      const cur = slides[idx];
      if (cur.loading === 'lazy') cur.loading = 'eager';
      slides.forEach((s, i) => {
        s.classList.remove('active', 'wiping');
        if (i === idx) s.classList.add('active');
      });
      if (animate && !RM && prev !== cur) {
        prev.classList.add('active');
        cur.classList.add('wiping');
        if (wandEl) {
          wandEl.classList.remove('run');
          void wandEl.offsetWidth;
          wandEl.classList.add('run');
        }
        setTimeout(() => {
          prev.classList.remove('active');
          cur.classList.remove('wiping');
          cur.classList.add('active');
        }, 600);
      }
      if (codeEl) codeEl.textContent = cur.dataset.code || '';
      if (nameEl) nameEl.textContent = cur.dataset.label || '';
    };

    $('#pv-prev', pv)?.addEventListener('click', () => showSlide(idx - 1, true));
    $('#pv-next', pv)?.addEventListener('click', () => showSlide(idx + 1, true));

    const startAuto = () => {
      if (RM) return;
      clearInterval(timer);
      timer = setInterval(() => { if (!document.hidden) showSlide(idx + 1, true); }, 5200);
    };
    pv.addEventListener('mouseenter', () => clearInterval(timer));
    pv.addEventListener('mouseleave', startAuto);
    pv.addEventListener('focusin', () => clearInterval(timer));
    pv.addEventListener('focusout', startAuto);
    setTimeout(() => slides.forEach(s => { s.loading = 'eager'; }), 1200);
    startAuto();
  }

  // 5. Interactive Before/After Extraction Pass Drag Slider (Signature Prop #2)
  $$('[data-ba]').forEach(box => {
    const stage = $('.ba-stage', box);
    const afterWrap = $('.ba-after-wrap', box);
    const handle = $('.ba-handle', box);
    const range = $('.ba-range', box);
    const status = $('.ba-status', box);
    const demoBtn = $('.ba-demo', box);
    let pct = 50;

    const setPct = (v) => {
      pct = Math.max(4, Math.min(96, v));
      // Left side = Before, Right side = After (or swipe left-to-right to clean!)
      // Let's make left side = Cleaned (After) so pulling left->right wipes the floor clean!
      afterWrap.style.clipPath = `inset(0 ${(100 - pct).toFixed(1)}% 0 0)`;
      handle.style.left = `${pct.toFixed(1)}%`;
      if (range) range.value = String(Math.round(pct));
      if (status) status.textContent = `EXTRACTED: ${Math.round(pct)}%`;
    };
    setPct(54);

    let dragging = false;
    const fromClientX = (cx) => {
      const r = stage.getBoundingClientRect();
      setPct(((cx - r.left) / r.width) * 100);
    };
    stage.addEventListener('pointerdown', (e) => {
      dragging = true;
      stage.setPointerCapture(e.pointerId);
      fromClientX(e.clientX);
    });
    stage.addEventListener('pointermove', (e) => { if (dragging) fromClientX(e.clientX); });
    stage.addEventListener('pointerup', () => { dragging = false; });
    stage.addEventListener('pointercancel', () => { dragging = false; });
    range?.addEventListener('input', () => setPct(Number(range.value)));

    demoBtn?.addEventListener('click', () => {
      if (RM) { setPct(92); return; }
      let p = 8;
      const step = () => {
        p += 2.2;
        setPct(Math.min(92, p));
        if (p < 92) requestAnimationFrame(step);
      };
      requestAnimationFrame(step);
    });
  });

  // 6. Scroll reveals, Odometer counters & 4-Pass Protocol
  const setOdo = (el, instant) => {
    $$('.odo-col', el).forEach((col, i) => {
      const d = Number(col.dataset.d || 0);
      const strip = $('.odo-strip', col);
      if (!strip) return;
      strip.style.transitionDelay = instant ? '0ms' : `${i * 110}ms`;
      strip.style.transform = `translateY(-${d}em)`;
    });
    el.dataset.done = '1';
  };

  if (RM) {
    $$('[data-r]').forEach(el => el.classList.add('in'));
    $$('.step').forEach(el => el.classList.add('on'));
    $$('.odo').forEach(el => setOdo(el, true));
  } else {
    const io = new IntersectionObserver((entries) => {
      entries.forEach(en => {
        if (!en.isIntersecting) return;
        const el = en.target;
        if (el.hasAttribute('data-r')) el.classList.add('in');
        if (el.classList.contains('step')) el.classList.add('on');
        if (el.classList.contains('odo') && !el.dataset.done) setOdo(el, false);
        io.unobserve(el);
      });
    }, { threshold: 0.14 });
    $$('[data-r], .step, .odo').forEach(el => io.observe(el));
  }

  // 7. Interactive Free Inspection Ticket Builder
  const tool = $('#inspection-tool');
  if (tool) {
    let propType = 'Commercial Office';
    const surfaces = new Set(['Carpet Cleaning & Maintenance']);
    const notesEl = $('#it-notes', tool);
    const outProp = $('#tk-prop', tool);
    const outSurf = $('#tk-surf', tool);
    const outMail = $('#tk-mail', tool);

    const syncTicket = () => {
      const list = Array.from(surfaces);
      const surfText = list.length ? list.join(', ') : 'General Floor Inspection';
      const notes = (notesEl?.value || '').trim();
      if (outProp) outProp.textContent = propType;
      if (outSurf) outSurf.textContent = surfText;
      const subj = encodeURIComponent(`Free Inspection Request — ${propType}`);
      const body = encodeURIComponent(
        `Hello Stan,\n\nI would like to request a free, no-obligation inspection and sample clean from Decorator's Carpet Care, Inc.\n\n` +
        `Property Type: ${propType}\n` +
        `Services Needed: ${surfText}\n` +
        (notes ? `Notes / Approximate Size: ${notes}\n` : '') +
        `\nPlease let me know a good time to connect.\n`
      );
      if (outMail) outMail.href = `mailto:sales@decoratorscarpetcare.com?subject=${subj}&body=${body}`;
    };

    $$('[data-prop]', tool).forEach(btn => {
      btn.addEventListener('click', () => {
        $$('[data-prop]', tool).forEach(b => { b.classList.remove('on'); b.setAttribute('aria-pressed', 'false'); });
        btn.classList.add('on');
        btn.setAttribute('aria-pressed', 'true');
        propType = btn.dataset.prop;
        syncTicket();
      });
    });

    $$('[data-surf]', tool).forEach(btn => {
      btn.addEventListener('click', () => {
        const val = btn.dataset.surf;
        if (surfaces.has(val)) { surfaces.delete(val); btn.classList.remove('on'); btn.setAttribute('aria-pressed', 'false'); }
        else { surfaces.add(val); btn.classList.add('on'); btn.setAttribute('aria-pressed', 'true'); }
        syncTicket();
      });
    });
    notesEl?.addEventListener('input', syncTicket);
    syncTicket();
  }

  // 8. Gallery Filter + Accessible Lightbox (no src until opened!)
  const gal = $('#gal-grid');
  const lb = $('#dlb');
  if (gal && lb) {
    const items = $$('.gal-item', gal);
    const lbImg = $('#dlb-img', lb);
    let visible = items;
    let cur = 0;

    $$('[data-gcat]').forEach(btn => {
      btn.addEventListener('click', () => {
        const cat = btn.dataset.gcat;
        $$('[data-gcat]').forEach(b => { b.classList.remove('on'); b.setAttribute('aria-pressed', 'false'); });
        btn.classList.add('on');
        btn.setAttribute('aria-pressed', 'true');
        items.forEach(it => { it.hidden = !(cat === 'all' || it.dataset.cat === cat); });
        visible = items.filter(it => !it.hidden);
      });
    });

    const openAt = (i) => {
      visible = items.filter(it => !it.hidden);
      cur = (i + visible.length) % visible.length;
      const img = $('img', visible[cur]);
      lbImg.src = img.currentSrc || img.src;
      lbImg.alt = img.alt;
      lb.hidden = false;
      document.body.style.overflow = 'hidden';
      $('#dlb-close', lb)?.focus();
    };
    const closeLb = () => {
      lb.hidden = true;
      lbImg.removeAttribute('src');
      document.body.style.overflow = '';
    };

    items.forEach(it => it.addEventListener('click', () => {
      visible = items.filter(x => !x.hidden);
      openAt(visible.indexOf(it));
    }));
    $('#dlb-prev', lb)?.addEventListener('click', () => openAt(cur - 1));
    $('#dlb-next', lb)?.addEventListener('click', () => openAt(cur + 1));
    $('#dlb-close', lb)?.addEventListener('click', closeLb);
    lb.addEventListener('click', (e) => { if (e.target === lb) closeLb(); });
    document.addEventListener('keydown', (e) => {
      if (lb.hidden) return;
      if (e.key === 'Escape') closeLb();
      if (e.key === 'ArrowLeft') openAt(cur - 1);
      if (e.key === 'ArrowRight') openAt(cur + 1);
    });
  }

  // 9. Dismissible Demo Pill
  const dp = $('#demo-pill');
  if (dp) {
    if (sessionStorage.getItem('dcc_dp') === '1') dp.remove();
    else $('button', dp)?.addEventListener('click', () => { sessionStorage.setItem('dcc_dp', '1'); dp.remove(); });
  }
})();
