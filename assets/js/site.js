/* Otonom Sistemleri: ortak betik
   Sunucu yok: haberler, duyurular ve üyeler tarayıcının localStorage alanında tutulur. */
(function () {
  "use strict";

  var KEY_POSTS = "os.posts.v3";
  var KEY_MEMBERS = "os.members.v1";
  var MONTHS = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"];
  var ARROW = '<svg viewBox="0 0 22 12" aria-hidden="true" focusable="false"><path d="M0 5h18.2L14 .8 15.2 0 21.6 6 15.2 12 14 11.2 18.2 7H0z" fill="currentColor"/></svg>';
  var root = document.documentElement;
  var MOTION = root.classList.contains("motion");
  var INK = "#06101A", STEEL = "#63676C", PAPER = "#F4F4F2", SOFT = "#E4E4E1";

  var SEED = [
    { id: "s1", type: "haber", featured: true, date: "2026-12-11",
      title: "Kar altında 40 kilometre: rotayı kendisi çizdi",
      summary: "Teslimat aracımız kış testini insan müdahalesi olmadan tamamladı.",
      body: "Araç, kapanan iki yolu sensör verisiyle fark edip rotayı yeniden hesapladı.\n\nTest boyunca güvenlik sürücüsü hiç direksiyona dokunmadı." },
    { id: "s2", type: "haber", featured: true, date: "2026-12-04",
      title: "Lidar yerine iki kamera: ilk sonuçlar",
      summary: "Düşük maliyetli stereo kamerayla lidar seviyesine yaklaştık.",
      body: "Kapalı alan denemelerinde hata payı yüzde 3'ün altında kaldı.\n\nSıradaki adım yağmur ve gece sürüşü." },
    { id: "s3", type: "haber", featured: true, date: "2026-11-27",
      title: "Beş İHA tek komutla iniş yaptı",
      summary: "Merkezi kontrolcü olmadan, birbirleriyle konuşarak.",
      body: "Her İHA yalnızca en yakın iki komşusunun konumunu biliyor. İniş sırası bu bilgiden kendiliğinden çıkıyor." },
    { id: "s4", type: "haber", featured: false, date: "2026-11-12",
      title: "Rota planlayıcımız açık kaynak oldu",
      summary: "Saha testlerinde kullandığımız planlayıcı artık herkese açık.",
      body: "Depoda simülasyon senaryoları ve örnek haritalar da var." },
    { id: "s5", type: "duyuru", featured: false, date: "2026-12-20",
      title: "Atölye: ROS 2 ile ilk otonom robot",
      summary: "İstanbul, 14.00. Üyelere ücretsiz.",
      body: "Kendi bilgisayarını getir. Kurulum yönergesi kayıttan sonra e-postayla gelecek." },
    { id: "s6", type: "duyuru", featured: false, date: "2026-12-31",
      title: "2027 saha takımı başvuruları açık",
      summary: "Son gün 31 Aralık.",
      body: "Seçilen ekip mart–ekim döneminde üç saha testinde görev alacak." },
    { id: "s7", type: "duyuru", featured: false, date: "2026-12-16",
      title: "Simülasyon sunucusu 16 Aralık gecesi bakımda",
      summary: "23.00–02.00 arası kapalı.",
      body: "Kayıtlı oturumlar korunacak." }
  ];

  /* ---------- Veri ---------- */
  function read(key, fb) { try { var v = JSON.parse(localStorage.getItem(key)); return v == null ? fb : v; } catch (e) { return fb; } }
  function write(key, val) { try { localStorage.setItem(key, JSON.stringify(val)); return true; } catch (e) { return false; } }
  function byDateDesc(a, b) { return a.date < b.date ? 1 : a.date > b.date ? -1 : 0; }
  function posts() {
    var p = read(KEY_POSTS, null);
    if (!Array.isArray(p)) { p = SEED.slice(); write(KEY_POSTS, p); }
    return p.slice().sort(byDateDesc);
  }
  function members() { var m = read(KEY_MEMBERS, []); return Array.isArray(m) ? m : []; }

  /* ---------- Yardımcılar ---------- */
  function esc(s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]; }); }
  function parts(iso) { var d = (iso || "").split("-"); return { y: +d[0], m: +d[1] - 1, d: +d[2] }; }
  function longDate(iso) { var p = parts(iso); return p.d + " " + MONTHS[p.m] + " " + p.y; }
  function pad2(n) { return (n < 10 ? "0" : "") + n; }
  function $(s, r) { return (r || document).querySelector(s); }
  function link(p) { return "haber.html?id=" + encodeURIComponent(p.id); }
  function today() { var d = new Date(); return d.getFullYear() + "-" + pad2(d.getMonth() + 1) + "-" + pad2(d.getDate()); }
  function typeName(p) { return p.type === "duyuru" ? "Duyuru" : "Haber"; }
  function dateTag(p, withType) {
    return '<time class="date" datetime="' + esc(p.date) + '">' + longDate(p.date) + (withType && p.type === "duyuru" ? "<small>Duyuru</small>" : "") + "</time>";
  }

  /* ---------- Giriş sahnesi: logonun büyütülmüş hali ----------
     Bıçak kavsi lacivert alanı keser; altında C halkası ve A bacakları bütün olarak durur. */
  var SCENE =
    '<defs><mask id="heroCut" maskUnits="userSpaceOnUse" x="-400" y="-400" width="2400" height="1800">' +
    '<path class="h-sweep" d="M-900 -400H1700L2000 1400H-900Z" fill="#fff"/></mask></defs>' +
    '<rect x="-400" y="-400" width="2400" height="1800" fill="' + PAPER + '"/>' +
    '<g class="h-par h-par--ring"><g transform="translate(1300 400) scale(.92) translate(-1300 -400)"><path class="h-ring" d="M1153.7 450.2A250 250 0 1 0 1097.9 850.4L1140.6 667.5A154 154 0 1 1 1087.0 519.2Z" fill="' + INK + '"/></g></g>' +
    '<g class="h-par h-par--a"><g transform="translate(1300 400) scale(.92) translate(-1300 -400)"><path class="h-leg" d="M1290 240H1385L1535 880H1440Z" fill="' + INK + '"/>' +
    '<path class="h-leg h-leg--2" d="M1225 285L1308 380L1191 880H1086Z" fill="' + INK + '"/></g></g>' +
    '<path class="h-lid" d="M1640 12Q550 282 -40 882V1400H2000V12Z" fill="' + INK + '"/>' +
    '<g mask="url(#heroCut)"><path d="M-40 900Q550 300 1640 30V104Q572 384 -40 982Z" fill="' + PAPER + '"/>' +
    '<path d="M-140 1010Q562 330 1650 48Q590 388 -140 1010Z" fill="' + STEEL + '"/></g>' +
    '<path d="M-400 -400H2000V30H1640Q550 300 -40 900V1400H-400Z" fill="' + INK + '"/>';
  function svg(vb, body, par) {
    return '<svg viewBox="' + vb + '" preserveAspectRatio="' + (par || "xMidYMid slice") + '" aria-hidden="true" focusable="false">' + body + "</svg>";
  }

  /* ---------- Logodan türeyen üç işaret (kare tuval, ortası güvenli alan) ---------- */
  function blade(d, bg) { return '<g class="mk-blade"><path d="' + d + '" fill="' + bg + '" stroke="' + bg + '" stroke-width="18" stroke-linejoin="round"/><path d="' + d + '" fill="' + STEEL + '"/></g>'; }
  var MARKS = {
    ring: function (bg) {
      return '<rect width="400" height="400" fill="' + bg + '"/>' +
        '<path class="mk-ring" d="M275.8 133.0A112 112 0 1 0 275.8 277.0L243.6 250.0A70 70 0 1 1 243.6 160.0Z" fill="' + INK + '"/>' +
        blade("M10 338Q200 205 392 66Q210 228 10 338Z", bg);
    },
    peak: function (bg) {
      return '<rect width="400" height="400" fill="' + bg + '"/>' +
        '<path class="mk-leg" d="M214 70H256L330 362H288Z" fill="' + INK + '"/>' +
        '<path class="mk-leg mk-leg--2" d="M167 170L203 214L166 362H119Z" fill="' + INK + '"/>' +
        blade("M10 250Q190 120 392 36Q200 148 10 250Z", bg);
    },
    sweep: function (bg) {
      return '<rect width="400" height="400" fill="' + bg + '"/>' +
        '<path class="mk-ink" d="M-10 -10H410V70Q200 120 -10 300Z" fill="' + INK + '"/>' +
        blade("M-10 338Q210 160 410 98Q222 186 -10 338Z", bg);
    }
  };
  var ORDER = ["ring", "peak", "sweep"];
  function hash(s) { var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
  function markFor(p, i) {
    if (typeof i === "number") return ORDER[i % 3];
    return p.type === "duyuru" ? "ring" : ORDER[1 + hash(String(p.id)) % 2];
  }
  function shot(kind) { return '<div class="shot">' + svg("0 0 400 400", MARKS[kind](SOFT)) + "</div>"; }

  var EDGE = '<svg class="band__edge" viewBox="0 0 1600 160" preserveAspectRatio="xMinYMax slice" aria-hidden="true" focusable="false">' +
    '<path class="e-ink" d="M0 0H1600V6Q620 40 0 150Z" fill="' + INK + '"/>' +
    '<path class="e-blade" d="M60 162Q640 64 1600 22Q660 104 60 162Z" fill="' + STEEL + '"/></svg>';

  /* ---------- Üst, bant, giriş, alt ---------- */
  function chrome() {
    var page = document.body.getAttribute("data-page");
    var cur = function (p) { return page === p || (p === "haberler" && page === "haber") ? ' aria-current="page"' : ""; };
    var head = $("[data-top]");
    if (head) {
      head.className = "top";
      head.innerHTML = '<div class="wrap">' +
        '<a class="top__logo" href="index.html" aria-label="Otonom Sistemleri ana sayfa"><img src="assets/img/logo-kisa-acik.svg" alt="Otonom Sistemleri" width="420" height="180"></a>' +
        '<button class="top__toggle" type="button" aria-expanded="false" aria-controls="nav">Menü</button>' +
        '<nav id="nav" aria-label="Ana menü">' +
        '<a href="haberler.html"' + cur("haberler") + ">Haberler</a>" +
        '<a href="yayin-ekle.html"' + cur("ekle") + ">Yayın ekle</a>" +
        '<a class="cut cut--paper" href="uye-ol.html"' + cur("uye") + ">Üye ol</a></nav></div>";
      var t = $(".top__toggle", head);
      t.addEventListener("click", function () {
        var open = !head.classList.contains("is-open") || head.classList.contains("is-closing");
        if (open) { head.classList.remove("is-closing"); head.classList.add("is-open"); }
        else if (MOTION) {
          head.classList.add("is-closing");
          setTimeout(function () { if (head.classList.contains("is-closing")) head.classList.remove("is-open", "is-closing"); }, 260);
        } else head.classList.remove("is-open");
        t.setAttribute("aria-expanded", open ? "true" : "false");
        t.textContent = open ? "Kapat" : "Menü";
      });
    }
    var band = $("[data-band]");
    if (band) {
      band.className = "band";
      band.innerHTML = '<div class="wrap"><h1 class="wide">' + esc(band.getAttribute("data-band")) + "</h1></div>" + EDGE;
    }
    var hero = $("[data-hero]");
    if (hero) {
      hero.insertAdjacentHTML("beforeend",
        '<div class="hero__art hero__art--d">' + svg("0 0 1600 900", SCENE, "xMidYMid meet") + "</div>");
      var mq = window.matchMedia("(max-width: 860px)");
      var drawHero = function () {
        var box = $(".hero__art", hero);
        box.innerHTML = mq.matches ? svg("560 0 1040 960", SCENE, "xMaxYMax slice") : svg("0 0 1600 900", SCENE, "xMidYMid meet");
      };
      drawHero();
      if (mq.addEventListener) mq.addEventListener("change", drawHero);
    }
    var foot = $("[data-foot]");
    if (foot) {
      var join = foot.hasAttribute("data-join");
      foot.className = "roof";
      foot.innerHTML = '<div class="roof__in">' +
        (join ? '<div class="join wrap"><h2 class="wide">Ekibe katıl</h2><a class="cut cut--paper" href="uye-ol.html">Üye ol ' + ARROW + "</a></div>" : "") +
        '<div class="foot wrap"><img src="assets/img/logo-kisa-acik.svg" alt="Otonom Sistemleri" width="420" height="180">' +
        "<small>© " + new Date().getFullYear() + " Otonom Sistemleri, İstanbul</small>" +
        '<nav aria-label="Alt menü"><a href="haberler.html">Haberler</a><a href="uye-ol.html">Üye ol</a><a href="mailto:iletisim@otonomsistemleri.org">İletişim</a></nav></div></div>';
    }
  }

  function row(p, i) {
    return '<a style="--i:' + (i || 0) + '" href="' + link(p) + '">' + dateTag(p, true) + '<h3 class="item">' + esc(p.title) + "</h3></a>";
  }

  var pages = {};

  pages.home = function () {
    var all = posts(), now = today();
    var feat = all.filter(function (p) { return p.featured; }).slice(0, 3);
    var ann = all.filter(function (p) { return p.type === "duyuru"; });
    var upcoming = ann.filter(function (p) { return p.date >= now; }).sort(function (a, b) { return -byDateDesc(a, b); });
    var past = ann.filter(function (p) { return p.date < now; });
    ann = upcoming.concat(past).slice(0, 3);

    $("[data-featured]").innerHTML = feat.length ? feat.map(function (p, i) {
      return '<a href="' + link(p) + '">' + shot(markFor(p, i)) + '<h3 class="item">' + esc(p.title) + "</h3></a>";
    }).join("") : '<p class="empty">Henüz öne çıkan yayın yok.</p>';

    $("[data-board]").innerHTML = (ann.length ? ann.map(function (p) {
      return '<a href="' + link(p) + '">' + dateTag(p) + '<h3 class="item">' + esc(p.title) + "</h3></a>";
    }).join("") : '<p class="empty">Şu an duyuru yok.</p>') +
      '<a class="more" href="haberler.html?tur=duyuru">Tüm duyurular ' + ARROW + "</a>";
  };

  pages.haberler = function () {
    var all = posts();
    var state = { type: new URLSearchParams(location.search).get("tur") || "hepsi", q: "" };
    var tabs = document.querySelectorAll("[data-filter]");
    var search = $("[data-search]");
    function norm(s) { return String(s).toLocaleLowerCase("tr-TR"); }
    function draw() {
      tabs.forEach(function (t) { t.setAttribute("aria-pressed", t.getAttribute("data-filter") === state.type ? "true" : "false"); });
      var q = norm(state.q.trim());
      var list = all.filter(function (p) {
        return (state.type === "hepsi" || p.type === state.type) && (!q || norm(p.title + " " + p.summary).indexOf(q) !== -1);
      });
      $("[data-list]").innerHTML = list.length ? list.map(row).join("") :
        '<div class="empty"><h2 class="wide">Eşleşen yayın yok</h2>' +
        (state.q ? "<p>“" + esc(state.q.trim()) + "” için sonuç çıkmadı.</p>" : "<p>Bu türde henüz yayın yok.</p>") +
        '<button class="cut" type="button" data-reset>Tüm yayınları göster</button></div>';
    }
    tabs.forEach(function (t) { t.addEventListener("click", function () { state.type = t.getAttribute("data-filter"); draw(); }); });
    var clear = $("[data-clear]");
    search.addEventListener("input", function (e) { state.q = e.target.value; clear.hidden = !state.q; draw(); });
    clear.addEventListener("click", function () { search.value = ""; state.q = ""; clear.hidden = true; draw(); search.focus(); });
    $("[data-list]").addEventListener("click", function (e) {
      if (!e.target.closest("[data-reset]")) return;
      state = { type: "hepsi", q: "" }; search.value = ""; clear.hidden = true; draw(); search.focus();
    });
    draw();
  };

  pages.haber = function () {
    var id = new URLSearchParams(location.search).get("id");
    var p = posts().filter(function (x) { return x.id === id; })[0];
    var band = $("[data-band]"), h1 = $("h1", band), root = $("[data-article]");
    if (!p) {
      document.title = "Bulunamadı | Otonom Sistemleri";
      h1.textContent = "Bu yayın bulunamadı";
      root.innerHTML = '<div class="article"><div class="empty"><p>Yayın kaldırılmış ya da bağlantı hatalı olabilir.</p>' +
        '<a class="cut" href="haberler.html">Haberlere dön ' + ARROW + "</a></div>" + shot("ring") + "</div>";
      return;
    }
    document.title = p.title + " | Otonom Sistemleri";
    h1.textContent = p.title;
    if (p.title.length > 34) h1.classList.add("long");
    if (p.title.length > 80) h1.classList.add("xlong");
    h1.insertAdjacentHTML("beforebegin", '<span class="kicker">' + typeName(p) + "</span>");
    var prose = String(p.body || "").split(/\n\s*\n/).map(function (s) { return "<p>" + esc(s).replace(/\n/g, "<br>") + "</p>"; }).join("");
    root.innerHTML = '<div class="article"><div>' + dateTag(p) +
      '<p class="lede">' + esc(p.summary) + "</p>" + prose +
      '<a class="more" href="haberler.html' + (p.type === "duyuru" ? "?tur=duyuru" : "") + '">' + (p.type === "duyuru" ? "Tüm duyurular " : "Tüm haberler ") + ARROW + "</a></div>" +
      shot(markFor(p)) + "</div>";
  };

  /* ---------- Form yardımcıları ---------- */
  function setErr(form, name, msg) {
    var el = form.querySelector('[data-err="' + name + '"]');
    if (el) el.textContent = msg || "";
    var input = form.elements[name];
    if (!input) return;
    var target = input.length && !input.tagName ? input[0].closest("fieldset") : input;
    if (target) target.setAttribute("aria-invalid", msg ? "true" : "false");
  }
  function focusFirstErr(form) {
    var bad = form.querySelector('[aria-invalid="true"]');
    if (!bad) return;
    var f = bad.matches("input, textarea") ? bad : bad.querySelector("input");
    if (f) f.focus();
  }
  function clearOnEdit(form) {
    ["input", "change"].forEach(function (ev) { form.addEventListener(ev, function (e) { if (e.target.name) setErr(form, e.target.name, ""); }); });
  }
  function side(kind) {
    var s = $("[data-side]");
    if (s) s.innerHTML = '<div class="shot">' + svg("0 0 400 400", MARKS[kind](SOFT)) + "</div>";
  }

  pages.ekle = function () {
    var form = $("[data-post-form]");
    var list = $("[data-manage]");
    var count = $("[data-count]");
    clearOnEdit(form); side("ring");
    var fresh = null, asking = null;

    function updateCount() { if (count) count.textContent = form.elements.title.value.length + " / 110"; }
    form.elements.title.addEventListener("input", updateCount); updateCount();

    function drawManage() {
      list.innerHTML = posts().map(function (p) {
        var acts = asking === p.id
          ? '<div class="confirm">Silinsin mi? <button class="textbtn textbtn--strong" type="button" data-yes="' + esc(p.id) + '">Evet, sil</button><button class="textbtn" type="button" data-no>Vazgeç</button></div>'
          : '<button class="textbtn" type="button" aria-pressed="' + (p.featured ? "true" : "false") + '" data-feat="' + esc(p.id) + '">' + (p.featured ? "Öne çıkarıldı" : "Öne çıkar") + "</button>" +
            '<button class="textbtn" type="button" data-del="' + esc(p.id) + '">Sil</button>';
        return '<div class="manage__row' + (p.id === fresh ? " is-new" : "") + '">' + dateTag(p) +
          '<span class="manage__type">' + typeName(p) + '</span><a href="' + link(p) + '">' + esc(p.title) + "</a>" + acts + "</div>";
      }).join("") || '<p class="empty">Yayın yok.</p>';
    }
    list.addEventListener("click", function (e) {
      var b = e.target.closest("button");
      if (!b) return;
      var items = posts(), fid = null;
      if (b.hasAttribute("data-del")) { asking = b.getAttribute("data-del"); drawManage(); var y = list.querySelector("[data-yes]"); if (y) y.focus(); return; }
      if (b.hasAttribute("data-no")) { asking = null; drawManage(); return; }
      if (b.hasAttribute("data-yes")) {
        var id = b.getAttribute("data-yes"), gone = b.closest(".manage__row");
        asking = null;
        var commit = function () { write(KEY_POSTS, posts().filter(function (p) { return p.id !== id; })); drawManage(); };
        if (MOTION && gone) { gone.classList.add("is-leaving"); setTimeout(commit, 380); } else commit();
        return;
      }
      if (b.hasAttribute("data-feat")) {
        fid = b.getAttribute("data-feat");
        items.forEach(function (p) { if (p.id === fid) p.featured = !p.featured; });
      }
      write(KEY_POSTS, items); drawManage();
      if (fid) { var fb = list.querySelector('[data-feat="' + fid + '"]'); if (fb) { fb.classList.add("flash"); fb.focus(); } }
    });
    drawManage();

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var el = form.elements, ok = true;
      var title = el.title.value.trim(), body = el.body.value.trim();
      function need(c, n, m) { setErr(form, n, c ? "" : m); if (!c) ok = false; }
      need(title.length > 0, "title", "Başlık boş bırakılamaz.");
      if (title.length > 0) need(title.length >= 6, "title", "Başlık en az 6 karakter olmalı.");
      need(body.length > 0, "body", "Metin boş bırakılamaz.");
      if (body.length > 0) need(body.length >= 20, "body", "Metin en az 20 karakter olmalı.");
      if (!ok) { focusFirstErr(form); return; }
      var first = body.split(/\n/)[0];
      var p = { id: "p" + Date.now().toString(36), type: el.type.value, title: title,
        summary: first.length > 140 ? first.slice(0, 137) + "…" : first, body: body, date: today(), featured: el.featured.checked };
      var items = posts(); items.push(p);
      if (!write(KEY_POSTS, items)) { setErr(form, "body", "Kaydedilemedi, tarayıcı depolaması kapalı olabilir."); return; }
      form.reset(); updateCount(); fresh = p.id; drawManage();
      $("[data-saved]").innerHTML = '<div class="pop"><div class="panel" role="status">“' + esc(p.title) + '” yayınlandı. <a class="more" href="' + link(p) + '">Görüntüle ' + ARROW + "</a></div></div>";
    });
  };

  pages.uye = function () {
    var form = $("[data-member-form]");
    clearOnEdit(form); side("peak");
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var el = form.elements, ok = true;
      var name = el.name.value.trim().replace(/\s+/g, " "), mail = el.email.value.trim().toLocaleLowerCase("tr-TR"),
          field = el.interest.value, pw = el.password.value;
      var mailOk = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(mail);
      function need(c, n, m) { setErr(form, n, c ? "" : m); if (!c) ok = false; }
      need(name.length > 0, "name", "Adını ve soyadını yaz.");
      if (name.length > 0) need(name.split(" ").length >= 2, "name", "Soyadını da yaz.");
      need(mail.length > 0, "email", "E-posta adresini yaz.");
      if (mail.length > 0) need(mailOk, "email", "Bu e-posta adresi geçerli görünmüyor.");
      if (mailOk && members().some(function (m) { return m.email === mail; })) { setErr(form, "email", "Bu e-posta ile zaten kayıt olunmuş."); ok = false; }
      need(!!field, "interest", "Bir ilgi alanı seç.");
      need(pw.length >= 8 && /\d/.test(pw) && /[^\d]/.test(pw), "password", "En az 8 karakter; harf ve rakam içermeli.");
      need(el.consent.checked, "consent", "Devam etmek için onay vermelisin.");
      if (!ok) { focusFirstErr(form); return; }
      form.querySelector("[type=submit]").disabled = true;
      digest(mail + ":" + pw).then(function (h) {
        var list = members();
        list.push({ name: name, email: mail, interest: field, pass: h, joined: today() });
        write(KEY_MEMBERS, list);
        form.outerHTML = '<div class="done" role="status"><h2 class="wide">Hoş geldin, ' + esc(name.split(" ")[0]) + "</h2>" +
          "<p>Kaydın tamamlandı. Atölye ve saha testi duyuruları " + esc(mail) + " adresine gelecek.</p>" +
          '<a class="cut" href="haberler.html">Haberlere geç ' + ARROW + "</a></div>";
        var done = $(".done");
        if (MOTION && done) { splitWords($("h2", done)); show(done); }
      });
    });
  };

  function digest(s) {
    if (window.crypto && crypto.subtle && window.TextEncoder) {
      return crypto.subtle.digest("SHA-256", new TextEncoder().encode(s)).then(function (b) {
        return Array.prototype.map.call(new Uint8Array(b), function (x) { return ("0" + x.toString(16)).slice(-2); }).join("");
      });
    }
    return Promise.resolve("h" + hash(s).toString(16));
  }

  /* ---------- Hareket ----------
     Her şey logodaki bıçak gibi eğik bir kesikle girer; sayfadan çıkarken çapraz bir perde ekranı keser. */
  var boot = Date.now();
  function splitWords(el) {
    if (!el || el.hasAttribute("data-split")) return;
    el.setAttribute("data-split", "");
    var n = 0;
    (function walk(node) {
      Array.prototype.slice.call(node.childNodes).forEach(function (c) {
        if (c.nodeType === 3) {
          var frag = document.createDocumentFragment();
          c.textContent.split(/(\s+)/).forEach(function (t) {
            if (!t) return;
            if (/^\s+$/.test(t)) { frag.appendChild(document.createTextNode(" ")); return; }
            var w = document.createElement("span"), i = document.createElement("span");
            w.className = "w"; i.textContent = t; i.style.setProperty("--wi", Math.min(n++, 12));
            w.appendChild(i); frag.appendChild(w);
          });
          node.replaceChild(frag, c);
        } else if (c.nodeType === 1 && c.tagName !== "BR") walk(c);
      });
    })(el);
  }
  function show(el) {
    if (root.classList.contains("veil-in") && Date.now() - boot < 700) el.style.setProperty("--lead", ".4s");
    requestAnimationFrame(function () { requestAnimationFrame(function () { el.classList.add("in"); }); });
    var i = parseFloat(el.style.getPropertyValue("--i")) || 0;
    setTimeout(function () { el.classList.add("settled"); }, 1800 + i * 90);
  }
  /* Kesikle gizlenen öğenin alanı sıfır göründüğü için IntersectionObserver yerine konum ölçülür. */
  var pending = [], ticking = false;
  function check() {
    ticking = false;
    var limit = window.innerHeight * 0.94;
    pending = pending.filter(function (el) {
      if (el.getBoundingClientRect().top < limit) { show(el); return false; }
      return true;
    });
  }
  function queue() { if (!ticking) { ticking = true; requestAnimationFrame(check); } }
  if (MOTION) { window.addEventListener("scroll", queue, { passive: true }); window.addEventListener("resize", queue); }
  function watch(el, i, cut) {
    if (!el) return;
    if (cut && el.matches(".cut, .chip, .shot, .panel, .field")) { cut = false; el.classList.add("lift"); }
    el.setAttribute(cut ? "data-rv" : "data-obs", "");
    el.style.setProperty("--i", i || 0);
    if (MOTION) { pending.push(el); queue(); } else el.classList.add("in", "settled");
  }
  function each(sel, fn) { Array.prototype.forEach.call(document.querySelectorAll(sel), fn); }

  function motion() {
    if (!MOTION) return;
    var hero = $("[data-hero]");
    if (hero) {
      splitWords($("h1", hero));
      requestAnimationFrame(function () { requestAnimationFrame(function () { hero.classList.add("go"); }); });
      setTimeout(function () { hero.classList.add("played"); }, 3200);
      if (window.matchMedia("(hover: hover) and (min-width: 861px)").matches) {
        var busy = false;
        window.addEventListener("scroll", function () {
          if (busy) return; busy = true;
          requestAnimationFrame(function () {
            busy = false;
            var y = Math.min(window.scrollY, 900);
            Array.prototype.forEach.call(hero.querySelectorAll(".h-par"), function (g) {
              g.style.transform = "translateY(" + (-y * (g.classList.contains("h-par--ring") ? 0.1 : 0.2)).toFixed(1) + "px)";
            });
          });
        }, { passive: true });
      }
    }
    var band = $(".band");
    if (band) {
      splitWords($("h1", band));
      requestAnimationFrame(function () { requestAnimationFrame(function () { band.classList.add("go"); }); });
    }
    each(".head h2, .ring h2, .join h2, .article .empty h2", function (h) { splitWords(h); watch(h, 0); });
    each(".head .more", function (m) { watch(m, 1, true); });
    each(".steps > a", function (a, i) { watch(a, i, true); });
    watch($(".ring"), 0);
    each(".notes > *", function (n, i) { watch(n, i + 1, true); });
    watch($(".tools"), 0, true);
    each(".article > div:first-child > *", function (n, i) { watch(n, i, true); });
    each(".article > .shot", function (n) { watch(n, 1); });
    each(".form > *", function (n, i) { watch(n, i, true); });
    each(".side", function (n) { watch(n, 2, true); });
    each(".manage", function (n) { watch(n, 0, true); });
    watch($(".roof"), 0);

    document.addEventListener("click", function (e) {
      if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      var a = e.target.closest && e.target.closest("a[href]");
      if (!a || a.target || a.hasAttribute("download")) return;
      var url = new URL(a.href, location.href);
      if (url.origin !== location.origin || !/^https?:$/.test(url.protocol)) return;
      if (url.pathname === location.pathname && url.search === location.search) return;
      e.preventDefault();
      try { sessionStorage.setItem("os.veil", "1"); } catch (err) {}
      root.classList.add("veil-out");
      setTimeout(function () { location.href = url.href; }, 540);
    });
    window.addEventListener("pageshow", function (e) { if (e.persisted) root.classList.remove("veil-out"); });
  }

  /* ---------- Başlat ---------- */
  chrome();
  var page = document.body.getAttribute("data-page");
  if (pages[page]) pages[page]();
  document.querySelectorAll("[data-arrow]").forEach(function (n) { n.insertAdjacentHTML("beforeend", " " + ARROW); });
  motion();
})();
